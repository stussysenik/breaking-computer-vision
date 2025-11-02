#!/usr/bin/env python3
"""
3D-to-2D Camera Projection System for Video Annotation.

This module implements camera projection techniques to map 3D biomechanical data
onto 2D video frames for visualization purposes.

The system handles uncalibrated cameras using estimation heuristics and provides
configurable parameters for different video setups.
"""

import numpy as np
import cv2
import logging
from typing import Dict, List, Tuple, Optional, Union
from pathlib import Path


class CameraProjection:
    """
    Handles 3D-to-2D camera projection for uncalibrated videos.

    This class provides camera parameter estimation and projection functions
    to map 3D coordinates from pose estimation onto 2D video frames.
    """

    def __init__(self, image_width: int, image_height: int,
                 focal_length: Optional[float] = None,
                 principal_point: Optional[Tuple[float, float]] = None,
                 camera_position: Optional[np.ndarray] = None):
        """
        Initialize camera projection system.

        Args:
            image_width: Image width in pixels
            image_height: Image height in pixels
            focal_length: Camera focal length in pixels (auto-estimated if None)
            principal_point: Camera principal point (cx, cy) in pixels
            camera_position: 3D camera position [x, y, z] in world coordinates
        """
        self.image_width = image_width
        self.image_height = image_height
        self.logger = logging.getLogger(__name__)

        # Create camera parameters
        self.camera_matrix = self._create_camera_matrix(focal_length, principal_point)
        self.distortion_coeffs = np.zeros((4, 1))  # Assume no distortion for simplicity

        # Set camera position and orientation
        self.camera_position = camera_position if camera_position is not None else np.array([0, 1.5, 5.0])
        self.rotation_vector = self._estimate_camera_rotation()

        self.logger.info(f"CameraProjection initialized:")
        self.logger.info(f"  Image size: {image_width}x{image_height}")
        self.logger.info(f"  Camera position: {self.camera_position}")
        self.logger.info(f"  Focal length: {self.camera_matrix[0, 0]:.1f} pixels")

    def _create_camera_matrix(self, focal_length: Optional[float],
                            principal_point: Optional[Tuple[float, float]]) -> np.ndarray:
        """
        Create camera intrinsic matrix.

        Args:
            focal_length: Focal length in pixels
            principal_point: Principal point (cx, cy)

        Returns:
            3x3 camera intrinsic matrix
        """
        # Estimate focal length based on image dimensions
        if focal_length is None:
            # Use diagonal-based estimation for typical field of view
            diagonal = np.sqrt(self.image_width**2 + self.image_height**2)
            focal_length = diagonal * 0.8  # Approximate 45-60 degree FOV

        # Estimate principal point (usually image center)
        if principal_point is None:
            principal_point = (self.image_width / 2.0, self.image_height / 2.0)

        cx, cy = principal_point

        # Camera intrinsic matrix
        camera_matrix = np.array([
            [focal_length, 0, cx],
            [0, focal_length, cy],
            [0, 0, 1]
        ], dtype=np.float64)

        return camera_matrix

    def _estimate_camera_rotation(self) -> np.ndarray:
        """
        Estimate camera rotation vector.

        Returns:
            3x1 rotation vector in Rodrigues format
        """
        # Assume camera is looking down at the subject
        # Small downward pitch to capture full body
        rotation_vector = np.array([0.1, 0, 0], dtype=np.float64)  # Small pitch down
        return rotation_vector

    def project_points(self, points_3d: np.ndarray) -> np.ndarray:
        """
        Project 3D points to 2D image coordinates.

        Args:
            points_3d: 3D points array of shape (N, 3) or (3,)

        Returns:
            2D projected points array of shape (N, 2) or (2,)
        """
        # Ensure points are in correct shape
        if points_3d.ndim == 1:
            points_3d = points_3d.reshape(1, 3)

        # Convert to relative coordinates (camera as origin)
        points_relative = points_3d - self.camera_position

        # Project using OpenCV
        projected_points, jacobian = cv2.projectPoints(
            points_relative,
            self.rotation_vector,
            np.zeros(3),  # No translation since we already made coordinates relative
            self.camera_matrix,
            self.distortion_coeffs
        )

        # Extract 2D coordinates
        points_2d = projected_points.reshape(-1, 2)

        return points_2d

    def project_keypoints(self, keypoints_3d: np.ndarray) -> np.ndarray:
        """
        Project 3D keypoints to 2D image coordinates.

        Args:
            keypoints_3d: 3D keypoints array of shape (N, 133, 3)

        Returns:
            2D keypoints array of shape (N, 133, 2)
        """
        n_frames, n_keypoints, _ = keypoints_3d.shape
        keypoints_2d = np.zeros((n_frames, n_keypoints, 2))

        for frame_idx in range(n_frames):
            frame_keypoints_3d = keypoints_3d[frame_idx]
            frame_keypoints_2d = self.project_points(frame_keypoints_3d)
            keypoints_2d[frame_idx] = frame_keypoints_2d

        return keypoints_2d

    def is_point_in_image(self, point_2d: np.ndarray, margin: int = 10) -> bool:
        """
        Check if a 2D point is within image boundaries.

        Args:
            point_2d: 2D point coordinates (x, y)
            margin: Margin in pixels from edges

        Returns:
            True if point is within image bounds
        """
        x, y = point_2d
        return (margin <= x < self.image_width - margin and
                margin <= y < self.image_height - margin)

    def filter_visible_keypoints(self, keypoints_2d: np.ndarray,
                                confidences: Optional[np.ndarray] = None) -> np.ndarray:
        """
        Filter keypoints that are visible within image bounds.

        Args:
            keypoints_2d: 2D keypoints array of shape (N, 133, 2)
            confidences: Optional confidence scores array of shape (N, 133)

        Returns:
            Boolean mask of visible keypoints
        """
        n_frames, n_keypoints, _ = keypoints_2d.shape
        visible_mask = np.zeros((n_frames, n_keypoints), dtype=bool)

        for frame_idx in range(n_frames):
            for kp_idx in range(n_keypoints):
                point = keypoints_2d[frame_idx, kp_idx]

                # Check if point is valid and within bounds
                if not np.any(np.isnan(point)) and self.is_point_in_image(point):
                    visible_mask[frame_idx, kp_idx] = True

                # Also check confidence if provided
                if confidences is not None and confidences[frame_idx, kp_idx] < 0.3:
                    visible_mask[frame_idx, kp_idx] = False

        return visible_mask

    def estimate_depth_from_size(self, keypoints_2d: np.ndarray,
                               known_height: float = 1.7) -> np.ndarray:
        """
        Estimate depth of person based on apparent size in image.

        Args:
            keypoints_2d: 2D keypoints array of shape (N, 133, 2)
            known_height: Known real height of person in meters

        Returns:
            Estimated depth values array of shape (N,)
        """
        n_frames = keypoints_2d.shape[0]
        estimated_depths = np.zeros(n_frames)

        # Use head (18) and foot keypoints (rough indices) for height estimation
        head_idx = 18  # head_center
        foot_indices = [73, 79, 99, 105]  # Various foot keypoints

        for frame_idx in range(n_frames):
            head_point = keypoints_2d[frame_idx, head_idx]

            # Find lowest visible foot point
            foot_points = []
            for foot_idx in foot_indices:
                foot_point = keypoints_2d[frame_idx, foot_idx]
                if not np.any(np.isnan(foot_point)) and self.is_point_in_image(foot_point):
                    foot_points.append(foot_point)

            if foot_points:
                # Use the lowest foot point
                lowest_foot = max(foot_points, key=lambda p: p[1])  # Highest y value
                apparent_height = abs(lowest_foot[1] - head_point[1])

                if apparent_height > 0:
                    # Estimate depth using similar triangles
                    focal_length = self.camera_matrix[0, 0]
                    estimated_depth = (focal_length * known_height) / apparent_height
                    estimated_depths[frame_idx] = estimated_depth

        return estimated_depths

    def adjust_camera_for_tracking(self, keypoints_3d: np.ndarray,
                                 smoothing_window: int = 30):
        """
        Dynamically adjust camera parameters to keep subject in frame.

        Args:
            keypoints_3d: 3D keypoints array of shape (N, 133, 3)
            smoothing_window: Window size for smoothing camera adjustments
        """
        self.logger.info("Adjusting camera parameters for subject tracking")

        # Calculate subject center of mass trajectory
        from PhysicsEngine import PhysicsEngine
        engine = PhysicsEngine()
        com_trajectory = engine.calculate_center_of_mass(keypoints_3d)

        # Estimate optimal camera positions
        camera_positions = []
        camera_rotations = []

        for frame_idx, com in enumerate(com_trajectory):
            # Position camera to follow subject
            desired_distance = 4.0  # meters
            camera_height = 1.5  # meters

            # Place camera behind and above subject
            camera_pos = com.copy()
            camera_pos[2] -= desired_distance  # Move back
            camera_pos[1] = camera_height  # Set height

            # Look at subject
            look_direction = com - camera_pos
            look_direction = look_direction / np.linalg.norm(look_direction)

            # Calculate rotation to look at subject
            rotation_vector = self._calculate_look_at_rotation(look_direction)

            camera_positions.append(camera_pos)
            camera_rotations.append(rotation_vector)

        # Smooth camera movements
        camera_positions = np.array(camera_positions)
        camera_rotations = np.array(camera_rotations)

        smoothed_positions = self._smooth_camera_trajectory(camera_positions, smoothing_window)
        smoothed_rotations = self._smooth_camera_trajectory(camera_rotations, smoothing_window)

        return smoothed_positions, smoothed_rotations

    def _calculate_look_at_rotation(self, look_direction: np.ndarray) -> np.ndarray:
        """
        Calculate rotation vector to look in a specific direction.

        Args:
            look_direction: Normalized look direction vector

        Returns:
            Rotation vector in Rodrigues format
        """
        # Simplified rotation calculation
        # In practice, this would involve more complex 3D geometry
        x, y, z = look_direction

        # Calculate pitch and yaw
        pitch = np.arcsin(-y)  # Vertical angle
        yaw = np.arctan2(x, z)  # Horizontal angle

        rotation_vector = np.array([pitch, yaw, 0], dtype=np.float64)
        return rotation_vector

    def _smooth_camera_trajectory(self, trajectory: np.ndarray,
                                 window_size: int) -> np.ndarray:
        """
        Smooth camera trajectory to reduce jitter.

        Args:
            trajectory: Camera trajectory array
            window_size: Smoothing window size

        Returns:
            Smoothed trajectory
        """
        if len(trajectory) < window_size:
            return trajectory

        # Apply moving average smoothing
        smoothed = np.zeros_like(trajectory)

        for i in range(len(trajectory)):
            start_idx = max(0, i - window_size // 2)
            end_idx = min(len(trajectory), i + window_size // 2 + 1)

            smoothed[i] = np.mean(trajectory[start_idx:end_idx], axis=0)

        return smoothed

    def create_camera_parameters(self, video_path: Optional[Path] = None) -> Dict[str, any]:
        """
        Create comprehensive camera parameters dictionary.

        Args:
            video_path: Optional video file path for additional context

        Returns:
            Dictionary containing all camera parameters
        """
        params = {
            'image_size': (self.image_width, self.image_height),
            'camera_matrix': self.camera_matrix.tolist(),
            'distortion_coeffs': self.distortion_coeffs.tolist(),
            'camera_position': self.camera_position.tolist(),
            'rotation_vector': self.rotation_vector.tolist(),
            'focal_length': float(self.camera_matrix[0, 0]),
            'principal_point': (float(self.camera_matrix[0, 2]), float(self.camera_matrix[1, 2])),
            'field_of_view': self._calculate_field_of_view()
        }

        if video_path:
            params['video_path'] = str(video_path)

        return params

    def _calculate_field_of_view(self) -> Tuple[float, float]:
        """
        Calculate camera field of view in degrees.

        Returns:
            Tuple of (horizontal_fov, vertical_fov) in degrees
        """
        focal_length = self.camera_matrix[0, 0]
        width, height = self.image_width, self.image_height

        # Horizontal FOV
        h_fov_rad = 2 * np.arctan(width / (2 * focal_length))
        h_fov_deg = np.degrees(h_fov_rad)

        # Vertical FOV
        v_fov_rad = 2 * np.arctan(height / (2 * focal_length))
        v_fov_deg = np.degrees(v_fov_rad)

        return (h_fov_deg, v_fov_deg)


def create_camera_projection(image_width: int, image_height: int,
                           focal_length: Optional[float] = None,
                           **kwargs) -> CameraProjection:
    """
    Factory function to create camera projection system.

    Args:
        image_width: Image width in pixels
        image_height: Image height in pixels
        focal_length: Optional focal length in pixels
        **kwargs: Additional camera parameters

    Returns:
        Configured CameraProjection instance
    """
    return CameraProjection(
        image_width=image_width,
        image_height=image_height,
        focal_length=focal_length,
        **kwargs
    )


if __name__ == "__main__":
    # Test the camera projection system
    import argparse

    parser = argparse.ArgumentParser(description="Test camera projection system")
    parser.add_argument("--width", type=int, default=1920, help="Image width")
    parser.add_argument("--height", type=int, default=1080, help="Image height")
    parser.add_argument("--test-data", type=Path, help="Test 3D keypoints file")
    parser.add_argument("--verbose", action="store_true", help="Verbose output")

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Create camera projection system
    projection = create_camera_projection(args.width, args.height)

    # Print camera info
    print("Camera Projection System:")
    print(f"  Image size: {args.width}x{args.height}")
    print(f"  Focal length: {projection.camera_matrix[0, 0]:.1f} pixels")
    fov_h, fov_v = projection._calculate_field_of_view()
    print(f"  Field of view: {fov_h:.1f}° x {fov_v:.1f}°")
    print(f"  Camera position: {projection.camera_position}")

    # Test projection with sample data
    if args.test_data and args.test_data.exists():
        keypoints_3d = np.load(args.test_data)
        print(f"\nLoaded test data: {keypoints_3d.shape}")

        # Project to 2D
        keypoints_2d = projection.project_keypoints(keypoints_3d)
        print(f"Projected to 2D: {keypoints_2d.shape}")

        # Check visibility
        visible_mask = projection.filter_visible_keypoints(keypoints_2d)
        visibility_rate = np.mean(visible_mask) * 100
        print(f"Keypoint visibility: {visibility_rate:.1f}%")

        # Estimate depth
        depths = projection.estimate_depth_from_size(keypoints_2d)
        print(f"Estimated depth range: {np.nanmin(depths):.2f} - {np.nanmax(depths):.2f} meters")

    else:
        # Test with simple 3D points
        test_points = np.array([
            [0, 1.5, 0],   # Person height
            [0.5, 1.0, 0.5],  # Offset position
            [-0.5, 0.5, 1],   # Another position
            [0, 0, 2]     # Far position
        ])

        print(f"\nTest points:\n{test_points}")

        projected = projection.project_points(test_points)
        print(f"Projected points:\n{projected}")

        # Check visibility
        for i, point in enumerate(projected):
            visible = projection.is_point_in_image(point)
            print(f"  Point {i}: ({point[0]:.1f}, {point[1]:.1f}) - {'Visible' if visible else 'Hidden'}")