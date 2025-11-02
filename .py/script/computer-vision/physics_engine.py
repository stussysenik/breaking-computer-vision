#!/usr/bin/env python3
"""
Vectorized Biomechanics Engine for Human Motion Analysis.

This module implements high-performance biomechanical calculations using NumPy
vectorization for analyzing 3D pose data extracted from dance videos.

The engine calculates center of mass, velocities, kinetic energy, momentum,
and other biomechanical metrics essential for scientific dance analysis.
"""

import numpy as np
import logging
from typing import Dict, List, Tuple, Optional, Union
from pathlib import Path
from scipy import signal

from body_segment_model import BodySegmentModel


class PhysicsEngine:
    """
    High-performance vectorized biomechanics engine.

    This class implements scientific biomechanical calculations using NumPy
    vectorization for optimal performance on large pose datasets.
    """

    def __init__(self, body_mass: float = 70.0, sample_rate: float = 30.0):
        """
        Initialize physics engine.

        Args:
            body_mass: Total body mass in kilograms
            sample_rate: Video frame rate in Hz (frames per second)
        """
        self.body_mass = body_mass
        self.sample_rate = sample_rate
        self.dt = 1.0 / sample_rate  # Time step in seconds
        self.logger = logging.getLogger(__name__)

        # Initialize body segment model
        self.segment_model = BodySegmentModel(target_mass=body_mass)

        # Physical constants
        self.gravity = 9.81  # m/s²

        self.logger.info(f"PhysicsEngine initialized:")
        self.logger.info(f"  Body mass: {body_mass} kg")
        self.logger.info(f"  Sample rate: {sample_rate} Hz")
        self.logger.info(f"  Time step: {self.dt:.4f} s")

    def calculate_center_of_mass(self, keypoints_3d: np.ndarray) -> np.ndarray:
        """
        Calculate body center of mass using mass-weighted average.

        Args:
            keypoints_3d: 3D keypoints array of shape (N, 133, 3)

        Returns:
            Center of mass array of shape (N, 3)
        """
        self.logger.debug("Calculating center of mass")

        # Handle NaN values and calculate mass-weighted average
        keypoints_clean = np.nan_to_num(keypoints_3d, nan=0.0)

        # Use mass weights from body segment model
        com = np.average(keypoints_clean, axis=1, weights=self.segment_model.mass_weights_vector)

        return com

    def calculate_linear_velocity(self, positions: np.ndarray, method: str = 'central') -> np.ndarray:
        """
        Calculate linear velocity using vectorized gradient operations.

        Args:
            positions: Position array of shape (N, 3)
            method: Method for velocity calculation ('central', 'forward', 'backward')

        Returns:
            Velocity array of shape (N, 3) in m/s
        """
        self.logger.debug(f"Calculating linear velocity using {method} method")

        if method == 'central':
            # Central difference (more accurate)
            velocity = np.zeros_like(positions)
            velocity[1:-1] = (positions[2:] - positions[:-2]) / (2 * self.dt)
            velocity[0] = (positions[1] - positions[0]) / self.dt
            velocity[-1] = (positions[-1] - positions[-2]) / self.dt

        elif method == 'forward':
            # Forward difference
            velocity = np.zeros_like(positions)
            velocity[:-1] = (positions[1:] - positions[:-1]) / self.dt
            velocity[-1] = velocity[-2]  # Copy last valid value

        elif method == 'backward':
            # Backward difference
            velocity = np.zeros_like(positions)
            velocity[1:] = (positions[1:] - positions[:-1]) / self.dt
            velocity[0] = velocity[1]  # Copy first valid value

        else:
            raise ValueError(f"Unknown velocity calculation method: {method}")

        return velocity

    def calculate_linear_acceleration(self, velocity: np.ndarray, method: str = 'central') -> np.ndarray:
        """
        Calculate linear acceleration using vectorized gradient operations.

        Args:
            velocity: Velocity array of shape (N, 3)
            method: Method for acceleration calculation

        Returns:
            Acceleration array of shape (N, 3) in m/s²
        """
        self.logger.debug(f"Calculating linear acceleration using {method} method")

        if method == 'central':
            # Central difference
            acceleration = np.zeros_like(velocity)
            acceleration[1:-1] = (velocity[2:] - velocity[:-2]) / (2 * self.dt)
            acceleration[0] = (velocity[1] - velocity[0]) / self.dt
            acceleration[-1] = (velocity[-1] - velocity[-2]) / self.dt

        elif method == 'forward':
            acceleration = np.zeros_like(velocity)
            acceleration[:-1] = (velocity[1:] - velocity[:-1]) / self.dt
            acceleration[-1] = acceleration[-2]

        else:
            raise ValueError(f"Unknown acceleration calculation method: {method}")

        return acceleration

    def calculate_angular_velocity_rpm(self, keypoints_3d: np.ndarray,
                                     axis_points: Tuple[int, int] = (28, 49)) -> np.ndarray:
        """
        Calculate angular velocity around shoulder axis in RPM.

        This method calculates rotation around the axis connecting left and right
        shoulders, useful for analyzing spinning movements in dance.

        Args:
            keypoints_3d: 3D keypoints array of shape (N, 133, 3)
            axis_points: Keypoint indices defining rotation axis (left_shoulder, right_shoulder)

        Returns:
            Angular velocity array of shape (N,) in RPM
        """
        self.logger.debug("Calculating angular velocity around shoulder axis")

        left_shoulder = keypoints_3d[:, axis_points[0], :]
        right_shoulder = keypoints_3d[:, axis_points[1], :]

        # Calculate shoulder axis vector
        shoulder_axis = right_shoulder - left_shoulder
        shoulder_axis_norm = np.linalg.norm(shoulder_axis, axis=1, keepdims=True)
        shoulder_axis = shoulder_axis / (shoulder_axis_norm + 1e-8)

        # Use head position as reference point for rotation
        head_pos = keypoints_3d[:, 18, :]  # head_center

        # Project head position onto plane perpendicular to shoulder axis
        # This gives us the rotation radius
        shoulder_center = (left_shoulder + right_shoulder) / 2
        head_relative = head_pos - shoulder_center

        # Project onto plane perpendicular to shoulder axis
        head_proj = head_relative - np.sum(head_relative * shoulder_axis, axis=1, keepdims=True) * shoulder_axis
        radius = np.linalg.norm(head_proj, axis=1)

        # Calculate angular velocity using cross product
        head_velocity = self.calculate_linear_velocity(head_pos)
        angular_velocity_vec = np.cross(head_velocity, shoulder_axis)
        angular_velocity_mag = np.linalg.norm(angular_velocity_vec, axis=1)

        # Convert to RPM (rad/s to RPM)
        angular_velocity_rpm = angular_velocity_mag * 60.0 / (2 * np.pi)

        # Smooth the result to reduce noise
        angular_velocity_rpm_smooth = self._smooth_signal(angular_velocity_rpm, window_length=5)

        return angular_velocity_rpm_smooth

    def calculate_kinetic_metrics(self, keypoints_3d: np.ndarray) -> Dict[str, np.ndarray]:
        """
        Calculate comprehensive kinetic metrics.

        Args:
            keypoints_3d: 3D keypoints array of shape (N, 133, 3)

        Returns:
            Dictionary containing various kinetic metrics
        """
        self.logger.info("Calculating kinetic metrics")

        # Calculate center of mass and its derivatives
        com = self.calculate_center_of_mass(keypoints_3d)
        com_velocity = self.calculate_linear_velocity(com)
        com_acceleration = self.calculate_linear_acceleration(com_velocity)

        # Calculate segment centers of mass
        segment_coms = {}
        for segment_name in self.segment_model.segment_definitions.keys():
            segment_com = self.segment_model.get_segment_center_of_mass(segment_name, keypoints_3d)
            if segment_com is not None:
                segment_coms[segment_name] = segment_com

        # Calculate kinetic energy
        kinetic_energy = self._calculate_kinetic_energy(keypoints_3d, com_velocity, segment_coms)

        # Calculate momentum
        momentum = self._calculate_momentum(com_velocity)

        # Calculate angular velocity (shoulder rotation)
        angular_velocity = self.calculate_angular_velocity_rpm(keypoints_3d)

        # Calculate potential energy (assuming ground plane at y=0)
        potential_energy = self.body_mass * self.gravity * np.maximum(com[:, 1], 0)

        # Calculate total mechanical energy
        total_energy = kinetic_energy + potential_energy

        return {
            'center_of_mass': com,
            'com_velocity': com_velocity,
            'com_acceleration': com_acceleration,
            'kinetic_energy': kinetic_energy,
            'momentum': momentum,
            'angular_velocity_rpm': angular_velocity,
            'potential_energy': potential_energy,
            'total_energy': total_energy,
            'segment_centers': segment_coms
        }

    def _calculate_kinetic_energy(self, keypoints_3d: np.ndarray, com_velocity: np.ndarray, segment_coms: Dict[str, np.ndarray]) -> np.ndarray:
        """
        Calculate total kinetic energy using segment contributions.

        Args:
            keypoints_3d: 3D keypoints array
            com_velocity: Center of mass velocity
            segment_coms: Dictionary of segment centers of mass

        Returns:
            Kinetic energy array of shape (N,) in Joules
        """
        # Translational kinetic energy of whole body
        ke_translational = 0.5 * self.body_mass * np.sum(com_velocity ** 2, axis=1)

        # Add segment contributions (simplified - using point masses)
        ke_segmental = np.zeros(len(keypoints_3d))
        segment_masses = self.segment_model.get_segment_masses()

        for segment_name, segment_mass in segment_masses.items():
            if segment_name in segment_coms:
                seg_com = segment_coms[segment_name]
                seg_velocity = self.calculate_linear_velocity(seg_com)
                ke_segmental += 0.5 * segment_mass * np.sum(seg_velocity ** 2, axis=1)

        # Return average of both methods (simplified approach)
        total_ke = (ke_translational + ke_segmental) / 2.0

        return total_ke

    def _calculate_momentum(self, velocity: np.ndarray) -> np.ndarray:
        """
        Calculate linear momentum.

        Args:
            velocity: Velocity array of shape (N, 3)

        Returns:
            Momentum array of shape (N, 3) in kg·m/s
        """
        return self.body_mass * velocity

    def _smooth_signal(self, signal: np.ndarray, window_length: int = 5) -> np.ndarray:
        """
        Apply smoothing filter to reduce noise.

        Args:
            signal: Input signal array
            window_length: Length of smoothing window

        Returns:
            Smoothed signal array
        """
        if len(signal) < window_length:
            return signal

        # Use Savitzky-Golay filter for smoothing
        try:
            smoothed = signal.savgol_filter(signal, window_length, polyorder=2)
            return smoothed
        except:
            # Fallback to simple moving average
            kernel = np.ones(window_length) / window_length
            smoothed = np.convolve(signal, kernel, mode='same')
            return smoothed

    def calculate_balance_metrics(self, keypoints_3d: np.ndarray) -> Dict[str, np.ndarray]:
        """
        Calculate balance and stability metrics.

        Args:
            keypoints_3d: 3D keypoints array of shape (N, 133, 3)

        Returns:
            Dictionary containing balance metrics
        """
        self.logger.debug("Calculating balance metrics")

        com = self.calculate_center_of_mass(keypoints_3d)

        # Identify contact points (feet)
        left_foot_heel = keypoints_3d[:, 73, :]
        left_foot_ball = keypoints_3d[:, 79, :]
        right_foot_heel = keypoints_3d[:, 99, :]
        right_foot_ball = keypoints_3d[:, 105, :]

        # Calculate base of support (convex hull of contact points)
        contact_points = np.stack([
            left_foot_heel, left_foot_ball, right_foot_heel, right_foot_ball
        ], axis=1)  # Shape: (N, 4, 3)

        # Project onto horizontal plane (x-z)
        contact_points_2d = contact_points[:, :, [0, 2]]  # Shape: (N, 4, 2)
        com_2d = com[:, [0, 2]]  # Shape: (N, 2)

        # Calculate distance from COM to support polygon
        stability_margin = self._calculate_stability_margin(com_2d, contact_points_2d)

        # Calculate velocity of COM
        com_velocity = self.calculate_linear_velocity(com)
        com_speed = np.linalg.norm(com_velocity, axis=1)

        return {
            'stability_margin': stability_margin,
            'com_speed': com_speed,
            'contact_points': contact_points,
            'com_horizontal': com_2d
        }

    def _calculate_stability_margin(self, com_2d: np.ndarray, contact_points_2d: np.ndarray) -> np.ndarray:
        """
        Calculate stability margin (distance from COM to support polygon).

        Args:
            com_2d: Center of mass projected onto horizontal plane, shape (N, 2)
            contact_points_2d: Contact points projected onto horizontal plane, shape (N, 4, 2)

        Returns:
            Stability margin array, positive values indicate stable
        """
        n_frames = len(com_2d)
        stability_margin = np.zeros(n_frames)

        for i in range(n_frames):
            try:
                # Simple approach: distance to nearest contact point
                distances = np.linalg.norm(contact_points_2d[i] - com_2d[i], axis=1)
                stability_margin[i] = -np.min(distances)  # Negative distance
            except:
                stability_margin[i] = 0.0

        return stability_margin

    def analyze_movement_summary(self, keypoints_3d: np.ndarray) -> Dict[str, float]:
        """
        Generate summary statistics for movement analysis.

        Args:
            keypoints_3d: 3D keypoints array of shape (N, 133, 3)

        Returns:
            Dictionary containing summary statistics
        """
        self.logger.info("Generating movement summary")

        metrics = self.calculate_kinetic_metrics(keypoints_3d)
        balance_metrics = self.calculate_balance_metrics(keypoints_3d)

        summary = {
            'duration': len(keypoints_3d) / self.sample_rate,
            'max_com_speed': np.nanmax(balance_metrics['com_speed']),
            'avg_com_speed': np.nanmean(balance_metrics['com_speed']),
            'max_angular_velocity': np.nanmax(metrics['angular_velocity_rpm']),
            'avg_angular_velocity': np.nanmean(metrics['angular_velocity_rpm']),
            'max_kinetic_energy': np.nanmax(metrics['kinetic_energy']),
            'avg_kinetic_energy': np.nanmean(metrics['kinetic_energy']),
            'max_momentum': np.nanmax(np.linalg.norm(metrics['momentum'], axis=1)),
            'avg_momentum': np.nanmean(np.linalg.norm(metrics['momentum'], axis=1)),
            'total_displacement': np.sum(np.linalg.norm(
                np.diff(metrics['center_of_mass'], axis=0), axis=1)),
            'max_stability_margin': np.nanmax(balance_metrics['stability_margin']),
            'min_stability_margin': np.nanmin(balance_metrics['stability_margin']),
        }

        return summary

    def export_metrics(self, keypoints_3d: np.ndarray, output_file: Path):
        """
        Export calculated metrics to file.

        Args:
            keypoints_3d: 3D keypoints array
            output_file: Output file path
        """
        self.logger.info(f"Exporting metrics to {output_file}")

        # Calculate all metrics
        kinetic_metrics = self.calculate_kinetic_metrics(keypoints_3d)
        balance_metrics = self.calculate_balance_metrics(keypoints_3d)
        summary = self.analyze_movement_summary(keypoints_3d)

        # Prepare export data
        export_data = {
            'metadata': {
                'body_mass': self.body_mass,
                'sample_rate': self.sample_rate,
                'duration': len(keypoints_3d) / self.sample_rate,
                'frame_count': len(keypoints_3d)
            },
            'summary': summary,
            'time_series': {
                'center_of_mass': kinetic_metrics['center_of_mass'].tolist(),
                'com_velocity': kinetic_metrics['com_velocity'].tolist(),
                'kinetic_energy': kinetic_metrics['kinetic_energy'].tolist(),
                'momentum': kinetic_metrics['momentum'].tolist(),
                'angular_velocity_rpm': kinetic_metrics['angular_velocity_rpm'].tolist(),
                'potential_energy': kinetic_metrics['potential_energy'].tolist(),
                'total_energy': kinetic_metrics['total_energy'].tolist(),
                'stability_margin': balance_metrics['stability_margin'].tolist(),
                'com_speed': balance_metrics['com_speed'].tolist()
            }
        }

        import json
        with open(output_file, 'w') as f:
            json.dump(export_data, f, indent=2)

        self.logger.info(f"Metrics exported successfully to {output_file}")


def create_physics_engine(body_mass: float = 70.0, sample_rate: float = 30.0) -> PhysicsEngine:
    """
    Factory function to create a physics engine.

    Args:
        body_mass: Total body mass in kilograms
        sample_rate: Video frame rate in Hz

    Returns:
        Configured PhysicsEngine instance
    """
    return PhysicsEngine(body_mass=body_mass, sample_rate=sample_rate)


if __name__ == "__main__":
    # Test the physics engine
    import argparse

    parser = argparse.ArgumentParser(description="Test biomechanics engine")
    parser.add_argument("--mass", type=float, default=70.0, help="Body mass in kg")
    parser.add_argument("--fps", type=float, default=30.0, help="Sample rate in Hz")
    parser.add_argument("--test-data", type=Path, help="Test pose data file")
    parser.add_argument("--export", type=Path, help="Export metrics to file")
    parser.add_argument("--verbose", action="store_true", help="Verbose output")

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Create physics engine
    engine = create_physics_engine(body_mass=args.mass, sample_rate=args.fps)

    # Generate test data if no file provided
    if args.test_data and args.test_data.exists():
        keypoints_3d = np.load(args.test_data)
        print(f"Loaded test data: {keypoints_3d.shape}")
    else:
        # Generate synthetic test data
        n_frames = 180  # 6 seconds at 30 fps
        keypoints_3d = np.random.randn(n_frames, 133, 3) * 0.1
        keypoints_3d[:, 18, 0] = 0.5 * np.sin(2 * np.pi * 0.5 * t)  # Head oscillation
        keypoints_3d[:, 18, 1] = 1.5 + 0.1 * np.cos(2 * np.pi * 1.0 * t)  # Height variation

        print(f"Generated synthetic test data: {keypoints_3d.shape}")

    # Calculate metrics
    print("Calculating biomechanical metrics...")
    summary = engine.analyze_movement_summary(keypoints_3d)

    print("\nMovement Summary:")
    for key, value in summary.items():
        if isinstance(value, float):
            print(f"  {key:20s}: {value:8.3f}")
        else:
            print(f"  {key:20s}: {value}")

    # Export if requested
    if args.export:
        engine.export_metrics(keypoints_3d, args.export)
        print(f"\nMetrics exported to: {args.export}")