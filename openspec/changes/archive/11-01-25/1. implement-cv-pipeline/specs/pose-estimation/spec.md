## ADDED Requirements

### Requirement: 3D Pose Extraction
The system SHALL extract 3D human pose data from input video files using the MMPose RTMW3D model.

#### Scenario: Successful pose extraction
- **WHEN** a valid MP4 video file is provided as input
- **AND** the MMPose RTMW3D model is properly initialized
- **THEN** the system generates a `3d_pose_data.npy` file containing shape `(N, 133, 3)` array
- **AND** the array contains 3D coordinates for 133 whole-body keypoints across all N frames
- **AND** the data is saved in NumPy format for efficient loading by subsequent phases

#### Scenario: Model initialization
- **WHEN** the pose estimation script starts
- **THEN** it downloads and initializes the RTMW3D model from OpenMMLab
- **AND** configures the MMPoseInferencer with appropriate settings for 3D pose estimation
- **AND** validates that the model can process video input

#### Scenario: Error handling
- **WHEN** video file format is unsupported or corrupted
- **THEN** the system logs a descriptive error message
- **AND** exits gracefully without creating output files
- **AND** provides guidance on supported formats and troubleshooting

### Requirement: Model Configuration
The system SHALL use the RTMW3D model configured for 133-keypoint whole-body pose estimation.

#### Scenario: Model selection
- **WHEN** initializing the pose estimator
- **THEN** it uses the 'human3d' alias or specific RTMW3D configuration
- **AND** ensures the model supports 133 keypoints following COCO-WholeBody format
- **AND** validates model compatibility with the input video resolution

#### Scenario: Output format validation
- **WHEN** pose extraction completes
- **THEN** the output array has shape `(N, 133, 3)` where N is the number of video frames
- **AND** each keypoint contains (x, y, z) coordinates in world space
- **AND** the data type is float32 for memory efficiency
- **AND** the file can be loaded successfully by NumPy