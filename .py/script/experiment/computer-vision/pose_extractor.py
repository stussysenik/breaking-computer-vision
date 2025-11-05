#!/usr/bin/env python3
"""
3D Pose Extraction Script using MMPose RTMW3D model.

This script processes video files to extract 3D human pose data using the MMPose
framework. It outputs NumPy arrays containing 3D keypoints for each frame.

Usage:
    python pose_extractor.py <input_video> <output_directory> [--device <device>]
"""

import argparse
import logging
import sys
import time
from pathlib import Path
from typing import Generator, List, Dict, Any, Optional

import numpy as np
import cv2

# MMPose imports with graceful error handling
try:
    from mmpose.apis import MMPoseInferencer
    MMPose_AVAILABLE = True
except ImportError as e:
    print(f"Warning: MMPose not available: {e}")
    print("Please install MMPose: pip install mmpose")
    MMPose_AVAILABLE = False


class PoseExtractor:
    """
    Handles 3D pose extraction from video files using MMPose RTMW3D model.

    This class implements a "bake-then-use" pattern where expensive pose
    inference is performed once and saved to disk for multiple downstream uses.
    """

    def __init__(self, device: str = "cpu", model_alias: str = "human3d"):
        """
        Initialize pose extractor.

        Args:
            device: Device to run inference on ('cpu', 'cuda', 'cuda:0', etc.)
            model_alias: MMPose model alias (default: 'human3d' for RTMW3D)
        """
        self.device = device
        self.model_alias = model_alias
        self.logger = logging.getLogger(__name__)

        if not MMPose_AVAILABLE:
            raise ImportError("MMPose is required for pose extraction")

        self.inferencer = None
        self._setup_inferencer()

    def _setup_inferencer(self):
        """Initialize MMPose inferencer with error handling."""
        try:
            self.logger.info(f"Initializing MMPoseInferencer with model '{self.model_alias}'")
            self.inferencer = MMPoseInferencer(
                pose2d=self.model_alias,  # RTMW3D uses pose2d alias for 3D
                device=self.device,
                show_progress=False
            )
            self.logger.info("MMPoseInferencer initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize MMPoseInferencer: {e}")
            raise RuntimeError(f"Could not initialize pose inference: {e}")

    def validate_video(self, video_path: Path) -> bool:
        """
        Validate video file format and accessibility.

        Args:
            video_path: Path to video file

        Returns:
            True if video is valid, False otherwise
        """
        if not video_path.exists():
            self.logger.error(f"Video file not found: {video_path}")
            return False

        if not video_path.suffix.lower() in ['.mp4', '.avi', '.mov', '.mkv']:
            self.logger.warning(f"Unsupported video format: {video_path.suffix}")

        # Test video opening
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            self.logger.error(f"Cannot open video file: {video_path}")
            cap.release()
            return False

        # Check if video has frames
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        cap.release()

        if frame_count <= 0:
            self.logger.error(f"Video has no frames: {video_path}")
            return False

        if fps <= 0:
            self.logger.error(f"Video has invalid FPS: {fps}")
            return False

        self.logger.info(f"Video validated: {frame_count} frames @ {fps:.2f} FPS")
        return True

    def extract_poses_lazy(self, video_path: Path, batch_size: int = 16) -> Generator[List[Dict[str, Any]], None, None]:
        """
        Extract poses from video using lazy inference with generator pattern.

        This method processes video frames in batches and yields results as they
        become available, reducing memory usage for large videos.

        Args:
            video_path: Path to video file
            batch_size: Number of frames to process at once

        Yields:
            List of pose prediction dictionaries for each batch
        """
        self.logger.info(f"Starting pose extraction for {video_path}")

        # Open video
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise RuntimeError(f"Cannot open video: {video_path}")

        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS)

        self.logger.info(f"Processing {total_frames} frames @ {fps:.2f} FPS")

        batch_frames = []
        batch_indices = []

        try:
            frame_idx = 0
            pbar = None

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                batch_frames.append(frame)
                batch_indices.append(frame_idx)

                # Process batch when full or at end of video
                if len(batch_frames) >= batch_size or frame_idx == total_frames - 1:
                    start_time = time.time()

                    # Run MMPose inference
                    results = self.inferencer(
                        batch_frames,
                        return_datasample=True,
                        batch_size=len(batch_frames)
                    )

                    processing_time = time.time() - start_time

                    # Initialize progress bar on first batch
                    if pbar is None:
                        from tqdm import tqdm
                        pbar = tqdm(total=total_frames, desc="Extracting poses")

                    pbar.update(len(batch_frames))

                    # Yield results with metadata
                    yield {
                        'frame_indices': batch_indices,
                        'predictions': results,
                        'processing_time': processing_time,
                        'batch_info': {
                            'batch_size': len(batch_frames),
                            'total_frames': total_frames,
                            'fps': fps
                        }
                    }

                    # Clear batch
                    batch_frames = []
                    batch_indices = []

                frame_idx += 1

            if pbar:
                pbar.close()

        except Exception as e:
            self.logger.error(f"Error during pose extraction: {e}")
            raise
        finally:
            cap.release()

    def collate_pose_data(self, video_path: Path, output_dir: Path) -> Optional[np.ndarray]:
        """
        Extract and collate 3D pose data from video into single NumPy array.

        This method processes the entire video and extracts 3D coordinates for
        the first detected person in each frame, outputting a (N, 133, 3) array.

        Args:
            video_path: Path to input video
            output_dir: Directory to save output files

        Returns:
            NumPy array of shape (N, 133, 3) with 3D keypoint coordinates,
            or None if extraction failed
        """
        if not self.validate_video(video_path):
            return None

        self.logger.info(f"Collating pose data for {video_path.name}")

        pose_frames = []
        processing_times = []
        total_start_time = time.time()

        try:
            # Process video in batches
            for batch_result in self.extract_poses_lazy(video_path):
                processing_times.append(batch_result['processing_time'])

                # Extract 3D poses from batch results
                for i, frame_predictions in enumerate(batch_result['predictions']):
                    frame_idx = batch_result['frame_indices'][i]

                    # MMPose returns list of predictions for each detected person
                    if len(frame_predictions.pred_instances) > 0:
                        # Get first person's keypoints (133 keypoints, 3D)
                        keypoints_3d = frame_predictions.pred_instances[0].keypoints

                        # Convert to numpy array if needed
                        if hasattr(keypoints_3d, 'cpu'):  # PyTorch tensor
                            keypoints_3d = keypoints_3d.cpu().numpy()

                        # Ensure we have the expected shape (133, 3)
                        if len(keypoints_3d.shape) == 2 and keypoints_3d.shape[1] == 3:
                            pose_frames.append(keypoints_3d.astype(np.float32))
                        else:
                            self.logger.warning(f"Unexpected keypoint shape at frame {frame_idx}: {keypoints_3d.shape}")
                            # Insert NaN array for failed frame
                            pose_frames.append(np.full((133, 3), np.nan, dtype=np.float32))
                    else:
                        # No person detected in frame
                        pose_frames.append(np.full((133, 3), np.nan, dtype=np.float32))

            if not pose_frames:
                self.logger.error("No pose data extracted from video")
                return None

            # Stack all frame poses into single array
            pose_array = np.stack(pose_frames, axis=0)  # Shape: (N, 133, 3)

            # Save pose data
            output_file = output_dir / f"{video_path.stem}_3d_pose_data.npy"
            np.save(output_file, pose_array)

            # Log processing statistics
            total_time = time.time() - total_start_time
            avg_fps = len(pose_array) / total_time
            avg_processing_time = np.mean(processing_times) if processing_times else 0

            self.logger.info(f"Pose extraction completed:")
            self.logger.info(f"  Output: {output_file}")
            self.logger.info(f"  Shape: {pose_array.shape}")
            self.logger.info(f"  Total time: {total_time:.2f}s")
            self.logger.info(f"  Average FPS: {avg_fps:.2f}")
            self.logger.info(f"  Average batch time: {avg_processing_time:.3f}s")

            return pose_array

        except Exception as e:
            self.logger.error(f"Failed to collate pose data: {e}")
            return None

    def validate_output(self, pose_array: np.ndarray, video_path: Path) -> bool:
        """
        Validate the extracted pose data array.

        Args:
            pose_array: NumPy array of pose data
            video_path: Original video path for error reporting

        Returns:
            True if validation passes, False otherwise
        """
        if pose_array is None:
            self.logger.error("Pose array is None")
            return False

        if len(pose_array.shape) != 3:
            self.logger.error(f"Invalid pose array shape: {pose_array.shape}, expected (N, 133, 3)")
            return False

        if pose_array.shape[1] != 133:
            self.logger.error(f"Invalid keypoint count: {pose_array.shape[1]}, expected 133")
            return False

        if pose_array.shape[2] != 3:
            self.logger.error(f"Invalid coordinate dimension: {pose_array.shape[2]}, expected 3")
            return False

        # Check for reasonable coordinate ranges (in meters)
        coord_min, coord_max = np.nanmin(pose_array), np.nanmax(pose_array)
        if coord_min < -10 or coord_max > 10:
            self.logger.warning(f"Unusual coordinate range: [{coord_min:.3f}, {coord_max:.3f}]")

        # Check data type
        if pose_array.dtype != np.float32:
            self.logger.warning(f"Unexpected data type: {pose_array.dtype}, expected float32")

        # Calculate percentage of valid (non-NaN) keypoints
        valid_keypoints = np.sum(~np.isnan(pose_array))
        total_keypoints = pose_array.size
        valid_percentage = (valid_keypoints / total_keypoints) * 100

        self.logger.info(f"Pose data validation passed:")
        self.logger.info(f"  Valid keypoints: {valid_percentage:.1f}%")
        self.logger.info(f"  Coordinate range: [{coord_min:.3f}, {coord_max:.3f}] meters")

        return True


def main():
    """Main function for pose extraction."""
    parser = argparse.ArgumentParser(description="Extract 3D poses from video using MMPose")
    parser.add_argument("input_video", type=Path, help="Input video file path")
    parser.add_argument("output_dir", type=Path, help="Output directory for pose data")
    parser.add_argument("--device", default="cpu", help="Device for inference (cpu/cuda)")
    parser.add_argument("--batch-size", type=int, default=16, help="Batch size for processing")
    parser.add_argument("--log-level", default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"])

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        level=getattr(logging, args.log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    logger = logging.getLogger(__name__)

    if not MMPose_AVAILABLE:
        logger.error("MMPose is not installed. Please run: pip install mmpose")
        sys.exit(1)

    # Create output directory
    args.output_dir.mkdir(parents=True, exist_ok=True)

    # Validate input
    if not args.input_video.exists():
        logger.error(f"Input video not found: {args.input_video}")
        sys.exit(1)

    try:
        # Initialize pose extractor
        extractor = PoseExtractor(device=args.device)

        # Extract poses
        pose_array = extractor.collate_pose_data(args.input_video, args.output_dir)

        if pose_array is None:
            logger.error("Pose extraction failed")
            sys.exit(1)

        # Validate output
        if not extractor.validate_output(pose_array, args.input_video):
            logger.error("Output validation failed")
            sys.exit(1)

        logger.info("✅ Pose extraction completed successfully!")

    except KeyboardInterrupt:
        logger.info("Pose extraction interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()