#!/usr/bin/env python3
"""
Audio Segment Extraction Script
Extracts audio segments matching existing video segments using lossless ffmpeg extraction.

Usage:
    python extract_audio_segments.py --segments-root /path/to/segments --video-id video-1

Directory Structure:
    segments_root/
    ├── video-1/
    │   └── [Video Name]/
    │       ├── scene-001_start-0.0_end-5.2.mp4
    │       ├── scene-002_start-5.2_end-10.4.mp4
    │       ├── analysis/
    │       │   └── rhythm_analysis.json
    │       └── audio/
    │           └── [Video Name]_audio_22k_mono.wav
    └── video-2/
        └── ...

Output:
    Creates corresponding .wav files in the same directory as video segments
"""

import argparse
import json
import logging
import os
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

try:
    import ffmpeg
except ImportError:
    print("Error: ffmpeg-python not installed. Run 'pip install ffmpeg-python'")
    sys.exit(1)

from tqdm import tqdm


class AudioSegmentExtractor:
    """Extracts audio segments matching video segment timestamps."""

    def __init__(self, segments_root: Path, log_level: str = "INFO"):
        self.segments_root = Path(segments_root)
        self.processed_count = 0
        self.skipped_count = 0
        self.error_count = 0
        self.logger = self._setup_logging(log_level)

    def _setup_logging(self, log_level: str) -> logging.Logger:
        """Setup logging configuration."""
        # Create logs directory if it doesn't exist
        logs_dir = Path(__file__).parent.parent / "logs" / "audio"
        logs_dir.mkdir(parents=True, exist_ok=True)

        # Create log file with timestamp
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        log_file = logs_dir / f"audio_extraction_{timestamp}.log"

        logger = logging.getLogger(__name__)
        logger.setLevel(getattr(logging, log_level.upper()))

        # Clear any existing handlers
        logger.handlers.clear()

        # Create formatter
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        # File handler
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        print(f"Log file: {log_file}")
        return logger

    def validate_directory_structure(self, video_id: str) -> bool:
        """Validate that the expected directory structure exists."""
        video_dir = self.segments_root / video_id

        if not video_dir.exists():
            self.logger.error(f"Video directory does not exist: {video_dir}")
            return False

        # Find the video name directory (there should be one subdirectory)
        video_name_dirs = [d for d in video_dir.iterdir() if d.is_dir()]
        if not video_name_dirs:
            self.logger.error(f"No video name directory found in: {video_dir}")
            return False

        video_name_dir = video_name_dirs[0]
        audio_dir = video_name_dir / "audio"
        analysis_dir = video_name_dir / "analysis"

        if not audio_dir.exists():
            self.logger.error(f"Audio directory does not exist: {audio_dir}")
            return False

        if not analysis_dir.exists():
            self.logger.error(f"Analysis directory does not exist: {analysis_dir}")
            return False

        # Check for segment rhythm analysis JSON files
        segment_files = list(analysis_dir.glob("segment_*_rhythm.json"))
        if not segment_files:
            self.logger.error(f"No segment rhythm analysis files found in: {analysis_dir}")
            return False

        self.logger.info(f"Directory structure validated for {video_id}")
        return True

    def find_audio_files(self, video_name_dir: Path) -> List[Path]:
        """Find source audio files in the audio directory."""
        audio_dir = video_name_dir / "audio"
        audio_files = list(audio_dir.glob("*.wav"))

        if not audio_files:
            self.logger.warning(f"No .wav files found in {audio_dir}")
            # Try to find any audio file
            audio_files = list(audio_dir.glob("*"))
            if audio_files:
                self.logger.info(f"Found non-.wav audio files: {audio_files}")

        return audio_files

    def load_segment_data(self, analysis_dir: Path) -> List[Dict]:
        """Load all segment rhythm analysis JSON files."""
        segment_files = list(analysis_dir.glob("segment_*_rhythm.json"))
        segment_files.sort(key=lambda x: int(x.stem.split('_')[1]))  # Sort by segment number

        segments = []

        for segment_file in segment_files:
            try:
                with open(segment_file, 'r') as f:
                    segment_data = json.load(f)

                segments.append(segment_data)

            except json.JSONDecodeError as e:
                self.logger.error(f"Invalid JSON in {segment_file}: {e}")
                continue
            except Exception as e:
                self.logger.error(f"Failed to load {segment_file}: {e}")
                continue

        self.logger.info(f"Loaded {len(segments)} segment analysis files")
        return segments

    def get_scene_timestamps(self, segments_data: List[Dict]) -> List[Tuple[int, float, float]]:
        """Extract scene timestamps from segment data with segment IDs."""
        scenes = []

        for segment_data in segments_data:
            if "segment_time_range" in segment_data:
                segment_id = segment_data.get("segment_id", 0)
                start_time = segment_data["segment_time_range"]["start_time"]
                end_time = segment_data["segment_time_range"]["end_time"]
                scenes.append((segment_id, start_time, end_time))

        self.logger.info(f"Extracted {len(scenes)} scene timestamps")
        return scenes

    def generate_segment_filename(self, scene_idx: int, start_time: float, end_time: float) -> str:
        """Generate segment filename matching video segment naming convention."""
        return f"scene-{scene_idx:03d}_start-{start_time:.1f}_end-{end_time:.1f}.wav"

    def extract_audio_segment(self, source_audio: Path, output_dir: Path,
                            segment_id: int, start_time: float, end_time: float) -> bool:
        """Extract a single audio segment using ffmpeg."""
        output_filename = self.generate_segment_filename(segment_id, start_time, end_time)
        output_path = output_dir / output_filename

        # Skip if already exists
        if output_path.exists():
            self.logger.debug(f"Audio segment already exists: {output_path}")
            self.skipped_count += 1
            return True

        try:
            # Extract audio segment using ffmpeg with lossless copy
            duration = end_time - start_time
            (
                ffmpeg
                .input(str(source_audio), ss=start_time, t=duration)
                .output(
                    str(output_path),
                    acodec='pcm_s16le',  # WAV format
                    ac=1,                # mono
                    ar=22050,            # 22kHz sample rate
                    map_metadata=-1      # strip metadata
                )
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )

            self.logger.debug(f"Extracted: {output_filename}")
            return True

        except ffmpeg.Error as e:
            self.logger.error(f"ffmpeg error extracting {output_filename}: {e.stderr.decode() if e.stderr else str(e)}")
            return False
        except Exception as e:
            self.logger.error(f"Failed to extract {output_filename}: {e}")
            return False

    def process_video_segments(self, video_id: str) -> bool:
        """Process all segments for a specific video."""
        if not self.validate_directory_structure(video_id):
            return False

        # Navigate to the video name directory
        video_dir = self.segments_root / video_id
        video_name_dirs = [d for d in video_dir.iterdir() if d.is_dir()]
        video_name_dir = video_name_dirs[0]  # Take the first one

        # Find source audio files
        audio_files = self.find_audio_files(video_name_dir)
        if not audio_files:
            self.logger.error(f"No source audio files found for {video_id}")
            return False

        # Use the first audio file found
        source_audio = audio_files[0]
        self.logger.info(f"Using source audio: {source_audio}")

        # Load segment data
        segments_data = self.load_segment_data(video_name_dir / "analysis")
        if not segments_data:
            return False

        # Get scene timestamps
        scenes = self.get_scene_timestamps(segments_data)
        if not scenes:
            self.logger.error(f"No scene timestamps found for {video_id}")
            return False

        # Process each scene
        success_count = 0
        for segment_id, start_time, end_time in tqdm(scenes, desc=f"Processing {video_id}"):
            if self.extract_audio_segment(source_audio, video_name_dir, segment_id, start_time, end_time):
                success_count += 1
                self.processed_count += 1
            else:
                self.error_count += 1

        self.logger.info(f"Completed {video_id}: {success_count}/{len(scenes)} segments processed")
        return success_count > 0

    def process_all_videos(self) -> None:
        """Process all video directories in the segments root."""
        video_dirs = [d for d in self.segments_root.iterdir()
                     if d.is_dir() and d.name.startswith("video-")]

        if not video_dirs:
            self.logger.error(f"No video directories found in {self.segments_root}")
            return

        self.logger.info(f"Found {len(video_dirs)} video directories to process")

        start_time = time.time()
        successful_videos = 0

        for video_dir in sorted(video_dirs):
            video_id = video_dir.name
            if self.process_video_segments(video_id):
                successful_videos += 1

        end_time = time.time()
        processing_time = end_time - start_time

        # Print final summary
        self.print_summary(successful_videos, len(video_dirs), processing_time)

    def print_summary(self, successful_videos: int, total_videos: int, processing_time: float) -> None:
        """Print processing summary."""
        print("\n" + "="*60)
        print("AUDIO SEGMENT EXTRACTION SUMMARY")
        print("="*60)
        print(f"Videos Processed: {successful_videos}/{total_videos}")
        print(f"Audio Segments Created: {self.processed_count}")
        print(f"Segments Skipped (already exist): {self.skipped_count}")
        print(f"Errors: {self.error_count}")
        print(f"Total Processing Time: {processing_time:.2f} seconds")

        if processing_time > 0:
            segments_per_second = self.processed_count / processing_time
            print(f"Processing Rate: {segments_per_second:.1f} segments/second")

        print("="*60)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Extract audio segments matching existing video segments",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    # Process all videos
    python extract_audio_segments.py --segments-root /path/to/segments

    # Process specific video
    python extract_audio_segments.py --segments-root /path/to/segments --video-id video-1

    # Verbose logging
    python extract_audio_segments.py --segments-root /path/to/segments --log-level DEBUG
        """
    )

    parser.add_argument(
        "--segments-root",
        type=Path,
        required=True,
        help="Root directory containing video segments"
    )

    parser.add_argument(
        "--video-id",
        type=str,
        help="Specific video ID to process (e.g., video-1). If not provided, processes all videos."
    )

    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Logging level (default: INFO)"
    )

    args = parser.parse_args()

    # Validate segments root directory
    if not args.segments_root.exists():
        print(f"Error: Segments root directory does not exist: {args.segments_root}")
        sys.exit(1)

    if not args.segments_root.is_dir():
        print(f"Error: Segments root is not a directory: {args.segments_root}")
        sys.exit(1)

    # Create extractor and run
    extractor = AudioSegmentExtractor(args.segments_root, args.log_level)

    try:
        if args.video_id:
            extractor.process_video_segments(args.video_id)
        else:
            extractor.process_all_videos()
    except KeyboardInterrupt:
        print("\nProcessing interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()