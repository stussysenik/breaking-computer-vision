"""
Test suite for Computer Vision Biomechanics Pipeline.

This package contains unit tests, integration tests, and performance benchmarks
for all components of the computer vision biomechanics pipeline.
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
parent_dir = Path(__file__).parent.parent
sys.path.insert(0, str(parent_dir))

# Test utilities
def create_test_keypoints(n_frames=60, motion_type='simple'):
    """Create synthetic test keypoints for testing."""
    import numpy as np

    keypoints = np.zeros((n_frames, 133, 3))
    t = np.linspace(0, n_frames/30.0, n_frames)  # Time in seconds

    if motion_type == 'simple':
        # Simple sinusoidal motion for center keypoints
        keypoints[:, 18, 0] = 0.2 * np.sin(2 * np.pi * 0.5 * t)  # Head x
        keypoints[:, 18, 1] = 1.5 + 0.1 * np.cos(2 * np.pi * 1.0 * t)  # Head y
        keypoints[:, 18, 2] = 0.1 * np.sin(2 * np.pi * 0.3 * t)  # Head z

    elif motion_type == 'circular':
        # Circular motion
        radius = 0.3
        keypoints[:, 18, 0] = radius * np.cos(2 * np.pi * 0.5 * t)
        keypoints[:, 18, 2] = radius * np.sin(2 * np.pi * 0.5 * t)
        keypoints[:, 18, 1] = 1.5  # Constant height

    # Add some noise
    keypoints += np.random.normal(0, 0.01, keypoints.shape)

    return keypoints.astype(np.float32)


def run_all_tests():
    """Run all tests in the suite."""
    import unittest
    import os

    # Discover and run all tests
    loader = unittest.TestLoader()
    start_dir = os.path.dirname(__file__)
    suite = loader.discover(start_dir, pattern='test_*.py')

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result.wasSuccessful()


if __name__ == "__main__":
    print("Running Computer Vision Biomechanics Pipeline Test Suite")
    print("=" * 60)
    success = run_all_tests()

    if success:
        print("\n✅ All tests passed!")
    else:
        print("\n❌ Some tests failed!")
        exit(1)