"""
Core pipeline classes for video processing and beat tracking.
Modular architecture following Single Responsibility Principle.
"""

import json
import logging
import os
import time
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import subprocess

try:
    import cv2
except ImportError:
    print("Error: OpenCV not installed. Run 'pip install opencv-python'")
    exit(1)

import numpy as np
import pandas as pd
import librosa
import soundfile as sf
from scenedetect import SceneManager, AdaptiveDetector, open_video
import ffmpeg
from tqdm import tqdm


class ProgressTracker:
    """Manages pipeline progress tracking with resume capability and time estimation."""

    def __init__(self, progress_file: Path):
        self.progress_file = progress_file
        self.progress_data = self.load_progress()
        self.processing_times = []  # Store recent processing times for estimation

    def load_progress(self) -> Dict[str, Any]:
        """Load existing progress or create new progress structure."""
        if self.progress_file.exists():
            with open(self.progress_file, 'r') as f:
                return json.load(f)
        else:
            return {
                "started_at": None,
                "completed_at": None,
                "total_videos": 0,
                "processed_videos": [],
                "failed_videos": [],
                "current_step": "init",
                "metadata": {},
                "processing_times": []
            }

    def save_progress(self):
        """Save current progress state immediately."""
        try:
            # Ensure atomic write to prevent corruption
            temp_file = self.progress_file.with_suffix('.tmp')
            with open(temp_file, 'w') as f:
                json.dump(self.progress_data, f, indent=2)
            temp_file.replace(self.progress_file)
        except Exception as e:
            # Fallback to regular write if atomic replace fails
            with open(self.progress_file, 'w') as f:
                json.dump(self.progress_data, f, indent=2)

    def start_processing(self, total_videos: int):
        """Initialize processing state."""
        self.progress_data["started_at"] = time.time()
        self.progress_data["total_videos"] = total_videos
        self.progress_data["current_step"] = "processing"
        self.processing_times = self.progress_data.get("processing_times", [])
        self.save_progress()

    def mark_video_processed(self, video_path: str, processing_time: float = None):
        """Mark a video as successfully processed and track timing."""
        if video_path not in self.progress_data["processed_videos"]:
            self.progress_data["processed_videos"].append(video_path)

            # Track processing time for estimation
            if processing_time is not None:
                self.processing_times.append(processing_time)
                # Keep only last 20 processing times to avoid memory bloat
                if len(self.processing_times) > 20:
                    self.processing_times = self.processing_times[-20:]
                self.progress_data["processing_times"] = self.processing_times[-10:]  # Save last 10 times

        # Remove from failed if it was there
        self.progress_data["failed_videos"] = [
            f for f in self.progress_data["failed_videos"]
            if isinstance(f, dict) and f.get("path") != video_path
        ]

        # Immediate save after each video
        self.save_progress()

    def mark_video_failed(self, video_path: str, error: str):
        """Mark a video as failed with error details."""
        # Check if already in failed list
        existing_failure = next(
            (f for f in self.progress_data["failed_videos"]
             if isinstance(f, dict) and f.get("path") == video_path),
            None
        )

        if not existing_failure:
            self.progress_data["failed_videos"].append({
                "path": video_path,
                "error": error,
                "timestamp": time.time()
            })
        else:
            # Update existing failure
            existing_failure["error"] = error
            existing_failure["timestamp"] = time.time()

        # Immediate save after each failure
        self.save_progress()

    def is_processed(self, video_path: str) -> bool:
        """Check if video has already been processed."""
        return video_path in self.progress_data["processed_videos"]

    def get_progress_stats(self) -> Dict[str, Any]:
        """Get current progress statistics."""
        processed = len(self.progress_data["processed_videos"])
        failed = len(self.progress_data["failed_videos"])
        total = self.progress_data["total_videos"]

        return {
            "processed": processed,
            "failed": failed,
            "total": total,
            "remaining": total - processed - failed,
            "success_rate": (processed / max(processed + failed, 1)) * 100
        }

    def estimate_completion_time(self) -> Dict[str, Any]:
        """Estimate remaining completion time based on recent processing times."""
        stats = self.get_progress_stats()

        if not self.processing_times or stats["remaining"] <= 0:
            return {"estimated_remaining_seconds": 0, "estimated_completion_time": None}

        # Use median of recent processing times for more stable estimation
        avg_time = sum(self.processing_times) / len(self.processing_times)
        estimated_remaining = avg_time * stats["remaining"]

        current_time = time.time()
        estimated_completion = current_time + estimated_remaining

        return {
            "estimated_remaining_seconds": estimated_remaining,
            "estimated_completion_time": estimated_completion,
            "average_processing_time": avg_time
        }

    def complete_processing(self):
        """Mark pipeline as completed."""
        self.progress_data["completed_at"] = time.time()
        self.progress_data["current_step"] = "completed"
        self.save_progress()


class AudioProcessor:
    """Handles audio extraction, standardization, and validation."""

    def __init__(self, sample_rate: int = 22050):
        self.sample_rate = sample_rate
        self.logger = logging.getLogger(__name__)

    def extract_audio(self, video_path: Path, output_dir: Path) -> Optional[Path]:
        """Extract audio from video file and standardize to WAV."""
        try:
            output_file = output_dir / f"{video_path.stem}_audio.wav"

            if output_file.exists():
                self.logger.info(f"Audio already exists: {output_file}")
                return output_file

            # Extract and convert audio using ffmpeg
            (
                ffmpeg
                .input(str(video_path))
                .output(
                    str(output_file),
                    acodec='pcm_s16le',
                    ac=1,  # mono
                    ar=self.sample_rate  # 22kHz
                )
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )

            self.logger.info(f"Extracted audio to: {output_file}")
            return output_file

        except Exception as e:
            self.logger.error(f"Failed to extract audio from {video_path}: {e}")
            return None

    def standardize_audio(self, audio_path: Path, output_dir: Path) -> Optional[Path]:
        """Standardize existing audio file to mono, 22kHz WAV format."""
        try:
            output_file = output_dir / f"{audio_path.stem}_audio_22k_mono.wav"

            if output_file.exists():
                self.logger.info(f"Standardized audio already exists: {output_file}")
                return output_file

            # Convert and standardize audio using ffmpeg
            (
                ffmpeg
                .input(str(audio_path))
                .output(
                    str(output_file),
                    acodec='pcm_s16le',
                    ac=1,  # mono
                    ar=self.sample_rate  # 22kHz
                )
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )

            self.logger.info(f"Standardized audio to: {output_file}")
            return output_file

        except Exception as e:
            self.logger.error(f"Failed to standardize audio from {audio_path}: {e}")
            return None

    def validate_audio(self, audio_path: Path) -> bool:
        """Validate audio file integrity."""
        try:
            # Try to load the audio file
            audio_data, sr = sf.read(str(audio_path))

            # Check if audio is not empty
            if len(audio_data) == 0:
                return False

            # Check sample rate
            if sr != self.sample_rate:
                self.logger.warning(f"Sample rate mismatch: expected {self.sample_rate}, got {sr}")

            return True

        except Exception as e:
            self.logger.error(f"Audio validation failed for {audio_path}: {e}")
            return False


class VideoSegmenter:
    """Handles video scene detection and segmentation."""

    def __init__(self, adaptive_threshold: float = 3.0, min_content_val: float = 15.0, min_scene_len: float = 2.0):
        self.adaptive_threshold = adaptive_threshold
        self.min_content_val = min_content_val
        self.min_scene_len = min_scene_len
        self.logger = logging.getLogger(__name__)

    def detect_scenes(self, video_path: Path, timeout_seconds: int = 300) -> List[Tuple[float, float]]:
        """Detect scene boundaries in video using PySceneDetect with timeout."""
        import signal
        import threading
        from queue import Queue, Empty

        def timeout_handler(signum, frame):
            raise TimeoutError(f"Scene detection timeout after {timeout_seconds} seconds")

        def detect_scenes_worker(result_queue: Queue):
            try:
                # Open video
                video = open_video(str(video_path))

                # Create scene manager with adaptive detector
                scene_manager = SceneManager()
                detector = AdaptiveDetector(
                    adaptive_threshold=self.adaptive_threshold,
                    min_content_val=self.min_content_val,
                    min_scene_len=self.min_scene_len
                )
                scene_manager.add_detector(detector)

                # Detect scenes
                self.logger.info(f"Detecting scenes in {video_path.name}")
                scene_manager.detect_scenes(video)

                # Get scene list
                scene_list = scene_manager.get_scene_list()

                # Convert to (start_time, end_time) tuples in seconds
                scenes = []
                for i, scene in enumerate(scene_list):
                    start_time = scene[0].get_seconds()
                    end_time = scene[1].get_seconds()
                    scenes.append((start_time, end_time))

                    self.logger.debug(f"Scene {i+1}: {start_time:.2f}s - {end_time:.2f}s")

                result_queue.put(("success", scenes))

            except Exception as e:
                result_queue.put(("error", str(e)))

        try:
            # Set up timeout
            if hasattr(signal, 'SIGALRM'):  # Unix-like systems
                signal.signal(signal.SIGALRM, timeout_handler)
                signal.alarm(timeout_seconds)

                result_queue = Queue()
                detect_scenes_worker(result_queue)

                # Cancel alarm
                signal.alarm(0)
            else:
                # Fallback for Windows systems - use threading
                result_queue = Queue()
                worker_thread = threading.Thread(target=detect_scenes_worker, args=(result_queue,))
                worker_thread.daemon = True
                worker_thread.start()

                try:
                    status, result = result_queue.get(timeout=timeout_seconds)
                    if status == "error":
                        raise Exception(result)
                except Empty:
                    raise TimeoutError(f"Scene detection timeout after {timeout_seconds} seconds")

            # Get result from queue
            if not result_queue.empty():
                status, result = result_queue.get_nowait()
                if status == "error":
                    raise Exception(result)
                else:
                    scenes = result
                    self.logger.info(f"Detected {len(scenes)} scenes")
                    return scenes
            else:
                raise TimeoutError(f"Scene detection timeout after {timeout_seconds} seconds")

        except TimeoutError as e:
            self.logger.error(f"Scene detection timeout for {video_path}: {e}")
            return []
        except Exception as e:
            self.logger.error(f"Scene detection failed for {video_path}: {e}")
            return []

    def create_segment(self, video_path: Path, output_dir: Path,
                      scene_num: int, start_time: float, end_time: float) -> Optional[Path]:
        """Create a video segment using ffmpeg."""
        try:
            output_file = output_dir / f"scene-{scene_num:03d}_start-{start_time:.1f}_end-{end_time:.1f}.mp4"

            if output_file.exists():
                self.logger.info(f"Segment already exists: {output_file}")
                return output_file

            # Extract segment using ffmpeg
            (
                ffmpeg
                .input(str(video_path), ss=start_time, t=end_time-start_time)
                .output(str(output_file), c='copy')
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )

            self.logger.info(f"Created segment: {output_file}")
            return output_file

        except Exception as e:
            self.logger.error(f"Failed to create segment {scene_num} from {video_path}: {e}")
            return None


class BeatTracker:
    """Handles beat tracking and rhythm timeline extraction."""

    def __init__(self, start_bpm: float = 100.0, tightness: float = 100.0):
        self.start_bpm = start_bpm
        self.tightness = tightness
        self.logger = logging.getLogger(__name__)

    def extract_beats(self, audio_path: Path, video_fps: float) -> Dict[str, Any]:
        """Extract beat timing synchronized with video frames with graceful fallback."""
        try:
            # Load audio
            y, sr = librosa.load(str(audio_path), sr=22050)

            # Check if audio is too short
            if len(y) < sr:  # Less than 1 second
                self.logger.warning(f"Audio too short for beat tracking: {audio_path.name}")
                return self._create_empty_rhythm_timeline(video_fps, sr, "Audio too short")

            # Calculate hop_length for frame synchronization
            hop_length = int(sr / video_fps)
            if hop_length <= 0:
                hop_length = 512  # Default hop length
                self.logger.warning(f"Invalid hop_length calculated, using default: {hop_length}")

            # Track beats with multiple fallback strategies
            try:
                # Primary method: frames-based beat tracking
                tempo, beats = librosa.beat.beat_track(
                    y=y,
                    sr=sr,
                    hop_length=hop_length,
                    start_bpm=self.start_bpm,
                    tightness=self.tightness,
                    trim=False,
                    units='frames'
                )
            except (ValueError, TypeError) as e:
                self.logger.warning(f"Frame-based beat tracking failed, trying time-based: {e}")
                try:
                    # Fallback 1: Time-based beat tracking
                    tempo, beats = librosa.beat.beat_track(
                        y=y,
                        sr=sr,
                        start_bpm=self.start_bpm,
                        tightness=self.tightness,
                        trim=False
                    )
                    # Convert time-based beats to frames
                    beats = librosa.time_to_frames(beats, sr=sr, hop_length=hop_length)
                except Exception as e:
                    self.logger.warning(f"All beat tracking methods failed: {e}")
                    return self._create_empty_rhythm_timeline(video_fps, sr, f"Beat tracking failed: {e}")

            # Validate numpy arrays before conversion
            if beats is None or len(beats) == 0:
                self.logger.warning(f"No beats detected in {audio_path.name}")
                return self._create_empty_rhythm_timeline(video_fps, sr, "No beats detected")

            # Convert numpy arrays to Python lists with error handling
            try:
                beat_times = librosa.frames_to_time(beats, sr=sr, hop_length=hop_length)

                # Ensure proper numpy array conversion
                if hasattr(beats, 'tolist'):
                    beat_frames = beats.tolist()
                else:
                    beat_frames = list(beats)

                if hasattr(beat_times, 'tolist'):
                    beat_times_list = beat_times.tolist()
                else:
                    beat_times_list = list(beat_times)

                tempo = float(tempo) if hasattr(tempo, 'item') else float(tempo)

            except (ValueError, TypeError, AttributeError) as e:
                self.logger.error(f"Failed to convert numpy arrays to lists: {e}")
                return self._create_empty_rhythm_timeline(video_fps, sr, f"Array conversion failed: {e}")

            # Create rhythm timeline
            rhythm_timeline = {
                "tempo": tempo,
                "beat_times": beat_times_list,
                "beat_frames": beat_frames,
                "hop_length": hop_length,
                "sample_rate": sr,
                "video_fps": video_fps
            }

            self.logger.info(f"Extracted {len(beat_frames)} beats at {tempo:.1f} BPM")
            return rhythm_timeline

        except Exception as e:
            self.logger.error(f"Beat tracking failed for {audio_path}: {e}")
            return self._create_empty_rhythm_timeline(video_fps, 22050, f"Beat tracking error: {e}")

    def _create_empty_rhythm_timeline(self, video_fps: float, sample_rate: int, error_msg: str) -> Dict[str, Any]:
        """Create empty rhythm timeline with error information."""
        return {
            "tempo": 0.0,
            "beat_times": [],
            "beat_frames": [],
            "hop_length": int(sample_rate / video_fps) if video_fps > 0 else 512,
            "sample_rate": sample_rate,
            "video_fps": video_fps,
            "error": error_msg
        }

    def create_rhythm_metadata(self, video_path: Path, scenes: List[Tuple[float, float]],
                             rhythm_timeline: Dict[str, Any]) -> Dict[str, Any]:
        """Create comprehensive rhythm metadata for the video."""
        return {
            "source_video": str(video_path),
            "total_scenes": len(scenes),
            "scenes": [
                {
                    "scene_id": i,
                    "start_time": start,
                    "end_time": end,
                    "duration": end - start
                }
                for i, (start, end) in enumerate(scenes)
            ],
            "rhythm_analysis": rhythm_timeline,
            "metadata": {
                "created_at": time.time(),
                "pipeline_version": "1.0.0"
            }
        }


class VideoQualityAssessor:
    """Handles video quality assessment for research curation parameters."""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def assess_video_quality(self, video_path: Path, sample_frames: int = 10) -> Dict[str, float]:
        """Assess video quality metrics for research curation."""
        try:
            cap = cv2.VideoCapture(str(video_path))
            if not cap.isOpened():
                self.logger.warning(f"Could not open video for quality assessment: {video_path}")
                return self._get_default_quality_metrics()

            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = cap.get(cv2.CAP_PROP_FPS)

            # Sample frames evenly throughout the video
            frame_indices = [int(i * total_frames / sample_frames) for i in range(sample_frames)]

            quality_metrics = {
                "laplacian_variance": [],
                "avg_brightness": [],
                "frame_differences": [],
                "person_counts": []
            }

            prev_frame = None
            for frame_idx in frame_indices:
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                ret, frame = cap.read()
                if not ret:
                    continue

                # Laplacian variance (sharpness measure)
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
                quality_metrics["laplacian_variance"].append(laplacian_var)

                # Average brightness
                avg_brightness = gray.mean()
                quality_metrics["avg_brightness"].append(avg_brightness)

                # Frame difference (motion measure)
                if prev_frame is not None:
                    frame_diff = cv2.absdiff(gray, prev_frame).mean()
                    quality_metrics["frame_differences"].append(frame_diff)
                prev_frame = gray.copy()

                # Person count proxy (using motion detection)
                person_count = self._estimate_person_count(gray)
                quality_metrics["person_counts"].append(person_count)

            cap.release()

            # Calculate aggregate metrics
            if quality_metrics["laplacian_variance"]:
                return {
                    "person_count_proxy": np.mean(quality_metrics["person_counts"]),
                    "laplacian_variance": np.mean(quality_metrics["laplacian_variance"]),
                    "avg_brightness": np.mean(quality_metrics["avg_brightness"]),
                    "camera_shake_proxy": np.std(quality_metrics["frame_differences"]) if quality_metrics["frame_differences"] else 0.0,
                    "avg_frame_diff": np.mean(quality_metrics["frame_differences"]) if quality_metrics["frame_differences"] else 0.0,
                    "dominant_color_hex": self._get_dominant_color(video_path)
                }
            else:
                return self._get_default_quality_metrics()

        except Exception as e:
            self.logger.error(f"Quality assessment failed for {video_path}: {e}")
            return self._get_default_quality_metrics()

    def _estimate_person_count(self, gray_frame: np.ndarray) -> float:
        """Estimate person count using motion detection as proxy."""
        try:
            # Use background subtraction as a simple person count proxy
            # This is a simplified approach - for production use person detection models
            blurred = cv2.GaussianBlur(gray_frame, (5, 5), 0)
            edges = cv2.Canny(blurred, 50, 150)

            # Find contours as proxy for person count
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            # Filter contours by area to get significant ones
            significant_contours = [c for c in contours if cv2.contourArea(c) > 500]

            return float(len(significant_contours))
        except Exception:
            return 0.0

    def _get_dominant_color(self, video_path: Path) -> str:
        """Extract dominant color from video as hex code."""
        try:
            cap = cv2.VideoCapture(str(video_path))
            if not cap.isOpened():
                return "#000000"

            # Sample a few frames from the middle of the video
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            middle_frame = total_frames // 2
            cap.set(cv2.CAP_PROP_POS_FRAMES, middle_frame)

            ret, frame = cap.read()
            cap.release()

            if not ret:
                return "#000000"

            # Resize frame for faster processing
            small_frame = cv2.resize(frame, (50, 50))

            # Calculate dominant color using k-means clustering
            data = small_frame.reshape((-1, 3))
            data = np.float32(data)

            criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
            _, labels, centers = cv2.kmeans(data, 1, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)

            # Convert dominant color to hex
            dominant_color = centers[0].astype(int)
            hex_color = '#{:02x}{:02x}{:02x}'.format(
                int(dominant_color[2]),  # OpenCV uses BGR
                int(dominant_color[1]),
                int(dominant_color[0])
            )

            return hex_color

        except Exception as e:
            self.logger.warning(f"Failed to extract dominant color from {video_path}: {e}")
            return "#000000"

    def _get_default_quality_metrics(self) -> Dict[str, float]:
        """Return default quality metrics when assessment fails."""
        return {
            "person_count_proxy": 0.0,
            "laplacian_variance": 0.0,
            "avg_brightness": 0.0,
            "camera_shake_proxy": 0.0,
            "avg_frame_diff": 0.0,
            "dominant_color_hex": "#000000"
        }


class PipelineLogger:
    """Dual logging system for human-readable and machine-readable outputs with session organization."""

    def __init__(self, log_dir: Path, session_id: str):
        self.base_log_dir = log_dir
        self.session_id = session_id

        # Create session-specific log directory
        self.session_log_dir = log_dir / f"session-{session_id}"
        self.session_log_dir.mkdir(parents=True, exist_ok=True)

        # Setup logging
        self.setup_logging()

        # Machine-readable processing log
        self.processing_log_file = self.session_log_dir / f"processing_{session_id}.csv"
        self.processing_data = []

        # Human-readable summary
        self.summary_file = self.session_log_dir / f"run_summary_{session_id}.md"
        self.summary_lines = []

    def setup_logging(self):
        """Setup file and console logging."""
        log_file = self.session_log_dir / f"pipeline_{self.session_id}.log"

        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def format_processing_time(self, processing_time_seconds: float) -> str:
        """Convert processing time from seconds to MINUTES:SECONDS:MILLISECONDS format."""
        minutes = int(processing_time_seconds // 60)
        seconds = int(processing_time_seconds % 60)
        milliseconds = int((processing_time_seconds % 1) * 1000)
        return f"{minutes:02d}:{seconds:02d}:{milliseconds:03d}"

    def log_video_processing(self, video_path: str, status: str,
                           scenes_count: int, beats_count: int,
                           processing_time: float, error: str = "",
                           quality_metrics: Dict[str, float] = None):
        """Log video processing to machine-readable CSV."""
        # Format processing time as MINUTES:SECONDS:MILLISECONDS
        formatted_time = self.format_processing_time(processing_time)

        # Create log entry with base fields
        log_entry = {
            "timestamp": time.time(),
            "video_path": video_path,
            "status": status,
            "scenes_detected": scenes_count,
            "beats_extracted": beats_count,
            "processing_time_seconds": formatted_time,
            "error": error
        }

        # Add quality metrics if provided
        if quality_metrics:
            log_entry.update(quality_metrics)

        self.processing_data.append(log_entry)

        # Save to CSV
        if self.processing_data:
            pd.DataFrame(self.processing_data).to_csv(
                self.processing_log_file, index=False
            )

    def add_summary_line(self, line: str):
        """Add line to human-readable summary."""
        self.summary_lines.append(line)

        # Save summary
        with open(self.summary_file, 'w') as f:
            f.write(f"# Video Processing Pipeline Summary\n\n")
            f.write(f"Session ID: {self.session_id}\n")
            f.write(f"Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            for line in self.summary_lines:
                f.write(f"{line}\n")

    def generate_final_summary(self, progress_tracker: ProgressTracker, total_time: float):
        """Generate final processing summary."""
        processed = len(progress_tracker.progress_data["processed_videos"])
        failed = len(progress_tracker.progress_data["failed_videos"])
        total = progress_tracker.progress_data["total_videos"]

        summary = f"""
## Processing Complete!

- **Total Videos**: {total}
- **Successfully Processed**: {processed}
- **Failed**: {failed}
- **Success Rate**: {(processed/total*100):.1f}%
- **Total Processing Time**: {total_time/60:.1f} minutes

### Failed Videos
"""

        for failure in progress_tracker.progress_data["failed_videos"]:
            summary += f"- `{failure['path']}`: {failure['error']}\n"

        self.add_summary_line(summary)