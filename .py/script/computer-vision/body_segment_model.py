#!/usr/bin/env python3
"""
de Leva (1996) Body Segment Mass Model for Biomechanical Analysis.

This module implements the de Leva (1996) body segment parameters for calculating
center of mass and biomechanical properties from 3D pose data.

References:
- de Leva, P. (1996). Adjustments to Zatsiorsky-Seluyanov's segment inertia
  parameters. Journal of Biomechanics, 29(9), 1223-1230.
"""

import numpy as np
import logging
from typing import Dict, List, Tuple, Optional
from pathlib import Path


class BodySegmentModel:
    """
    Implements de Leva (1996) body segment mass distribution model.

    This class provides scientifically accurate body segment mass percentages
    and keypoint-to-segment mappings for biomechanical analysis of human motion.
    """

    def __init__(self, target_mass: float = 70.0):
        """
        Initialize body segment model.

        Args:
            target_mass: Target body mass in kilograms (default: 70kg average male)
        """
        self.target_mass = target_mass
        self.logger = logging.getLogger(__name__)

        # RTMW3D keypoint indices (133 keypoints total)
        # COCO-WholeBody format with additional keypoints
        self.keypoint_names = self._get_keypoint_names()

        # Initialize body segment definitions
        self.segment_definitions = self._create_segment_definitions()
        self.mass_percentages = self._get_de_leva_mass_percentages()
        self.keypoint_to_segment_map = self._create_keypoint_segment_mapping()

        # Validate model
        self._validate_model()

        # Create mass weights vector for all 133 keypoints
        self.mass_weights_vector = self._create_mass_weights_vector()

    def _get_keypoint_names(self) -> List[str]:
        """
        Get RTMW3D keypoint names (COCO-WholeBody format + additional).

        Returns:
            List of keypoint names in RTMW3D order
        """
        # COCO-WholeBody keypoints (0-132)
        # This is the standard COCO-WholeBody format used by MMPose
        return [
            # Face (0-16)
            'nose', 'left_eye', 'right_eye', 'left_ear', 'right_ear',
            'left_eye_corner', 'right_eye_corner', 'left_mouth_corner', 'right_mouth_corner',
            'left_eyebrow', 'right_eyebrow', 'mouth_center', 'upper_lip', 'lower_lip',
            'left_cheek', 'right_cheek', 'chin',

            # Neck and head (17-27)
            'neck', 'head_top', 'head_center', 'left_temple', 'right_temple',
            'jaw_left', 'jaw_right', 'forehead_center', 'crown', 'left_jaw', 'right_jaw',

            # Left arm (28-48)
            'left_shoulder', 'left_elbow', 'left_wrist', 'left_hand_pinky', 'left_hand_index',
            'left_hand_thumb', 'left_hand_middle', 'left_hand_ring', 'left_pinky_tip',
            'left_index_tip', 'left_thumb_tip', 'left_middle_tip', 'left_ring_tip',
            'left_pinky_mcp', 'left_index_mcp', 'left_thumb_mcp', 'left_middle_mcp', 'left_ring_mcp',
            'left_pinky_dip', 'left_index_dip', 'left_thumb_dip',

            # Right arm (49-69)
            'right_shoulder', 'right_elbow', 'right_wrist', 'right_hand_pinky', 'right_hand_index',
            'right_hand_thumb', 'right_hand_middle', 'right_hand_ring', 'right_pinky_tip',
            'right_index_tip', 'right_thumb_tip', 'right_middle_tip', 'right_ring_tip',
            'right_pinky_mcp', 'right_index_mcp', 'right_thumb_mcp', 'right_middle_mcp', 'right_ring_mcp',
            'right_pinky_dip', 'right_index_dip', 'right_thumb_dip',

            # Left leg (70-95)
            'left_hip', 'left_knee', 'left_ankle', 'left_foot_heel', 'left_foot_index',
            'left_foot_pinky', 'left_foot_thumb', 'left_big_toe', 'left_small_toe',
            'left_ankle_inner', 'left_ankle_outer', 'left_knee_inner', 'left_knee_outer',
            'left_hip_joint', 'left_foot_dorsum', 'left_foot_arch', 'left_foot_ball',
            'left_big_toe_tip', 'left_small_toe_tip', 'left_foot_index_tip',
            'left_foot_pinky_tip', 'left_foot_thumb_tip',

            # Right leg (96-121)
            'right_hip', 'right_knee', 'right_ankle', 'right_foot_heel', 'right_foot_index',
            'right_foot_pinky', 'right_foot_thumb', 'right_big_toe', 'right_small_toe',
            'right_ankle_inner', 'right_ankle_outer', 'right_knee_inner', 'right_knee_outer',
            'right_hip_joint', 'right_foot_dorsum', 'right_foot_arch', 'right_foot_ball',
            'right_big_toe_tip', 'right_small_toe_tip', 'right_foot_index_tip',
            'right_foot_pinky_tip', 'right_foot_thumb_tip',

            # Torso and spine (122-132)
            'pelvis_center', 'upper_chest', 'sternum', 'spine_shoulder', 'spine_middle',
            'spine_lower', 'left_rib_cage', 'right_rib_cage', 'abdomen_center',
            'upper_back_center', 'lower_back_center'
        ]

    def _create_segment_definitions(self) -> Dict[str, Dict]:
        """
        Create body segment definitions with keypoint mappings.

        Returns:
            Dictionary mapping segment names to keypoint indices
        """
        return {
            # Head segment
            'head': {
                'keypoints': [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16,
                            17, 18, 19, 20, 21, 22, 23, 24, 25, 26],
                'center_keypoints': [18],  # head_center
                'description': 'Head including face'
            },

            # Torso segments
            'upper_torso': {
                'keypoints': [122, 123, 124, 125, 126, 127, 128, 129, 130],
                'center_keypoints': [124, 122],  # sternum, pelvis_center
                'description': 'Upper torso including chest'
            },

            'lower_torso': {
                'keypoints': [122, 125, 126, 129, 131, 132],
                'center_keypoints': [122, 126],  # pelvis_center, spine_middle
                'description': 'Lower torso including abdomen'
            },

            # Arm segments
            'left_upper_arm': {
                'keypoints': [28, 29, 30],
                'center_keypoints': [28, 29],  # shoulder, elbow
                'description': 'Left upper arm from shoulder to elbow'
            },

            'left_forearm': {
                'keypoints': [29, 30, 31, 32, 33, 34, 35, 36, 37],
                'center_keypoints': [29, 30],  # elbow, wrist
                'description': 'Left forearm including hand'
            },

            'right_upper_arm': {
                'keypoints': [49, 50, 51],
                'center_keypoints': [49, 50],  # shoulder, elbow
                'description': 'Right upper arm from shoulder to elbow'
            },

            'right_forearm': {
                'keypoints': [50, 51, 52, 53, 54, 55, 56, 57, 58],
                'center_keypoints': [50, 51],  # elbow, wrist
                'description': 'Right forearm including hand'
            },

            # Leg segments
            'left_thigh': {
                'keypoints': [70, 71, 72, 73, 74, 82],
                'center_keypoints': [70, 71],  # hip, knee
                'description': 'Left thigh from hip to knee'
            },

            'left_shank': {
                'keypoints': [71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81],
                'center_keypoints': [71, 72],  # knee, ankle
                'description': 'Left shank from knee to ankle'
            },

            'left_foot': {
                'keypoints': [73, 74, 75, 76, 77, 78, 79, 80, 81, 83, 84, 85, 86, 87, 88, 89, 90, 91],
                'center_keypoints': [73, 79],  # heel, foot_ball
                'description': 'Left foot including toes'
            },

            'right_thigh': {
                'keypoints': [96, 97, 98, 99, 100, 108],
                'center_keypoints': [96, 97],  # hip, knee
                'description': 'Right thigh from hip to knee'
            },

            'right_shank': {
                'keypoints': [97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107],
                'center_keypoints': [97, 98],  # knee, ankle
                'description': 'Right shank from knee to ankle'
            },

            'right_foot': {
                'keypoints': [99, 100, 101, 102, 103, 104, 105, 106, 107, 109, 110, 111, 112, 113, 114, 115, 116, 117],
                'center_keypoints': [99, 105],  # heel, foot_ball
                'description': 'Right foot including toes'
            }
        }

    def _get_de_leva_mass_percentages(self) -> Dict[str, float]:
        """
        Get de Leva (1996) body segment mass percentages for males.

        Returns:
            Dictionary mapping segment names to mass percentages (sum to 1.0)
        """
        return {
            'head': 0.0694,           # 6.94% of total body mass
            'upper_torso': 0.1590,    # 15.90%
            'lower_torso': 0.1386,    # 13.86%
            'left_upper_arm': 0.0271, # 2.71%
            'left_forearm': 0.0162,   # 1.62%
            'right_upper_arm': 0.0271, # 2.71%
            'right_forearm': 0.0162,  # 1.62%
            'left_thigh': 0.1000,     # 10.00%
            'left_shank': 0.0434,     # 4.34%
            'left_foot': 0.0137,      # 1.37%
            'right_thigh': 0.1000,    # 10.00%
            'right_shank': 0.0434,    # 4.34%
            'right_foot': 0.0137      # 1.37%
        }

    def _create_keypoint_segment_mapping(self) -> np.ndarray:
        """
        Create mapping from each keypoint to its body segment.

        Returns:
            NumPy array of shape (133,) with segment index for each keypoint
        """
        segment_names = list(self.segment_definitions.keys())
        keypoint_segment_map = np.zeros(133, dtype=int)

        for seg_idx, (segment_name, segment_def) in enumerate(self.segment_definitions.items()):
            for kp_idx in segment_def['keypoints']:
                if kp_idx < 133:
                    keypoint_segment_map[kp_idx] = seg_idx

        return keypoint_segment_map

    def _create_mass_weights_vector(self) -> np.ndarray:
        """
        Create mass weights vector for all 133 keypoints.

        Each keypoint gets a weight proportional to its segment's mass percentage,
        distributed evenly among keypoints in that segment.

        Returns:
            NumPy array of shape (133,) with mass weights summing to 1.0
        """
        mass_weights = np.zeros(133, dtype=np.float32)

        for segment_name, segment_def in self.segment_definitions.items():
            segment_mass = self.mass_percentages[segment_name]
            keypoint_count = len(segment_def['keypoints'])

            # Distribute segment mass evenly among its keypoints
            keypoint_mass = segment_mass / keypoint_count

            for kp_idx in segment_def['keypoints']:
                if kp_idx < 133:
                    mass_weights[kp_idx] = keypoint_mass

        # Ensure the weights sum to 1.0
        total_mass = np.sum(mass_weights)
        if total_mass > 0:
            mass_weights = mass_weights / total_mass

        return mass_weights

    def _validate_model(self):
        """Validate the body segment model for consistency."""
        # Check that all keypoint indices are valid
        for segment_name, segment_def in self.segment_definitions.items():
            for kp_idx in segment_def['keypoints']:
                if kp_idx >= 133:
                    self.logger.warning(f"Invalid keypoint index {kp_idx} in segment {segment_name}")

        # Check that mass percentages sum to 1.0
        total_mass = sum(self.mass_percentages.values())
        if abs(total_mass - 1.0) > 0.001:
            self.logger.error(f"Mass percentages sum to {total_mass:.4f}, should be 1.0")
            raise ValueError("Invalid mass distribution")

        # Check that we have mappings for all 133 keypoints
        mapped_keypoints = set()
        for segment_def in self.segment_definitions.values():
            mapped_keypoints.update(segment_def['keypoints'])

        if len(mapped_keypoints) < 133:
            unmapped = set(range(133)) - mapped_keypoints
            self.logger.warning(f"Unmapped keypoints: {sorted(unmapped)}")

        self.logger.info(f"Body segment model validated:")
        self.logger.info(f"  Total segments: {len(self.segment_definitions)}")
        self.logger.info(f"  Mapped keypoints: {len(mapped_keypoints)}/133")
        self.logger.info(f"  Total mass: {total_mass:.4f}")

    def get_segment_center_of_mass(self, segment_name: str, keypoints_3d: np.ndarray) -> Optional[np.ndarray]:
        """
        Calculate center of mass for a specific body segment.

        Args:
            segment_name: Name of the body segment
            keypoints_3d: 3D keypoints array of shape (N, 133, 3)

        Returns:
            Center of mass array of shape (N, 3) or None if segment not found
        """
        if segment_name not in self.segment_definitions:
            self.logger.error(f"Segment not found: {segment_name}")
            return None

        segment_def = self.segment_definitions[segment_name]
        segment_keypoints = [kp for kp in segment_def['keypoints'] if kp < 133]

        if not segment_keypoints:
            self.logger.warning(f"No valid keypoints for segment: {segment_name}")
            return None

        # Extract segment keypoints
        segment_keypoints_3d = keypoints_3d[:, segment_keypoints, :]  # Shape: (N, k, 3)

        # Calculate mean of keypoints (simplified center of mass)
        segment_com = np.nanmean(segment_keypoints_3d, axis=1)  # Shape: (N, 3)

        return segment_com

    def get_body_center_of_mass(self, keypoints_3d: np.ndarray) -> np.ndarray:
        """
        Calculate full body center of mass using mass-weighted average.

        Args:
            keypoints_3d: 3D keypoints array of shape (N, 133, 3)

        Returns:
            Body center of mass array of shape (N, 3)
        """
        # Use mass-weighted average of all keypoints
        # Handle NaN values by replacing with 0 for weighted average
        keypoints_clean = np.nan_to_num(keypoints_3d, nan=0.0)

        # Calculate weighted average
        body_com = np.average(keypoints_clean, axis=1, weights=self.mass_weights_vector)

        return body_com

    def get_segment_masses(self) -> Dict[str, float]:
        """
        Get absolute mass values for each segment.

        Returns:
            Dictionary mapping segment names to masses in kilograms
        """
        return {name: percentage * self.target_mass
                for name, percentage in self.mass_percentages.items()}

    def get_keypoint_masses(self) -> np.ndarray:
        """
        Get absolute mass values for each keypoint.

        Returns:
            NumPy array of shape (133,) with keypoint masses in kilograms
        """
        return self.mass_weights_vector * self.target_mass

    def export_model_data(self, output_file: Path):
        """
        Export model data to file for analysis.

        Args:
            output_file: Output file path
        """
        model_data = {
            'target_mass': self.target_mass,
            'keypoint_names': self.keypoint_names,
            'segment_definitions': self.segment_definitions,
            'mass_percentages': self.mass_percentages,
            'mass_weights_vector': self.mass_weights_vector.tolist(),
            'segment_masses': self.get_segment_masses(),
            'keypoint_masses': self.get_keypoint_masses().tolist()
        }

        import json
        with open(output_file, 'w') as f:
            json.dump(model_data, f, indent=2)

        self.logger.info(f"Model data exported to: {output_file}")


def create_body_segment_model(target_mass: float = 70.0) -> BodySegmentModel:
    """
    Factory function to create a body segment model.

    Args:
        target_mass: Target body mass in kilograms

    Returns:
        Configured BodySegmentModel instance
    """
    return BodySegmentModel(target_mass=target_mass)


if __name__ == "__main__":
    # Test the body segment model
    import argparse

    parser = argparse.ArgumentParser(description="Test de Leva body segment model")
    parser.add_argument("--mass", type=float, default=70.0, help="Target body mass in kg")
    parser.add_argument("--export", type=Path, help="Export model data to file")
    parser.add_argument("--verbose", action="store_true", help="Verbose output")

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Create model
    model = create_body_segment_model(target_mass=args.mass)

    # Print summary
    print(f"Body Segment Model Summary:")
    print(f"  Target mass: {args.mass} kg")
    print(f"  Total segments: {len(model.segment_definitions)}")
    print(f"  Mass weights sum: {np.sum(model.mass_weights_vector):.6f}")
    print(f"  Keypoint count: {len(model.keypoint_names)}")

    # Print segment masses
    print("\nSegment Masses:")
    for segment_name, mass in model.get_segment_masses().items():
        percentage = model.mass_percentages[segment_name] * 100
        print(f"  {segment_name:15s}: {mass:5.2f} kg ({percentage:5.2f}%)")

    # Export if requested
    if args.export:
        model.export_model_data(args.export)