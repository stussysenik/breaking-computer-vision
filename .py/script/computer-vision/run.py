#!/usr/bin/env python3
"""
Main Orchestration Script for Computer Vision Biomechanics Pipeline.

This script orchestrates the complete 3-phase computer vision pipeline:
1. 3D pose estimation using MMPose
2. Biomechanical analysis using physics engine
3. Visualization and video annotation

The script processes input videos and generates annotated output videos
with comprehensive biomechanical overlays.
"""

import argparse
import logging
import sys
import time
from pathlib import Path
from typing import Optional, Dict, Any
import numpy as np
import cv2
from tqdm import tqdm

# Import pipeline components
try:
    from run_perception import PoseExtractor
    from PhysicsEngine import create_physics_engine
    from CameraProjection import create_camera_projection
    from VisualizationEngine import create_visualization_engine
except ImportError as e:
    print(f"Error importing pipeline components: {e}")
    print("Please ensure all modules are in the same directory")
    sys.exit(1)


class BiomechanicsPipeline:
    """
    Complete computer vision biomechanics analysis pipeline.

    This class orchestrates pose estimation, physics calculations, and visualization
    to generate comprehensive biomechanical analysis videos.
    """

    def __init__(self, body_mass: float = 70.0, device: str = "cpu",
                 batch_size: int = 16, output_fps: Optional[float] = None):
        """
        Initialize biomechanics pipeline.

        Args:
            body_mass: Subject body mass in kilograms
            device: Device for pose estimation ('cpu' or 'cuda')
            batch_size: Batch size for pose processing
            output_fps: Output video frame rate (None to match input)
        """
        self.body_mass = body_mass
        self.device = device
        self.batch_size = batch_size
        self.output_fps = output_fps
        self.logger = logging.getLogger(__name__)

        # Initialize components (will be set when processing video)
        self.pose_extractor = None
        self.physics_engine = None
        self.camera_projection = None
        self.visualization_engine = None

        self.logger.info(f"BiomechanicsPipeline initialized:")
        self.logger.info(f"  Body mass: {body_mass} kg")
        self.logger.info(f"  Device: {device}")
        self.logger.info(f"  Batch size: {batch_size}")

    def process_video(self, input_video_path: Path, output_dir: Path,
                     enable_visualization: bool = True,
                     save_intermediate: bool = False) -> Dict[str, Any]:
        """
        Process a single video through the complete pipeline.

        Args:
            input_video_path: Path to input video
            output_dir: Directory for output files
            enable_visualization: Whether to generate annotated video
            save_intermediate: Whether to save intermediate files

        Returns:
            Dictionary containing processing results and file paths
        """
        self.logger.info(f"Processing video: {input_video_path}")

        # Create output directory
        output_dir.mkdir(parents=True, exist_ok=True)

        # Initialize video reader
        cap = cv2.VideoCapture(str(input_video_path))
        if not cap.isOpened():
            raise RuntimeError(f"Cannot open video: {input_video_path}")

        # Get video properties
        input_fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        cap.release()

        # Set output FPS
        output_fps = self.output_fps or input_fps

        self.logger.info(f"Video properties:")
        self.logger.info(f"  Resolution: {width}x{height}")
        self.logger.info(f"  Frames: {frame_count}")
        self.logger.info(f"  Input FPS: {input_fps:.2f}")
        self.logger.info(f"  Output FPS: {output_fps:.2f}")

        # Initialize pipeline components
        self._initialize_components(width, height, output_fps)

        results = {
            'input_video': str(input_video_path),
            'output_dir': str(output_dir),
            'video_properties': {
                'width': width,
                'height': height,
                'frame_count': frame_count,
                'fps': input_fps
            }
        }

        try:
            # Phase 1: Pose Estimation
            self.logger.info("Phase 1: Starting pose estimation...")
            pose_start_time = time.time()

            pose_data_path = output_dir / f"{input_video_path.stem}_3d_pose_data.npy"
            if pose_data_path.exists():
                self.logger.info(f"Loading existing pose data: {pose_data_path}")
                keypoints_3d = np.load(pose_data_path)
            else:
                keypoints_3d = self.pose_extractor.collate_pose_data(input_video_path, output_dir)
                if keypoints_3d is None:
                    raise RuntimeError("Pose estimation failed")

            pose_time = time.time() - pose_start_time
            self.logger.info(f"Pose estimation completed in {pose_time:.2f}s")
            results['pose_estimation_time'] = pose_time
            results['pose_data_path'] = str(pose_data_path)

            # Validate pose data
            if len(keypoints_3d) != frame_count:
                self.logger.warning(f"Pose data frame count mismatch: {len(keypoints_3d)} vs {frame_count}")

            # Phase 2: Physics Analysis
            self.logger.info("Phase 2: Starting physics analysis...")
            physics_start_time = time.time()

            physics_metrics = self.physics_engine.calculate_kinetic_metrics(keypoints_3d)
            movement_summary = self.physics_engine.analyze_movement_summary(keypoints_3d)

            physics_time = time.time() - physics_start_time
            self.logger.info(f"Physics analysis completed in {physics_time:.2f}s")
            results['physics_analysis_time'] = physics_time

            # Save physics results
            if save_intermediate:
                physics_data_path = output_dir / f"{input_video_path.stem}_physics_metrics.json"
                self.physics_engine.export_metrics(keypoints_3d, physics_data_path)
                results['physics_data_path'] = str(physics_data_path)

                summary_path = output_dir / f"{input_video_path.stem}_movement_summary.txt"
                self._save_movement_summary(movement_summary, summary_path)
                results['summary_path'] = str(summary_path)

            results['movement_summary'] = movement_summary

            # Phase 3: Visualization
            if enable_visualization:
                self.logger.info("Phase 3: Starting video visualization...")
                viz_start_time = time.time()

                output_video_path = output_dir / f"{input_video_path.stem}_annotated.mp4"
                self._create_annotated_video(
                    input_video_path, output_video_path, keypoints_3d, physics_metrics,
                    width, height, output_fps
                )

                viz_time = time.time() - viz_start_time
                self.logger.info(f"Video visualization completed in {viz_time:.2f}s")
                results['visualization_time'] = viz_time
                results['annotated_video_path'] = str(output_video_path)

            # Total processing time
            total_time = pose_time + physics_time
            if enable_visualization:
                total_time += viz_time

            results['total_processing_time'] = total_time
            results['processing_fps'] = frame_count / total_time

            self.logger.info(f"Pipeline completed successfully!")
            self.logger.info(f"Total processing time: {total_time:.2f}s")
            self.logger.info(f"Processing speed: {results['processing_fps']:.2f} fps")

            return results

        except Exception as e:
            self.logger.error(f"Pipeline failed: {e}")
            raise

    def _initialize_components(self, width: int, height: int, fps: float):
        """Initialize all pipeline components."""
        # Initialize pose extractor
        if self.pose_extractor is None:
            self.pose_extractor = PoseExtractor(device=self.device)

        # Initialize physics engine
        if self.physics_engine is None:
            self.physics_engine = create_physics_engine(
                body_mass=self.body_mass,
                sample_rate=fps
            )

        # Initialize camera projection
        if self.camera_projection is None:
            self.camera_projection = create_camera_projection(
                image_width=width,
                image_height=height
            )

        # Initialize visualization engine
        if self.visualization_engine is None:
            self.visualization_engine = create_visualization_engine(
                camera_projection=self.camera_projection,
                physics_engine=self.physics_engine,
                image_width=width,
                image_height=height
            )

    def _create_annotated_video(self, input_video_path: Path, output_video_path: Path,
                              keypoints_3d: np.ndarray, physics_metrics: Dict[str, np.ndarray],
                              width: int, height: int, fps: float):
        """
        Create annotated output video with biomechanical overlays.

        Args:
            input_video_path: Path to input video
            output_video_path: Path for output video
            keypoints_3d: 3D keypoints array
            physics_metrics: Physics metrics dictionary
            width: Video width
            height: Video height
            fps: Output frame rate
        """
        # Open input video
        cap = cv2.VideoCapture(str(input_video_path))
        if not cap.isOpened():
            raise RuntimeError(f"Cannot open input video: {input_video_path}")

        # Setup output video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(
            str(output_video_path),
            fourcc,
            fps,
            (width, height)
        )

        if not out.isOpened():
            raise RuntimeError(f"Cannot create output video: {output_video_path}")

        try:
            frame_count = len(keypoints_3d)
            progress_bar = tqdm(
                total=frame_count,
                desc="Creating annotated video",
                unit="frames"
            )

            frame_idx = 0
            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                if frame_idx >= frame_count:
                    break

                # Add biomechanical visualization
                annotated_frame = self.visualization_engine.draw_comprehensive_overlay(
                    frame, frame_idx, keypoints_3d, physics_metrics
                )

                # Write frame
                out.write(annotated_frame)

                frame_idx += 1
                progress_bar.update(1)

            progress_bar.close()

        finally:
            cap.release()
            out.release()

    def _save_movement_summary(self, summary: Dict[str, float], output_path: Path):
        """
        Save movement summary to text file.

        Args:
            summary: Movement summary dictionary
            output_path: Output file path
        """
        with open(output_path, 'w') as f:
            f.write("Biomechanical Analysis Summary\n")
            f.write("=" * 40 + "\n\n")

            for key, value in summary.items():
                if isinstance(value, float):
                    f.write(f"{key.replace('_', ' ').title()}: {value:.3f}\n")
                else:
                    f.write(f"{key.replace('_', ' ').title()}: {value}\n")


def main():
    """Main function for running the biomechanics pipeline."""
    parser = argparse.ArgumentParser(
        description="Computer Vision Biomechanics Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process video with default settings
  python run.py input.mp4 output_dir/

  # Process with custom body mass and GPU acceleration
  python run.py input.mp4 output_dir/ --mass 80.0 --device cuda

  # Process without visualization (analysis only)
  python run.py input.mp4 output_dir/ --no-visualization

  # Save intermediate files
  python run.py input.mp4 output_dir/ --save-intermediate

  # Process multiple videos
  python run.py video1.mp4 video2.mp4 output_dir/ --batch-size 32
        """
    )

    parser.add_argument('videos', nargs='+', type=Path,
                       help='Input video file(s)')
    parser.add_argument('output_dir', type=Path,
                       help='Output directory for results')
    parser.add_argument('--mass', type=float, default=70.0,
                       help='Subject body mass in kilograms (default: 70.0)')
    parser.add_argument('--device', default='cpu', choices=['cpu', 'cuda', 'cuda:0'],
                       help='Device for pose estimation (default: cpu)')
    parser.add_argument('--batch-size', type=int, default=16,
                       help='Batch size for pose processing (default: 16)')
    parser.add_argument('--output-fps', type=float,
                       help='Output video frame rate (default: match input)')
    parser.add_argument('--no-visualization', action='store_true',
                       help='Skip video generation (analysis only)')
    parser.add_argument('--save-intermediate', action='store_true',
                       help='Save intermediate analysis files')
    parser.add_argument('--log-level', default='INFO',
                       choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       help='Logging level (default: INFO)')

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        level=getattr(logging, args.log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    logger = logging.getLogger(__name__)

    # Validate inputs
    for video_path in args.videos:
        if not video_path.exists():
            logger.error(f"Input video not found: {video_path}")
            sys.exit(1)

        if not video_path.suffix.lower() in ['.mp4', '.avi', '.mov', '.mkv']:
            logger.warning(f"Unsupported video format: {video_path.suffix}")

    # Create output directory
    args.output_dir.mkdir(parents=True, exist_ok=True)

    # Initialize pipeline
    pipeline = BiomechanicsPipeline(
        body_mass=args.mass,
        device=args.device,
        batch_size=args.batch_size,
        output_fps=args.output_fps
    )

    # Process videos
    total_start_time = time.time()
    successful_videos = []
    failed_videos = []

    for video_path in args.videos:
        video_start_time = time.time()

        try:
            logger.info(f"Processing {video_path.name}...")

            # Create video-specific output directory
            video_output_dir = args.output_dir / video_path.stem

            results = pipeline.process_video(
                input_video_path=video_path,
                output_dir=video_output_dir,
                enable_visualization=not args.no_visualization,
                save_intermediate=args.save_intermediate
            )

            video_time = time.time() - video_start_time
            logger.info(f"✅ {video_path.name} completed in {video_time:.2f}s")

            successful_videos.append((video_path, results))

        except Exception as e:
            logger.error(f"❌ {video_path.name} failed: {e}")
            failed_videos.append((video_path, str(e)))

    # Generate final summary
    total_time = time.time() - total_start_time
    logger.info(f"\nPipeline Summary:")
    logger.info(f"  Total videos: {len(args.videos)}")
    logger.info(f"  Successful: {len(successful_videos)}")
    logger.info(f"  Failed: {len(failed_videos)}")
    logger.info(f"  Total time: {total_time:.2f}s")

    if successful_videos:
        avg_processing_time = np.mean([r[1]['total_processing_time'] for r in successful_videos])
        avg_processing_fps = np.mean([r[1]['processing_fps'] for r in successful_videos])
        logger.info(f"  Average processing time: {avg_processing_time:.2f}s per video")
        logger.info(f"  Average processing speed: {avg_processing_fps:.2f} fps")

    # Save summary report
    summary_path = args.output_dir / "pipeline_summary.txt"
    with open(summary_path, 'w') as f:
        f.write("Biomechanics Pipeline Summary\n")
        f.write("=" * 40 + "\n\n")
        f.write(f"Total processing time: {total_time:.2f}s\n")
        f.write(f"Videos processed: {len(successful_videos)}/{len(args.videos)}\n\n")

        if successful_videos:
            f.write("Successful Videos:\n")
            for video_path, results in successful_videos:
                f.write(f"  {video_path.name}: {results['total_processing_time']:.2f}s\n")

        if failed_videos:
            f.write("\nFailed Videos:\n")
            for video_path, error in failed_videos:
                f.write(f"  {video_path.name}: {error}\n")

    logger.info(f"Summary report saved to: {summary_path}")

    if failed_videos:
        sys.exit(1)


if __name__ == "__main__":
    main()