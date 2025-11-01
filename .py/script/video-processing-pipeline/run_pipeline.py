#!/usr/bin/env python3
"""
Main video processing pipeline for breakdancing videos.
Combines scene detection, audio processing, and beat tracking.
"""

import argparse
import logging
import time
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import uuid
import cv2
import numpy as np
from tqdm import tqdm

from pipeline_core import (
    ProgressTracker, AudioProcessor, VideoSegmenter, BeatTracker,
    PipelineLogger, VideoQualityAssessor
)


class VideoProcessingPipeline:
    """Main pipeline orchestrator."""

    def __init__(self, source_dir: Path, target_dir: Path, log_dir: Path,
                 dry_run: bool = False, resume: bool = False):
        self.source_dir = source_dir
        self.target_dir = target_dir
        self.log_dir = log_dir
        self.dry_run = dry_run
        self.resume = resume

        # Create session ID
        self.session_id = str(uuid.uuid4())[:8]

        # Initialize components
        self.setup_components()

        # Discover videos
        self.video_files = self.discover_videos()

    def setup_components(self):
        """Initialize all pipeline components."""
        # Setup logging
        self.logger = PipelineLogger(self.log_dir, self.session_id)

        # Progress tracking
        progress_file = self.log_dir / f"progress_{self.session_id}.json"
        self.progress = ProgressTracker(progress_file)

        # Core processors
        self.audio_processor = AudioProcessor()
        self.video_segmenter = VideoSegmenter()
        self.beat_tracker = BeatTracker()
        self.quality_assessor = VideoQualityAssessor()

        self.logger.logger.info(f"Initialized pipeline session {self.session_id}")

    def discover_videos(self) -> List[Path]:
        """Find all video files in source directory and subdirectories, filtering hidden files."""
        video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.flv', '.webm'}
        video_files = []
        filtered_count = 0

        for ext in video_extensions:
            # Use glob patterns that exclude hidden files (starting with .)
            video_files.extend(self.source_dir.rglob(f"[!.]*{ext}"))
            video_files.extend(self.source_dir.rglob(f"[!.]*{ext.upper()}"))

        # Additional filtering to ensure no hidden files or files in hidden directories
        filtered_files = []
        for video_file in video_files:
            # Skip if file or any parent directory starts with '.'
            parts = video_file.parts
            if any(part.startswith('.') for part in parts):
                filtered_count += 1
                continue

            # Skip specific macOS hidden files
            if video_file.name.startswith(('.', '._')) or video_file.name == '.DS_Store':
                filtered_count += 1
                continue

            filtered_files.append(video_file)

        filtered_files.sort()
        self.logger.logger.info(f"Discovered {len(filtered_files)} video files (filtered {filtered_count} hidden files)")

        return filtered_files

    def get_video_info(self, video_path: Path) -> Dict[str, Any]:
        """Extract video metadata."""
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            return {}

        info = {
            "fps": cap.get(cv2.CAP_PROP_FPS),
            "frame_count": int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
            "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            "duration": cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)
        }

        cap.release()
        return info

    def resolve_video_files(self, video_path: Path) -> Dict[str, Optional[Path]]:
        """Resolve the 3-file structure: title.mp4, title_video.mp4, title_audio.mp3."""
        base_name = video_path.stem

        # Handle different naming patterns
        if video_path.stem.endswith('_video'):
            # pattern: title_video.mp4 -> use title_video.mp4 for scenes, look for title_audio.mp3
            scene_file = video_path
            audio_file = video_path.parent / f"{base_name.replace('_video', '')}_audio.mp3"
        elif video_path.stem.endswith('_audio'):
            # This is an audio file, skip for video processing
            return {"scene": None, "audio": None}
        else:
            # pattern: title.mp4 -> look for title_video.mp4, title_audio.mp3
            scene_file = video_path.parent / f"{base_name}_video.mp4"
            audio_file = video_path.parent / f"{base_name}_audio.mp3"

            # Fall back to original file if _video.mp4 doesn't exist
            if not scene_file.exists():
                scene_file = video_path

        return {
            "scene": scene_file if scene_file.exists() else None,
            "audio": audio_file if audio_file.exists() else None
        }

    def _create_per_segment_rhythm_files(self, video_output_dir: Path, scenes: List[Tuple[float, float]],
                                          rhythm_timeline: Dict[str, Any], video_path: Path):
        """Create individual rhythm files for each segment containing beats within that segment's time range."""
        import json

        analysis_dir = video_output_dir / "analysis"
        beat_times = rhythm_timeline.get("beat_times", [])
        beat_frames = rhythm_timeline.get("beat_frames", [])

        for i, (start_time, end_time) in enumerate(scenes):
            # Filter beats within this segment's time range
            segment_beats = []
            segment_beat_frames = []

            for j, beat_time in enumerate(beat_times):
                if start_time <= beat_time <= end_time:
                    # Convert beat time to segment-relative time
                    relative_time = beat_time - start_time
                    segment_beats.append(relative_time)

                    if j < len(beat_frames):
                        segment_beat_frames.append(beat_frames[j])

            # Create segment-specific rhythm data
            segment_rhythm = {
                "segment_id": i + 1,
                "video_path": str(video_path),
                "segment_time_range": {
                    "start_time": start_time,
                    "end_time": end_time,
                    "duration": end_time - start_time
                },
                "rhythm_analysis": {
                    "tempo": rhythm_timeline.get("tempo", 0.0),
                    "beat_times": segment_beats,
                    "beat_frames": segment_beat_frames,
                    "hop_length": rhythm_timeline.get("hop_length", 512),
                    "sample_rate": rhythm_timeline.get("sample_rate", 22050),
                    "video_fps": rhythm_timeline.get("video_fps", 30.0)
                },
                "metadata": {
                    "created_at": time.time(),
                    "pipeline_version": "1.0.0",
                    "total_beats_in_segment": len(segment_beats)
                }
            }

            # Add error information if present in the original timeline
            if "error" in rhythm_timeline:
                segment_rhythm["rhythm_analysis"]["error"] = rhythm_timeline["error"]

            # Save segment-specific rhythm file
            segment_file = analysis_dir / f"segment_{i+1:03d}_rhythm.json"
            with open(segment_file, 'w') as f:
                json.dump(segment_rhythm, f, indent=2)

        self.logger.logger.info(f"Created {len(scenes)} per-segment rhythm files")

    def create_video_output_structure(self, video_path: Path) -> Path:
        """Create output directory structure with /segments/video-[id]/[video-title]/ format."""
        # The video ID should be the immediate parent directory name in the source folder structure
        # This preserves the chronological organization from the /videos/ folder
        video_id = video_path.parent.name

        # Extract video title from the filename, removing common prefixes
        base_name = video_path.stem
        clean_title = base_name

        # Remove common prefixes from the filename to get the clean title
        if video_id.startswith("video-"):
            # If parent is a video-id folder, use the video name without prefixes
            for prefix in [f"{video_id}_", f"{video_id}-", "video-", "_video", "_audio"]:
                clean_title = clean_title.replace(prefix, "")
        else:
            # Fallback: just remove technical prefixes
            for prefix in ["_video", "_audio"]:
                clean_title = clean_title.replace(prefix, "")

        video_title = clean_title if clean_title else "untitled"

        # Create new structure: /segments/video-[id]/[video-title]/
        video_output_dir = self.target_dir / video_id / video_title
        video_output_dir.mkdir(parents=True, exist_ok=True)

        # Create subdirectories
        (video_output_dir / "segments").mkdir(exist_ok=True)
        (video_output_dir / "audio").mkdir(exist_ok=True)
        (video_output_dir / "analysis").mkdir(exist_ok=True)

        return video_output_dir

    def process_single_video(self, video_path: Path) -> bool:
        """Process a single video through the complete pipeline."""
        start_time = time.time()
        self.logger.logger.info(f"Processing: {video_path.name}")

        try:
            # Skip if already processed (when resuming)
            if self.resume and self.progress.is_processed(str(video_path)):
                self.logger.logger.info(f"Skipping already processed: {video_path.name}")
                return True

            # Resolve 3-file structure
            resolved_files = self.resolve_video_files(video_path)
            scene_file = resolved_files["scene"]
            audio_file = resolved_files["audio"]

            if not scene_file:
                self.logger.logger.warning(f"No scene file found for {video_path.name}, skipping")
                return False

            # Get video info from scene file
            video_info = self.get_video_info(scene_file)
            if not video_info:
                raise ValueError("Could not read video metadata")

            # Create output structure
            video_output_dir = self.create_video_output_structure(video_path)

            # Step 1: Handle audio (use existing audio file or extract from video)
            final_audio_path = None
            if self.dry_run:
                self.logger.logger.info(f"[DRY RUN] Would process audio for {video_path.name}")
            else:
                if audio_file and audio_file.exists():
                    # Use existing audio file and standardize it
                    final_audio_path = self.audio_processor.standardize_audio(
                        audio_file, video_output_dir / "audio"
                    )
                    self.logger.logger.info(f"Using existing audio file: {audio_file.name}")
                else:
                    # Extract audio from scene file
                    final_audio_path = self.audio_processor.extract_audio(
                        scene_file, video_output_dir / "audio"
                    )
                    self.logger.logger.info(f"Extracted audio from scene file: {scene_file.name}")

                if not final_audio_path or not self.audio_processor.validate_audio(final_audio_path):
                    raise ValueError("Audio processing failed")

            # Step 2: Scene detection
            scenes = self.video_segmenter.detect_scenes(scene_file)
            if not scenes:
                self.logger.logger.warning(f"No scenes detected in {scene_file.name}")
                return False

            # Step 3: Create video segments
            segment_files = []
            for i, (start_time, end_time) in enumerate(scenes):
                if self.dry_run:
                    self.logger.logger.info(f"[DRY RUN] Would create scene {i+1}")
                    continue

                segment_file = self.video_segmenter.create_segment(
                    scene_file, video_output_dir / "segments",
                    i + 1, start_time, end_time
                )
                if segment_file:
                    segment_files.append(segment_file)

            # Step 4: Video quality assessment
            quality_metrics = {}
            if not self.dry_run:
                quality_metrics = self.quality_assessor.assess_video_quality(scene_file)

            # Step 5: Beat tracking (if audio was processed)
            rhythm_timeline = {}
            if final_audio_path and not self.dry_run:
                rhythm_timeline = self.beat_tracker.extract_beats(
                    final_audio_path, video_info['fps']
                )

            # Step 6: Create per-segment rhythm files
            if not self.dry_run:
                self._create_per_segment_rhythm_files(
                    video_output_dir, scenes, rhythm_timeline, video_path
                )

            # Log success
            processing_time = time.time() - start_time
            self.progress.mark_video_processed(str(video_path), processing_time)
            self.logger.log_video_processing(
                str(video_path), "success",
                len(scenes), len(rhythm_timeline.get("beat_times", [])),
                processing_time, quality_metrics=quality_metrics
            )

            # Log completion estimation
            estimation = self.progress.estimate_completion_time()
            if estimation["estimated_remaining_seconds"] > 0:
                import datetime
                eta = datetime.datetime.fromtimestamp(estimation["estimated_completion_time"])
                self.logger.logger.info(f"Completed: {video_path.name} ({processing_time:.1f}s) - ETA: {eta.strftime('%H:%M:%S')}")
            else:
                self.logger.logger.info(f"Completed: {video_path.name} ({processing_time:.1f}s)")

            return True

        except Exception as e:
            processing_time = time.time() - start_time
            import traceback

            # Get detailed error information with stack trace
            error_msg = str(e)
            stack_trace = traceback.format_exc()

            # Log detailed error information
            detailed_error = f"{error_msg}\nStack Trace:\n{stack_trace}"
            self.logger.logger.error(f"Failed to process {video_path.name}: {detailed_error}")

            # Store detailed error in progress
            self.progress.mark_video_failed(str(video_path), detailed_error)

            # Log to processing CSV with truncated error message
            csv_error_msg = error_msg[:200] + "..." if len(error_msg) > 200 else error_msg
            self.logger.log_video_processing(
                str(video_path), "failed", 0, 0, processing_time, csv_error_msg
            )

            return False

    def run(self) -> bool:
        """Run the complete pipeline."""
        start_time = time.time()

        self.logger.logger.info(f"Starting video processing pipeline")
        self.logger.logger.info(f"Source: {self.source_dir}")
        self.logger.logger.info(f"Target: {self.target_dir}")
        self.logger.logger.info(f"Videos to process: {len(self.video_files)}")

        if self.dry_run:
            self.logger.logger.info("DRY RUN MODE - No files will be created")

        # Initialize progress
        self.progress.start_processing(len(self.video_files))

        # Process videos with progress bar
        success_count = 0
        for video_path in (tqdm(self.video_files, desc="Processing videos") if not self.dry_run else self.video_files):
            if self.process_single_video(video_path):
                success_count += 1

        # Finalize
        total_time = time.time() - start_time
        self.progress.complete_processing()
        self.logger.generate_final_summary(self.progress, total_time)

        # Final statistics
        self.logger.logger.info(f"Pipeline completed in {total_time/60:.1f} minutes")
        self.logger.logger.info(f"Successfully processed: {success_count}/{len(self.video_files)} videos")

        return success_count > 0


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Video Processing Pipeline for Breakdancing Videos"
    )
    parser.add_argument(
        "source_dir",
        nargs="?",
        default="videos",
        help="Source directory containing video files (default: videos)"
    )
    parser.add_argument(
        "target_dir",
        nargs="?",
        default="segments",
        help="Target directory for processed segments (default: segments)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simulate processing without creating files"
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Resume from previous interrupted session"
    )
    parser.add_argument(
        "--log-dir",
        default="../logs",
        help="Directory for log files (default: ../logs)"
    )
    
    args = parser.parse_args()

    # Convert to Path objects
    source_dir = Path(args.source_dir)
    target_dir = Path(args.target_dir)
    log_dir = Path(args.log_dir)

    # Validate directories
    if not source_dir.exists():
        print(f"Error: Source directory does not exist: {source_dir}")
        return 1

    if not source_dir.is_dir():
        print(f"Error: Source path is not a directory: {source_dir}")
        return 1

    # Create target and log directories
    target_dir.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)

    # Run pipeline
    pipeline = VideoProcessingPipeline(
        source_dir=source_dir,
        target_dir=target_dir,
        log_dir=log_dir,
        dry_run=args.dry_run,
        resume=args.resume
    )

    success = pipeline.run()
    return 0 if success else 1


if __name__ == "__main__":
    exit(main())