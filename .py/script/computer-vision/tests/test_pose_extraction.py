#!/usr/bin/env python3
"""
Test script for pose extraction functionality.

This script provides comprehensive testing for the run_perception.py module,
including unit tests, integration tests, and performance benchmarks.
"""

import unittest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
import numpy as np
import cv2

# Import the modules we're testing
from run_perception import PoseExtractor


class TestPoseExtractor(unittest.TestCase):
    """Test cases for PoseExtractor class."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = Path(tempfile.mkdtemp())
        self.test_video_path = self.temp_dir / "test_video.mp4"

        # Create a minimal test video
        self._create_test_video()

    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir)

    def _create_test_video(self, width=640, height=480, fps=30, frames=10):
        """Create a simple test video file."""
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(str(self.test_video_path), fourcc, fps, (width, height))

        for i in range(frames):
            # Create a simple frame with some variation
            frame = np.random.randint(0, 255, (height, width, 3), dtype=np.uint8)
            out.write(frame)

        out.release()

    def test_init_with_mock_mmpose(self):
        """Test PoseExtractor initialization with mocked MMPose."""
        with patch('run_perception.MMPoseInferencer') as mock_inferencer:
            mock_instance = Mock()
            mock_inferencer.return_value = mock_instance

            extractor = PoseExtractor(device="cpu")

            self.assertEqual(extractor.device, "cpu")
            self.assertEqual(extractor.model_alias, "human3d")
            mock_inferencer.assert_called_once()

    def test_validate_video_exists(self):
        """Test video validation for existing file."""
        with patch('run_perception.MMPoseInferencer'):
            extractor = PoseExtractor(device="cpu")
            self.assertTrue(extractor.validate_video(self.test_video_path))

    def test_validate_video_missing(self):
        """Test video validation for missing file."""
        with patch('run_perception.MMPoseInferencer'):
            extractor = PoseExtractor(device="cpu")
            missing_path = self.temp_dir / "missing.mp4"
            self.assertFalse(extractor.validate_video(missing_path))

    def test_validate_output_correct_shape(self):
        """Test output validation with correct array shape."""
        with patch('run_perception.MMPoseInferencer'):
            extractor = PoseExtractor(device="cpu")

            # Create valid pose array (N=10 frames, 133 keypoints, 3D coords)
            pose_array = np.random.rand(10, 133, 3).astype(np.float32)

            self.assertTrue(extractor.validate_output(pose_array, self.test_video_path))

    def test_validate_output_wrong_shape(self):
        """Test output validation with incorrect array shape."""
        with patch('run_perception.MMPoseInferencer'):
            extractor = PoseExtractor(device="cpu")

            # Create invalid pose array (wrong number of keypoints)
            pose_array = np.random.rand(10, 100, 3).astype(np.float32)

            self.assertFalse(extractor.validate_output(pose_array, self.test_video_path))

    def test_validate_output_none(self):
        """Test output validation with None input."""
        with patch('run_perception.MMPoseInferencer'):
            extractor = PoseExtractor(device="cpu")

            self.assertFalse(extractor.validate_output(None, self.test_video_path))

    def test_collate_pose_data_mock_inference(self):
        """Test pose data collation with mocked inference."""
        # Mock MMPose inference results
        mock_inference_results = []
        for i in range(5):  # 5 frames
            mock_result = Mock()
            mock_result.pred_instances = [Mock()]
            # Create mock keypoints (133, 3)
            mock_keypoints = np.random.rand(133, 3).astype(np.float32)
            mock_result.pred_instances[0].keypoints = mock_keypoints
            mock_inference_results.append(mock_result)

        with patch('run_perception.MMPoseInferencer') as mock_inferencer_class:
            mock_inferencer = Mock()
            mock_inferencer_class.return_value = mock_inferencer

            # Mock the inference call to return our mock results
            mock_inferencer.return_value = mock_inference_results

            extractor = PoseExtractor(device="cpu")

            # Test collation
            pose_array = extractor.collate_pose_data(self.test_video_path, self.temp_dir)

            # Verify results
            self.assertIsNotNone(pose_array)
            self.assertEqual(pose_array.shape, (5, 133, 3))
            self.assertEqual(pose_array.dtype, np.float32)

            # Verify output file was created
            expected_file = self.temp_dir / f"{self.test_video_path.stem}_3d_pose_data.npy"
            self.assertTrue(expected_file.exists())


class TestPoseExtractionPerformance(unittest.TestCase):
    """Performance tests for pose extraction."""

    def setUp(self):
        """Set up performance test fixtures."""
        self.temp_dir = Path(tempfile.mkdtemp())
        self.test_video_path = self.temp_dir / "performance_test.mp4"
        self._create_large_test_video()

    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir)

    def _create_large_test_video(self, width=640, height=480, fps=30, frames=30):
        """Create a larger test video for performance testing."""
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(str(self.test_video_path), fourcc, fps, (width, height))

        for i in range(frames):
            # Create frames with more realistic content
            frame = np.zeros((height, width, 3), dtype=np.uint8)
            # Add some moving circles to simulate motion
            center = (int(width/2 + 50*np.sin(i*0.2)), int(height/2 + 30*np.cos(i*0.2)))
            cv2.circle(frame, center, 30, (255, 255, 255), -1)
            out.write(frame)

        out.release()

    def test_memory_usage_with_large_video(self):
        """Test that memory usage stays reasonable with larger videos."""
        import psutil
        import os

        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB

        # Mock the heavy MMPose operations to focus on memory management
        mock_keypoints = np.random.rand(133, 3).astype(np.float32)

        with patch('run_perception.MMPoseInferencer') as mock_inferencer_class:
            mock_inferencer = Mock()
            mock_inferencer_class.return_value = mock_inferencer

            # Mock inference to return consistent results
            def mock_inference_side_effect(frames, **kwargs):
                return [Mock(pred_instances=[Mock(keypoints=mock_keypoints)]) for _ in range(len(frames))]

            mock_inferencer.side_effect = mock_inference_side_effect

            extractor = PoseExtractor(device="cpu")

            # Extract poses
            pose_array = extractor.collate_pose_data(self.test_video_path, self.temp_dir)

            # Check memory usage
            final_memory = process.memory_info().rss / 1024 / 1024  # MB
            memory_increase = final_memory - initial_memory

            # Memory increase should be reasonable (less than 100MB for this test)
            self.assertLess(memory_increase, 100,
                           f"Memory usage increased by {memory_increase:.1f}MB, which seems excessive")

            # Verify result is still correct
            self.assertIsNotNone(pose_array)
            self.assertEqual(pose_array.shape[0], 30)  # Should have 30 frames


class TestPoseExtractionIntegration(unittest.TestCase):
    """Integration tests for the full pose extraction pipeline."""

    def setUp(self):
        """Set up integration test fixtures."""
        self.temp_dir = Path(tempfile.mkdtemp())
        self.test_video_path = self.temp_dir / "integration_test.mp4"
        self._create_realistic_test_video()

    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir)

    def _create_realistic_test_video(self, width=1280, height=720, fps=24, frames=60):
        """Create a more realistic test video."""
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(str(self.test_video_path), fourcc, fps, (width, height))

        for i in range(frames):
            # Create more realistic frame content
            frame = np.random.randint(50, 200, (height, width, 3), dtype=np.uint8)

            # Add a "person" (rectangular shape) that moves
            person_width, person_height = 60, 180
            person_x = int(width/2 + 100*np.sin(i*0.1))
            person_y = int(height/2 + 50*np.cos(i*0.05))

            x1 = max(0, person_x - person_width//2)
            y1 = max(0, person_y - person_height//2)
            x2 = min(width, person_x + person_width//2)
            y2 = min(height, person_y + person_height//2)

            frame[y1:y2, x1:x2] = np.random.randint(100, 255, (y2-y1, x2-x1, 3))
            out.write(frame)

        out.release()

    @unittest.skipIf(True, "Requires actual MMPose installation - run manually for testing")
    def test_end_to_end_pose_extraction(self):
        """Test complete pose extraction pipeline (requires MMPose)."""
        # This test requires actual MMPose installation
        # Run manually with: python -m unittest test_pose_extraction.TestPoseExtractionIntegration.test_end_to_end_pose_extraction

        extractor = PoseExtractor(device="cpu")

        # Validate video
        self.assertTrue(extractor.validate_video(self.test_video_path))

        # Extract poses
        pose_array = extractor.collate_pose_data(self.test_video_path, self.temp_dir)

        # Validate results
        self.assertIsNotNone(pose_array)
        self.assertEqual(pose_array.shape[1], 133)  # 133 keypoints
        self.assertEqual(pose_array.shape[2], 3)   # 3D coordinates

        # Validate output
        self.assertTrue(extractor.validate_output(pose_array, self.test_video_path))

        # Check output file
        output_file = self.temp_dir / f"{self.test_video_path.stem}_3d_pose_data.npy"
        self.assertTrue(output_file.exists())

        # Verify saved data matches returned data
        saved_data = np.load(output_file)
        np.testing.assert_array_equal(pose_array, saved_data)


def run_benchmark(video_path: Path, output_dir: Path, device: str = "cpu"):
    """
    Run performance benchmark for pose extraction.

    Args:
        video_path: Path to test video
        output_dir: Output directory
        device: Device for inference
    """
    print(f"Running pose extraction benchmark...")
    print(f"Video: {video_path}")
    print(f"Device: {device}")
    print(f"Output: {output_dir}")

    try:
        with patch('run_perception.MMPoseInferencer') as mock_inferencer_class:
            mock_inferencer = Mock()
            mock_inferencer_class.return_value = mock_inferencer

            # Create realistic mock keypoints
            mock_keypoints = np.random.rand(133, 3).astype(np.float32)

            def mock_inference_side_effect(frames, **kwargs):
                # Simulate processing time based on device
                import time
                time.sleep(0.01 if device == "cpu" else 0.001)
                return [Mock(pred_instances=[Mock(keypoints=mock_keypoints)]) for _ in range(len(frames))]

            mock_inferencer.side_effect = mock_inference_side_effect

            extractor = PoseExtractor(device=device)

            # Measure performance
            import time
            start_time = time.time()

            pose_array = extractor.collate_pose_data(video_path, output_dir)

            end_time = time.time()

            if pose_array is not None:
                processing_time = end_time - start_time
                fps = len(pose_array) / processing_time

                print(f"✅ Benchmark completed:")
                print(f"  Frames processed: {len(pose_array)}")
                print(f"  Processing time: {processing_time:.2f}s")
                print(f"  Average FPS: {fps:.2f}")
                print(f"  Output shape: {pose_array.shape}")
            else:
                print("❌ Benchmark failed")

    except Exception as e:
        print(f"❌ Benchmark error: {e}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Test pose extraction functionality")
    parser.add_argument("--benchmark", action="store_true", help="Run performance benchmark")
    parser.add_argument("--video", type=Path, help="Video file for benchmarking")
    parser.add_argument("--device", default="cpu", help="Device for inference")

    args, unittest_args = parser.parse_known_args()

    if args.benchmark:
        if not args.video:
            print("Error: --video path required for benchmark")
            sys.exit(1)

        output_dir = Path("benchmark_output")
        output_dir.mkdir(exist_ok=True)

        run_benchmark(args.video, output_dir, args.device)
    else:
        # Run unit tests
        unittest.main(argv=[sys.argv[0]] + unittest_args)