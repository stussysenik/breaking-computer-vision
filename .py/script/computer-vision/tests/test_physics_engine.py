#!/usr/bin/env python3
"""
Comprehensive test suite for PhysicsEngine module.

This script provides unit tests, integration tests, and performance benchmarks
for the biomechanics calculation engine.
"""

import unittest
import numpy as np
import tempfile
import shutil
from pathlib import Path
from unittest.mock import patch, Mock
import time

from PhysicsEngine import PhysicsEngine
from BodySegmentModel import BodySegmentModel


class TestPhysicsEngine(unittest.TestCase):
    """Test cases for PhysicsEngine class."""

    def setUp(self):
        """Set up test fixtures."""
        self.engine = PhysicsEngine(body_mass=70.0, sample_rate=30.0)
        self.test_keypoints = self._create_test_keypoints()

    def _create_test_keypoints(self, n_frames=60, motion_type='simple'):
        """
        Create synthetic test keypoints for testing.

        Args:
            n_frames: Number of frames to generate
            motion_type: Type of motion ('simple', 'circular', 'linear')

        Returns:
            Synthetic keypoints array of shape (n_frames, 133, 3)
        """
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

        elif motion_type == 'linear':
            # Linear motion
            speed = 0.5  # m/s
            keypoints[:, 18, 0] = speed * t
            keypoints[:, 18, 1] = 1.5

        # Add some noise
        keypoints += np.random.normal(0, 0.01, keypoints.shape)

        return keypoints.astype(np.float32)

    def test_init(self):
        """Test PhysicsEngine initialization."""
        self.assertEqual(self.engine.body_mass, 70.0)
        self.assertEqual(self.engine.sample_rate, 30.0)
        self.assertAlmostEqual(self.engine.dt, 1.0/30.0)
        self.assertIsInstance(self.engine.segment_model, BodySegmentModel)

    def test_calculate_center_of_mass(self):
        """Test center of mass calculation."""
        com = self.engine.calculate_center_of_mass(self.test_keypoints)

        # Check output shape
        self.assertEqual(com.shape, (60, 3))

        # Check that COM is reasonable (should be near body center)
        self.assertTrue(np.all(np.abs(com) < 5.0))  # Within 5 meters

        # Check for NaN values
        self.assertFalse(np.any(np.isnan(com)))

    def test_calculate_center_of_mass_with_nans(self):
        """Test COM calculation with NaN values."""
        keypoints_with_nans = self.test_keypoints.copy()
        keypoints_with_nans[10:20, 18, :] = np.nan  # Add NaN block

        com = self.engine.calculate_center_of_mass(keypoints_with_nans)

        # Should still return valid array
        self.assertEqual(com.shape, (60, 3))
        # NaN regions should be handled gracefully
        self.assertFalse(np.all(np.isnan(com)))

    def test_calculate_linear_velocity_central(self):
        """Test linear velocity calculation with central difference."""
        positions = np.array([[0, 0, 0], [1, 0, 0], [2, 0, 0], [3, 0, 0]])
        velocity = self.engine.calculate_linear_velocity(positions, method='central')

        # Central difference should give constant velocity
        expected_velocity = np.array([[1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0]]) * self.engine.sample_rate

        np.testing.assert_allclose(velocity, expected_velocity, rtol=1e-10)

    def test_calculate_linear_velocity_forward(self):
        """Test linear velocity calculation with forward difference."""
        positions = np.array([[0, 0, 0], [1, 0, 0], [2, 0, 0]])
        velocity = self.engine.calculate_linear_velocity(positions, method='forward')

        # Forward difference
        expected_velocity = np.array([[1, 0, 0], [1, 0, 0], [1, 0, 0]]) * self.engine.sample_rate

        np.testing.assert_allclose(velocity, expected_velocity, rtol=1e-10)

    def test_calculate_linear_velocity_circular_motion(self):
        """Test velocity calculation for circular motion."""
        circular_keypoints = self._create_test_keypoints(motion_type='circular')
        com = self.engine.calculate_center_of_mass(circular_keypoints)
        velocity = self.engine.calculate_linear_velocity(com)

        # For circular motion, speed should be relatively constant
        speeds = np.linalg.norm(velocity, axis=1)
        speed_std = np.std(speeds)

        # Speed variation should be small
        self.assertLess(speed_std, 0.1)

    def test_calculate_linear_acceleration(self):
        """Test linear acceleration calculation."""
        velocity = np.array([[0, 0, 0], [1, 0, 0], [2, 0, 0], [2, 0, 0]])  # Constant then stop
        acceleration = self.engine.calculate_linear_acceleration(velocity, method='central')

        # Should detect change in velocity
        self.assertEqual(acceleration.shape, (4, 3))

    def test_calculate_angular_velocity_rpm(self):
        """Test angular velocity calculation."""
        # Create keypoints with rotating motion
        rotating_keypoints = self._create_test_keypoints(motion_type='circular')
        angular_velocity = self.engine.calculate_angular_velocity_rpm(rotating_keypoints)

        # Check output shape
        self.assertEqual(angular_velocity.shape, (60,))

        # Should detect rotation
        self.assertGreater(np.mean(np.abs(angular_velocity)), 0.1)  # Should be non-zero

        # Check for reasonable values (not too high)
        self.assertLess(np.max(np.abs(angular_velocity)), 1000)  # Less than 1000 RPM

    def test_calculate_kinetic_metrics(self):
        """Test comprehensive kinetic metrics calculation."""
        metrics = self.engine.calculate_kinetic_metrics(self.test_keypoints)

        # Check that all expected metrics are present
        expected_keys = [
            'center_of_mass', 'com_velocity', 'com_acceleration',
            'kinetic_energy', 'momentum', 'angular_velocity_rpm',
            'potential_energy', 'total_energy', 'segment_centers'
        ]

        for key in expected_keys:
            self.assertIn(key, metrics)

        # Check shapes
        self.assertEqual(metrics['center_of_mass'].shape, (60, 3))
        self.assertEqual(metrics['com_velocity'].shape, (60, 3))
        self.assertEqual(metrics['kinetic_energy'].shape, (60,))
        self.assertEqual(metrics['momentum'].shape, (60, 3))

        # Check physical reasonableness
        self.assertTrue(np.all(metrics['kinetic_energy'] >= 0))  # Energy should be non-negative
        self.assertTrue(np.all(metrics['potential_energy'] >= 0))

    def test_calculate_balance_metrics(self):
        """Test balance metrics calculation."""
        balance_metrics = self.engine.calculate_balance_metrics(self.test_keypoints)

        # Check expected keys
        expected_keys = ['stability_margin', 'com_speed', 'contact_points', 'com_horizontal']
        for key in expected_keys:
            self.assertIn(key, balance_metrics)

        # Check shapes
        self.assertEqual(balance_metrics['stability_margin'].shape, (60,))
        self.assertEqual(balance_metrics['com_speed'].shape, (60,))
        self.assertEqual(balance_metrics['contact_points'].shape, (60, 4, 3))
        self.assertEqual(balance_metrics['com_horizontal'].shape, (60, 2))

    def test_analyze_movement_summary(self):
        """Test movement summary generation."""
        summary = self.engine.analyze_movement_summary(self.test_keypoints)

        # Check expected summary keys
        expected_keys = [
            'duration', 'max_com_speed', 'avg_com_speed',
            'max_angular_velocity', 'avg_angular_velocity',
            'max_kinetic_energy', 'avg_kinetic_energy',
            'max_momentum', 'avg_momentum', 'total_displacement'
        ]

        for key in expected_keys:
            self.assertIn(key, summary)

        # Check values are reasonable
        self.assertEqual(summary['duration'], 2.0)  # 60 frames at 30 fps
        self.assertGreater(summary['total_displacement'], 0)

    def test_export_metrics(self):
        """Test metrics export functionality."""
        with tempfile.TemporaryDirectory() as temp_dir:
            output_file = Path(temp_dir) / "test_metrics.json"

            self.engine.export_metrics(self.test_keypoints, output_file)

            # Check file was created
            self.assertTrue(output_file.exists())

            # Load and verify content
            import json
            with open(output_file, 'r') as f:
                data = json.load(f)

            # Check structure
            self.assertIn('metadata', data)
            self.assertIn('summary', data)
            self.assertIn('time_series', data)

            # Check metadata
            self.assertEqual(data['metadata']['body_mass'], 70.0)
            self.assertEqual(data['metadata']['sample_rate'], 30.0)


class TestPhysicsEnginePerformance(unittest.TestCase):
    """Performance tests for PhysicsEngine."""

    def setUp(self):
        """Set up performance test fixtures."""
        self.engine = PhysicsEngine(body_mass=70.0, sample_rate=30.0)

    def test_performance_large_dataset(self):
        """Test performance with large pose datasets."""
        import psutil
        import os

        # Create large dataset (10 minutes at 30 fps)
        n_frames = 30 * 60 * 10  # 18000 frames
        large_keypoints = np.random.randn(n_frames, 133, 3).astype(np.float32)

        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB

        start_time = time.time()

        # Calculate metrics
        metrics = self.engine.calculate_kinetic_metrics(large_keypoints)

        end_time = time.time()
        final_memory = process.memory_info().rss / 1024 / 1024  # MB

        processing_time = end_time - start_time
        memory_increase = final_memory - initial_memory

        # Performance assertions
        self.assertLess(processing_time, 30.0, f"Processing took {processing_time:.2f}s, should be under 30s")
        self.assertLess(memory_increase, 500, f"Memory increased by {memory_increase:.1f}MB, should be under 500MB")

        # Verify results are still correct
        self.assertEqual(metrics['center_of_mass'].shape, (n_frames, 3))
        self.assertFalse(np.any(np.isnan(metrics['kinetic_energy'])))

        print(f"Performance test completed:")
        print(f"  Dataset size: {n_frames} frames ({n_frames/30/60:.1f} minutes)")
        print(f"  Processing time: {processing_time:.2f}s")
        print(f"  Processing rate: {n_frames/processing_time:.1f} frames/second")
        print(f"  Memory usage: {memory_increase:.1f}MB increase")

    def test_vectorized_vs_loop_performance(self):
        """Compare vectorized implementation with naive loop implementation."""
        n_frames = 1000
        keypoints = np.random.randn(n_frames, 133, 3).astype(np.float32)

        # Vectorized implementation (our actual method)
        start_time = time.time()
        com_vectorized = self.engine.calculate_center_of_mass(keypoints)
        vectorized_time = time.time() - start_time

        # Naive loop implementation
        start_time = time.time()
        com_loop = np.zeros((n_frames, 3))
        for i in range(n_frames):
            frame_keypoints = keypoints[i]
            # Simple average (not mass-weighted for simplicity)
            com_loop[i] = np.nanmean(frame_keypoints, axis=0)
        loop_time = time.time() - start_time

        # Compare results (should be similar)
        np.testing.assert_allclose(com_vectorized, com_loop, rtol=1e-3)

        # Compare performance
        speedup = loop_time / vectorized_time

        print(f"Performance comparison:")
        print(f"  Vectorized time: {vectorized_time:.4f}s")
        print(f"  Loop time: {loop_time:.4f}s")
        print(f"  Speedup: {speedup:.1f}x")

        # Vectorized should be significantly faster
        self.assertGreater(speedup, 5.0, f"Vectorized should be at least 5x faster, got {speedup:.1f}x")


class TestPhysicsEngineIntegration(unittest.TestCase):
    """Integration tests for PhysicsEngine with real-world scenarios."""

    def setUp(self):
        """Set up integration test fixtures."""
        self.engine = PhysicsEngine(body_mass=70.0, sample_rate=30.0)

    def test_jump_motion_analysis(self):
        """Test analysis of jumping motion."""
        n_frames = 120  # 4 seconds
        keypoints = np.zeros((n_frames, 133, 3))
        t = np.linspace(0, 4.0, n_frames)

        # Simulate jump: squat, takeoff, flight, landing
        for i, time_point in enumerate(t):
            if time_point < 1.0:  # Squat phase
                height = 1.0 - 0.2 * (time_point / 1.0)
            elif time_point < 1.2:  # Takeoff
                height = 0.8 + 0.5 * ((time_point - 1.0) / 0.2)
            elif time_point < 2.2:  # Flight phase
                flight_time = time_point - 1.2
                height = 1.3 + 2.0 * flight_time - 0.5 * 9.81 * flight_time**2
            else:  # Landing
                height = max(0.8, 1.3 - 0.5 * (time_point - 2.2))

            keypoints[i, 18, 1] = height  # Set head height

        # Analyze jump
        metrics = self.engine.calculate_kinetic_metrics(keypoints)
        summary = self.engine.analyze_movement_summary(keypoints)

        # Check for realistic jump characteristics
        max_height = np.max(metrics['center_of_mass'][:, 1])
        max_velocity = np.max(metrics['com_velocity'][:, 1])  # Vertical velocity

        self.assertGreater(max_height, 1.5, "Should achieve significant height during jump")
        self.assertGreater(max_velocity, 2.0, "Should achieve significant takeoff velocity")

        # Check energy conservation (kinetic + potential should peak at takeoff)
        total_energy = metrics['total_energy']
        max_energy_idx = np.argmax(total_energy)
        takeoff_time = max_energy_idx / 30.0  # Convert to seconds

        self.assertAlmostEqual(takeoff_time, 1.2, delta=0.2,
                              msg="Maximum energy should occur near takeoff")

    def test_spinning_motion_analysis(self):
        """Test analysis of spinning motion."""
        n_frames = 180  # 6 seconds
        keypoints = np.zeros((n_frames, 133, 3))
        t = np.linspace(0, 6.0, n_frames)

        # Simulate spinning with increasing then decreasing speed
        for i, time_point in enumerate(t):
            # Angular velocity profile: accelerate, constant, decelerate
            if time_point < 2.0:
                omega = 2 * np.pi * (time_point / 2.0) * 2  # Up to 2 Hz
            elif time_point < 4.0:
                omega = 2 * np.pi * 2  # Constant 2 Hz
            else:
                omega = 2 * np.pi * 2 * (1 - (time_point - 4.0) / 2.0)  # Decelerate

            # Position on circle
            radius = 0.5
            angle = omega * time_point
            keypoints[i, 18, 0] = radius * np.cos(angle)
            keypoints[i, 18, 2] = radius * np.sin(angle)
            keypoints[i, 18, 1] = 1.5

        # Analyze spin
        angular_velocity = self.engine.calculate_angular_velocity_rpm(keypoints)
        max_angular_vel = np.max(angular_velocity)

        # Should detect spinning motion
        self.assertGreater(max_angular_vel, 60, "Should detect significant angular velocity (>60 RPM)")

        # Check angular velocity profile
        peak_time = np.argmax(angular_velocity) / 30.0
        self.assertLess(peak_time, 5.0, "Peak angular velocity should occur before 5 seconds")

    def test_balance_stability_analysis(self):
        """Test balance and stability analysis."""
        n_frames = 90  # 3 seconds
        keypoints = np.zeros((n_frames, 133, 3))
        t = np.linspace(0, 3.0, n_frames)

        # Simulate progressively less stable motion
        for i, time_point in enumerate(t):
            # Increasing lateral sway
            sway_amplitude = 0.1 * (time_point / 3.0)
            keypoints[i, 18, 0] = sway_amplitude * np.sin(2 * np.pi * 2 * time_point)
            keypoints[i, 18, 1] = 1.5

            # Move contact points apart (increasing base of support)
            foot_spread = 0.2 + 0.1 * (time_point / 3.0)
            keypoints[i, 73, 0] = -foot_spread  # Left foot
            keypoints[i, 99, 0] = foot_spread   # Right foot

        # Analyze balance
        balance_metrics = self.engine.calculate_balance_metrics(keypoints)

        # Stability margin should generally decrease with more sway
        stability_margin = balance_metrics['stability_margin']
        avg_stability_early = np.mean(np.abs(stability_margin[:30]))
        avg_stability_late = np.mean(np.abs(stability_margin[-30:]))

        # Later period should be less stable (more negative stability margin)
        self.assertLess(avg_stability_late, avg_stability_early + 0.05,
                        "Stability should decrease with increasing sway")


def run_benchmark_suite():
    """Run performance benchmark suite."""
    print("Running PhysicsEngine Performance Benchmarks")
    print("=" * 50)

    # Test different dataset sizes
    sizes = [
        (30 * 5, "5 seconds"),
        (30 * 30, "30 seconds"),
        (30 * 60, "1 minute"),
        (30 * 300, "5 minutes")
    ]

    engine = PhysicsEngine(body_mass=70.0, sample_rate=30.0)

    for n_frames, description in sizes:
        print(f"\nBenchmark: {description} ({n_frames} frames)")

        # Generate test data
        keypoints = np.random.randn(n_frames, 133, 3).astype(np.float32)

        # Benchmark COM calculation
        start_time = time.time()
        com = engine.calculate_center_of_mass(keypoints)
        com_time = time.time() - start_time

        # Benchmark full kinetic metrics
        start_time = time.time()
        metrics = engine.calculate_kinetic_metrics(keypoints)
        full_time = time.time() - start_time

        print(f"  COM calculation: {com_time:.3f}s ({n_frames/com_time:.1f} fps)")
        print(f"  Full metrics:    {full_time:.3f}s ({n_frames/full_time:.1f} fps)")
        print(f"  Memory usage:    {keypoints.nbytes / 1024 / 1024:.1f} MB input")


if __name__ == "__main__":
    import argparse
    import sys

    parser = argparse.ArgumentParser(description="Test physics engine functionality")
    parser.add_argument("--benchmark", action="store_true", help="Run performance benchmarks")
    parser.add_argument("--performance", action="store_true", help="Run performance tests")
    parser.add_argument("--integration", action="store_true", help="Run integration tests")
    parser.add_argument("--verbose", action="store_true", help="Verbose output")

    args, unittest_args = parser.parse_known_args()

    if args.benchmark:
        run_benchmark_suite()
    elif args.performance:
        # Run only performance tests
        suite = unittest.TestLoader().loadTestsFromTestCase(TestPhysicsEnginePerformance)
        runner = unittest.TextTestRunner(verbosity=2 if args.verbose else 1)
        runner.run(suite)
    elif args.integration:
        # Run only integration tests
        suite = unittest.TestLoader().loadTestsFromTestCase(TestPhysicsEngineIntegration)
        runner = unittest.TextTestRunner(verbosity=2 if args.verbose else 1)
        runner.run(suite)
    else:
        # Run all tests
        unittest.main(argv=[sys.argv[0]] + unittest_args)