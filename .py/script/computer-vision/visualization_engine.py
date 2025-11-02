#!/usr/bin/env python3
"""
Comprehensive Visualization Engine for Biomechanical Analysis.

This module implements high-performance visualization techniques for projecting
3D biomechanical data onto 2D video frames with various annotation types.

The engine provides balance visualization, rotation dashboards, kinetic chain
displays, and comprehensive physics overlays for dance analysis.
"""

import numpy as np
import cv2
import logging
from typing import Dict, List, Tuple, Optional, Union, Any
from pathlib import Path
import colorsys

from CameraProjection import CameraProjection
from PhysicsEngine import PhysicsEngine
from BodySegmentModel import BodySegmentModel


class VisualizationEngine:
    """
    High-performance visualization engine for biomechanical data.

    This class handles the projection and rendering of 3D biomechanical
    metrics onto 2D video frames for comprehensive dance analysis.
    """

    def __init__(self, camera_projection: CameraProjection,
                 physics_engine: PhysicsEngine,
                 image_width: int, image_height: int):
        """
        Initialize visualization engine.

        Args:
            camera_projection: Camera projection system
            physics_engine: Physics engine for calculations
            image_width: Image width in pixels
            image_height: Image height in pixels
        """
        self.camera_projection = camera_projection
        self.physics_engine = physics_engine
        self.image_width = image_width
        self.image_height = image_height
        self.logger = logging.getLogger(__name__)

        # Visualization settings
        self.colors = self._create_color_palette()
        self.fonts = self._initialize_fonts()
        self.skeleton_connections = self._create_skeleton_connections()

        self.logger.info(f"VisualizationEngine initialized for {image_width}x{image_height}")

    def _create_color_palette(self) -> Dict[str, Tuple[int, int, int]]:
        """
        Create color palette for visualizations.

        Returns:
            Dictionary mapping color names to BGR tuples
        """
        return {
            'red': (0, 0, 255),
            'green': (0, 255, 0),
            'blue': (255, 0, 0),
            'yellow': (0, 255, 255),
            'cyan': (255, 255, 0),
            'magenta': (255, 0, 255),
            'white': (255, 255, 255),
            'black': (0, 0, 0),
            'orange': (0, 165, 255),
            'purple': (128, 0, 128),
            'pink': (203, 192, 255)
        }

    def _initialize_fonts(self) -> Dict[str, Any]:
        """
        Initialize font configurations.

        Returns:
            Dictionary of font configurations
        """
        return {
            'small': cv2.FONT_HERSHEY_SIMPLEX,
            'medium': cv2.FONT_HERSHEY_DUPLEX,
            'large': cv2.FONT_HERSHEY_TRIPLEX,
            'scale_small': 0.5,
            'scale_medium': 0.7,
            'scale_large': 1.0,
            'thickness_small': 1,
            'thickness_medium': 2,
            'thickness_large': 3
        }

    def _create_skeleton_connections(self) -> List[Tuple[int, int]]:
        """
        Create skeleton keypoint connections for drawing.

        Returns:
            List of keypoint index pairs defining connections
        """
        # Simplified skeleton connections (COCO format adapted for 133 keypoints)
        return [
            # Head and neck
            (0, 17),   # nose to neck
            (17, 18),  # neck to head_center

            # Torso
            (17, 28),  # neck to left_shoulder
            (17, 49),  # neck to right_shoulder
            (28, 70),  # left_shoulder to left_hip
            (49, 96),  # right_shoulder to right_hip
            (70, 96),  # left_hip to right_hip
            (122, 70), # pelvis_center to left_hip
            (122, 96), # pelvis_center to right_hip

            # Left arm
            (28, 29),  # left_shoulder to left_elbow
            (29, 30),  # left_elbow to left_wrist

            # Right arm
            (49, 50),  # right_shoulder to right_elbow
            (50, 51),  # right_elbow to right_wrist

            # Left leg
            (70, 71),  # left_hip to left_knee
            (71, 72),  # left_knee to left_ankle
            (72, 73),  # left_ankle to left_foot_heel

            # Right leg
            (96, 97),  # right_hip to right_knee
            (97, 98),  # right_knee to right_ankle
            (98, 99),  # right_ankle to right_foot_heel
        ]

    def draw_balance_visualization(self, frame: np.ndarray, frame_idx: int,
                                 keypoints_3d: np.ndarray,
                                 physics_metrics: Dict[str, np.ndarray]) -> np.ndarray:
        """
        Draw balance and stability visualization.

        Args:
            frame: Input video frame
            frame_idx: Current frame index
            keypoints_3d: 3D keypoints array
            physics_metrics: Physics metrics dictionary

        Returns:
            Frame with balance visualization overlay
        """
        # Get balance metrics
        balance_metrics = self.physics_engine.calculate_balance_metrics(
            keypoints_3d[frame_idx:frame_idx+1]
        )

        com_horizontal = balance_metrics['com_horizontal'][0]
        contact_points = balance_metrics['contact_points'][0]
        stability_margin = balance_metrics['stability_margin'][0]

        # Project to 2D
        com_2d = self.camera_projection.project_points(com_horizontal.reshape(1, 2))[0]
        contact_points_2d = self.camera_projection.project_points(contact_points)

        # Draw base of support polygon
        if len(contact_points_2d) >= 3:
            # Create convex hull of contact points
            hull_points = cv2.convexHull(contact_points_2d.astype(np.int32))

            # Fill with semi-transparent color
            overlay = frame.copy()
            cv2.fillPoly(overlay, [hull_points], self.colors['cyan'])
            alpha = 0.3
            frame = cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0)

            # Draw polygon outline
            cv2.polylines(frame, [hull_points], True, self.colors['blue'], 2)

        # Draw center of mass projection
        if self.camera_projection.is_point_in_image(com_2d):
            cv2.circle(frame, tuple(com_2d.astype(int)), 8, self.colors['red'], -1)
            cv2.circle(frame, tuple(com_2d.astype(int)), 10, self.colors['white'], 2)

            # Draw stability indicator
            stability_text = f"Stability: {stability_margin:.3f}m"
            if stability_margin > -0.05:  # Stable
                color = self.colors['green']
                status = "STABLE"
            else:  # Unstable
                color = self.colors['red']
                status = "UNSTABLE"

            # Draw status text
            text_pos = (int(com_2d[0]) - 50, int(com_2d[1]) - 20)
            cv2.putText(frame, status, text_pos, self.fonts['medium'],
                       self.fonts['scale_medium'], color, self.fonts['thickness_medium'])

        return frame

    def draw_rotation_dashboard(self, frame: np.ndarray, frame_idx: int,
                              angular_velocity: float) -> np.ndarray:
        """
        Draw rotation speed dashboard.

        Args:
            frame: Input video frame
            frame_idx: Current frame index
            angular_velocity: Angular velocity in RPM

        Returns:
            Frame with rotation dashboard overlay
        """
        # Dashboard position (top-left corner)
        dashboard_x, dashboard_y = 50, 50
        dashboard_width, dashboard_height = 300, 120

        # Draw dashboard background
        overlay = frame.copy()
        cv2.rectangle(overlay, (dashboard_x, dashboard_y),
                     (dashboard_x + dashboard_width, dashboard_y + dashboard_height),
                     self.colors['black'], -1)
        alpha = 0.7
        frame = cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0)

        # Draw border
        cv2.rectangle(frame, (dashboard_x, dashboard_y),
                     (dashboard_x + dashboard_width, dashboard_y + dashboard_height),
                     self.colors['white'], 2)

        # Draw RPM gauge
        gauge_center = (dashboard_x + 60, dashboard_y + 60)
        gauge_radius = 40

        # Background circle
        cv2.circle(frame, gauge_center, gauge_radius, self.colors['gray'], 2)

        # Draw gauge markings
        for angle in range(0, 270, 30):
            start_angle = 135 + angle
            end_angle = 135 + angle + 20

            start_rad = np.deg2rad(start_angle)
            end_rad = np.deg2rad(end_angle)

            start_point = (int(gauge_center[0] + gauge_radius * np.cos(start_rad)),
                          int(gauge_center[1] - gauge_radius * np.sin(start_rad)))
            end_point = (int(gauge_center[0] + (gauge_radius - 5) * np.cos(start_rad)),
                        int(gauge_center[1] - (gauge_radius - 5) * np.sin(start_rad)))

            cv2.line(frame, start_point, end_point, self.colors['white'], 2)

        # Draw RPM needle
        max_rpm = 200  # Maximum expected RPM
        rpm_ratio = min(abs(angular_velocity) / max_rpm, 1.0)
        needle_angle = 135 + rpm_ratio * 270  # 135 to 405 degrees

        needle_rad = np.deg2rad(needle_angle)
        needle_end = (int(gauge_center[0] + gauge_radius * np.cos(needle_rad)),
                     int(gauge_center[1] - gauge_radius * np.sin(needle_rad)))

        cv2.line(frame, gauge_center, needle_end, self.colors['red'], 3)
        cv2.circle(frame, gauge_center, 5, self.colors['red'], -1)

        # Draw RPM text
        rpm_text = f"RPM: {angular_velocity:.1f}"
        text_x = dashboard_x + 120
        text_y = dashboard_y + 40

        cv2.putText(frame, "ROTATION SPEED", (text_x, text_y - 20),
                   self.fonts['medium'], self.fonts['scale_medium'],
                   self.colors['white'], self.fonts['thickness_medium'])

        cv2.putText(frame, rpm_text, (text_x, text_y),
                   self.fonts['large'], self.fonts['scale_large'],
                   self.colors['yellow'], self.fonts['thickness_large'])

        # Draw rotation direction indicator
        if abs(angular_velocity) > 1.0:
            direction = "CW" if angular_velocity > 0 else "CCW"
            direction_color = self.colors['green'] if angular_velocity > 0 else self.colors['orange']
            cv2.putText(frame, direction, (text_x, text_y + 30),
                       self.fonts['medium'], self.fonts['scale_medium'],
                       direction_color, self.fonts['thickness_medium'])

        return frame

    def draw_kinetic_chain_visualization(self, frame: np.ndarray, frame_idx: int,
                                       keypoints_3d: np.ndarray,
                                       physics_metrics: Dict[str, np.ndarray]) -> np.ndarray:
        """
        Draw kinetic chain visualization with energy-based coloring.

        Args:
            frame: Input video frame
            frame_idx: Current frame index
            keypoints_3d: 3D keypoints array
            physics_metrics: Physics metrics dictionary

        Returns:
            Frame with kinetic chain visualization overlay
        """
        # Project keypoints to 2D
        keypoints_2d = self.camera_projection.project_keypoints(
            keypoints_3d[frame_idx:frame_idx+1]
        )[0]

        # Get energy levels for coloring
        kinetic_energy = physics_metrics['kinetic_energy'][frame_idx]
        momentum = physics_metrics['momentum'][frame_idx]
        momentum_magnitude = np.linalg.norm(momentum)

        # Normalize energy for color mapping (0 to 1)
        max_expected_energy = 500.0  # Joules, adjust based on expected range
        energy_ratio = min(kinetic_energy / max_expected_energy, 1.0)

        # Get segment-wise energy if available
        segment_centers = physics_metrics.get('segment_centers', {})

        # Draw skeleton with energy-based coloring
        for connection in self.skeleton_connections:
            kp1_idx, kp2_idx = connection

            if kp1_idx < len(keypoints_2d) and kp2_idx < len(keypoints_2d):
                point1 = keypoints_2d[kp1_idx]
                point2 = keypoints_2d[kp2_idx]

                # Check if points are valid and visible
                if (not np.any(np.isnan(point1)) and not np.any(np.isnan(point2)) and
                    self.camera_projection.is_point_in_image(point1) and
                    self.camera_projection.is_point_in_image(point2)):

                    # Color based on energy level
                    color = self._energy_to_color(energy_ratio)
                    thickness = self._energy_to_thickness(energy_ratio)

                    cv2.line(frame, tuple(point1.astype(int)), tuple(point2.astype(int)),
                           color, thickness)

        # Draw momentum vector
        com_2d = self.camera_projection.project_points(
            physics_metrics['center_of_mass'][frame_idx:frame_idx+1]
        )[0]

        if self.camera_projection.is_point_in_image(com_2d) and momentum_magnitude > 0.1:
            # Scale momentum for visualization
            momentum_scale = 20.0  # Adjust scale factor as needed
            momentum_2d = momentum[:2] * momentum_scale  # Use only x,z components

            momentum_end = com_2d + momentum_2d

            # Draw momentum arrow
            self._draw_arrow(frame, com_2d, momentum_end, self.colors['orange'], 3)

            # Draw momentum magnitude text
            momentum_text = f"p: {momentum_magnitude:.1f} kg⋅m/s"
            text_pos = (int(com_2d[0]) + 10, int(com_2d[1]) - 10)
            cv2.putText(frame, momentum_text, text_pos, self.fonts['small'],
                       self.fonts['scale_small'], self.colors['orange'],
                       self.fonts['thickness_small'])

        return frame

    def draw_body_axis_visualization(self, frame: np.ndarray, frame_idx: int,
                                   keypoints_3d: np.ndarray) -> np.ndarray:
        """
        Draw body axis visualization for posture analysis.

        Args:
            frame: Input video frame
            frame_idx: Current frame index
            keypoints_3d: 3D keypoints array

        Returns:
            Frame with body axis visualization overlay
        """
        # Define body axis points
        head_center = keypoints_3d[frame_idx, 18]  # head_center
        pelvis_center = keypoints_3d[frame_idx, 122]  # pelvis_center

        # Project to 2D
        head_2d = self.camera_projection.project_points(head_center.reshape(1, 3))[0]
        pelvis_2d = self.camera_projection.project_points(pelvis_center.reshape(1, 3))[0]

        # Check visibility
        if (self.camera_projection.is_point_in_image(head_2d) and
            self.camera_projection.is_point_in_image(pelvis_2d)):

            # Draw actual body axis
            cv2.line(frame, tuple(pelvis_2d.astype(int)), tuple(head_2d.astype(int)),
                   self.colors['green'], 3)

            # Draw ideal vertical axis (for reference)
            ideal_top = pelvis_2d.copy()
            ideal_top[1] -= 200  # Extend upward
            cv2.line(frame, tuple(pelvis_2d.astype(int)), tuple(ideal_top.astype(int)),
                   self.colors['red'], 2)

            # Calculate and display lean angle
            actual_vector = head_center - pelvis_center
            vertical_vector = np.array([0, 1, 0])
            lean_angle = np.degrees(np.arccos(
                np.dot(actual_vector, vertical_vector) / np.linalg.norm(actual_vector)
            ))

            # Display lean angle
            mid_point = (pelvis_2d + head_2d) / 2
            angle_text = f"{lean_angle:.1f}°"
            cv2.putText(frame, angle_text, tuple(mid_point.astype(int) + np.array([10, 0])),
                       self.fonts['medium'], self.fonts['scale_medium'],
                       self.colors['yellow'], self.fonts['thickness_medium'])

        return frame

    def draw_comprehensive_overlay(self, frame: np.ndarray, frame_idx: int,
                                 keypoints_3d: np.ndarray,
                                 physics_metrics: Dict[str, np.ndarray]) -> np.ndarray:
        """
        Draw comprehensive physics overlay with all visualizations.

        Args:
            frame: Input video frame
            frame_idx: Current frame index
            keypoints_3d: 3D keypoints array
            physics_metrics: Physics metrics dictionary

        Returns:
            Frame with comprehensive visualization overlay
        """
        # Draw all visualization components
        frame = self.draw_balance_visualization(frame, frame_idx, keypoints_3d, physics_metrics)
        frame = self.draw_rotation_dashboard(frame, frame_idx,
                                            physics_metrics['angular_velocity_rpm'][frame_idx])
        frame = self.draw_kinetic_chain_visualization(frame, frame_idx, keypoints_3d, physics_metrics)
        frame = self.draw_body_axis_visualization(frame, frame_idx, keypoints_3d)

        # Draw summary statistics
        frame = self._draw_summary_panel(frame, frame_idx, physics_metrics)

        return frame

    def _draw_summary_panel(self, frame: np.ndarray, frame_idx: int,
                          physics_metrics: Dict[str, np.ndarray]) -> np.ndarray:
        """
        Draw summary statistics panel.

        Args:
            frame: Input video frame
            frame_idx: Current frame index
            physics_metrics: Physics metrics dictionary

        Returns:
            Frame with summary panel overlay
        """
        # Panel position (bottom-right corner)
        panel_x = self.image_width - 350
        panel_y = self.image_height - 150
        panel_width = 320
        panel_height = 120

        # Draw panel background
        overlay = frame.copy()
        cv2.rectangle(overlay, (panel_x, panel_y),
                     (panel_x + panel_width, panel_y + panel_height),
                     self.colors['black'], -1)
        alpha = 0.7
        frame = cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0)

        # Draw border
        cv2.rectangle(frame, (panel_x, panel_y),
                     (panel_x + panel_width, panel_y + panel_height),
                     self.colors['white'], 2)

        # Draw statistics
        stats = [
            f"Frame: {frame_idx}",
            f"KE: {physics_metrics['kinetic_energy'][frame_idx]:.1f} J",
            f"PE: {physics_metrics['potential_energy'][frame_idx]:.1f} J",
            f"Total E: {physics_metrics['total_energy'][frame_idx]:.1f} J"
        ]

        for i, stat_text in enumerate(stats):
            text_y = panel_y + 25 + i * 25
            cv2.putText(frame, stat_text, (panel_x + 10, text_y),
                       self.fonts['small'], self.fonts['scale_small'],
                       self.colors['white'], self.fonts['thickness_small'])

        return frame

    def _energy_to_color(self, energy_ratio: float) -> Tuple[int, int, int]:
        """
        Convert energy ratio to color (blue=low, red=high).

        Args:
            energy_ratio: Energy ratio from 0 to 1

        Returns:
            BGR color tuple
        """
        # Use HSV color space for smooth gradient
        # Blue (240°) to Red (0°)
        hue = 240 * (1 - energy_ratio) / 360  # Convert to 0-1 range
        saturation = 1.0
        value = 1.0

        # Convert HSV to RGB
        r, g, b = colorsys.hsv_to_rgb(hue, saturation, value)

        # Convert to BGR (OpenCV format)
        return (int(b * 255), int(g * 255), int(r * 255))

    def _energy_to_thickness(self, energy_ratio: float) -> int:
        """
        Convert energy ratio to line thickness.

        Args:
            energy_ratio: Energy ratio from 0 to 1

        Returns:
            Line thickness in pixels
        """
        # Map energy ratio to thickness (1-5 pixels)
        return int(1 + energy_ratio * 4)

    def _draw_arrow(self, frame: np.ndarray, start: np.ndarray, end: np.ndarray,
                   color: Tuple[int, int, int], thickness: int):
        """
        Draw arrow on frame.

        Args:
            frame: Input frame
            start: Start point (x, y)
            end: End point (x, y)
            color: Arrow color (BGR)
            thickness: Line thickness
        """
        start_int = tuple(start.astype(int))
        end_int = tuple(end.astype(int))

        # Draw main line
        cv2.line(frame, start_int, end_int, color, thickness)

        # Draw arrowhead
        if np.linalg.norm(end - start) > 10:  # Only draw if arrow is long enough
            angle = np.arctan2(end[1] - start[1], end[0] - start[0])
            arrow_length = 10
            arrow_angle = np.pi / 6

            # Calculate arrowhead points
            arrow_point1 = end - arrow_length * np.array([
                np.cos(angle - arrow_angle), np.sin(angle - arrow_angle)
            ])
            arrow_point2 = end - arrow_length * np.array([
                np.cos(angle + arrow_angle), np.sin(angle + arrow_angle)
            ])

            # Draw arrowhead
            cv2.line(frame, end_int, tuple(arrow_point1.astype(int)), color, thickness)
            cv2.line(frame, end_int, tuple(arrow_point2.astype(int)), color, thickness)


def create_visualization_engine(camera_projection: CameraProjection,
                              physics_engine: PhysicsEngine,
                              image_width: int, image_height: int) -> VisualizationEngine:
    """
    Factory function to create visualization engine.

    Args:
        camera_projection: Camera projection system
        physics_engine: Physics engine
        image_width: Image width in pixels
        image_height: Image height in pixels

    Returns:
        Configured VisualizationEngine instance
    """
    return VisualizationEngine(
        camera_projection=camera_projection,
        physics_engine=physics_engine,
        image_width=image_width,
        image_height=image_height
    )


if __name__ == "__main__":
    # Test the visualization engine
    import argparse

    parser = argparse.ArgumentParser(description="Test visualization engine")
    parser.add_argument("--width", type=int, default=1920, help="Image width")
    parser.add_argument("--height", type=int, default=1080, help="Image height")
    parser.add_argument("--test-data", type=Path, help="Test 3D keypoints file")
    parser.add_argument("--output", type=Path, help="Output image file")
    parser.add_argument("--verbose", action="store_true", help="Verbose output")

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Create components
    from CameraProjection import create_camera_projection
    from PhysicsEngine import create_physics_engine

    camera_projection = create_camera_projection(args.width, args.height)
    physics_engine = create_physics_engine()

    viz_engine = create_visualization_engine(
        camera_projection, physics_engine, args.width, args.height
    )

    # Create test frame
    test_frame = np.zeros((args.height, args.width, 3), dtype=np.uint8)
    test_frame[:] = (50, 50, 50)  # Gray background

    if args.test_data and args.test_data.exists():
        # Load real test data
        keypoints_3d = np.load(args.test_data)
        print(f"Loaded test data: {keypoints_3d.shape}")

        # Calculate physics metrics
        physics_metrics = physics_engine.calculate_kinetic_metrics(keypoints_3d)

        # Visualize first frame
        frame_idx = 0
        annotated_frame = viz_engine.draw_comprehensive_overlay(
            test_frame, frame_idx, keypoints_3d, physics_metrics
        )

    else:
        # Create synthetic test data
        n_frames = 60
        keypoints_3d = np.random.randn(n_frames, 133, 3) * 0.1
        keypoints_3d[:, 18, 1] = 1.5  # Set head height

        physics_metrics = physics_engine.calculate_kinetic_metrics(keypoints_3d)

        # Visualize middle frame
        frame_idx = n_frames // 2
        annotated_frame = viz_engine.draw_comprehensive_overlay(
            test_frame, frame_idx, keypoints_3d, physics_metrics
        )

    print(f"Created visualization for frame {frame_idx}")

    # Save or display result
    if args.output:
        cv2.imwrite(str(args.output), annotated_frame)
        print(f"Saved visualization to: {args.output}")
    else:
        cv2.imshow('Biomechanical Visualization', annotated_frame)
        print("Press any key to exit...")
        cv2.waitKey(0)
        cv2.destroyAllWindows()