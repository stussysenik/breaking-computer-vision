## ADDED Requirements

### Requirement: 3D-to-2D Camera Projection
The system SHALL project 3D physics data onto 2D video frames using estimated camera parameters.

#### Scenario: Camera parameter estimation
- **WHEN** initializing the visualization engine
- **THEN** it creates plausible camera intrinsics using frame dimensions
- **AND** sets focal length to frame width as a reasonable heuristic
- **AND** positions camera at (0, 0, 5) in world coordinates looking at origin
- **AND** creates camera matrix, distortion coefficients, rotation and translation vectors

#### Scenario: Point projection
- **WHEN** projecting 3D points to 2D pixel coordinates
- **THEN** it uses cv2.projectPoints with the estimated camera parameters
- **AND** converts 3D world coordinates to 2D image coordinates
- **AND** handles coordinate system transformations (world → camera → image)
- **AND** returns pixel coordinates that accurately map to video frame positions

### Requirement: Balance Visualization
The system SHALL visualize the performer's balance by showing center of mass relative to base of support.

#### Scenario: Base of support detection
- **WHEN** analyzing a frame for balance visualization
- **THEN** it identifies contact points with the ground (feet, hands)
- **AND** projects these 3D contact points to 2D pixel coordinates
- **AND** creates a convex hull or polygon representing the base of support
- **AND** fills the polygon with semi-transparent green coloring

#### Scenario: Center of mass display
- **WHEN** displaying balance information
- **THEN** it projects the 3D center of mass to 2D pixel coordinates
- **AND** tests if the COM is inside the base of support polygon
- **AND** draws the COM as a green dot if stable (inside polygon)
- **AND** draws the COM as a red dot if unstable (outside polygon)
- **AND** shows an instability vector from polygon center to unstable COM position

### Requirement: Rotation Dashboard
The system SHALL display rotational speed and body axis alignment for spinning movements.

#### Scenario: RPM display
- **WHEN** visualizing rotational motion
- **THEN** it displays the current angular velocity in RPM
- **AND** formats the value as "RPM: XXX" text overlaid on the video
- **AND** positions the text in a non-intrusive area of the frame
- **AND** updates the value in real-time as the dancer rotates

#### Scenario: Body axis visualization
- **WHEN** showing body orientation
- **THEN** it defines a 3D axis from head through center of mass
- **THEN** projects the head, COM, and floor reference points to 2D
- **AND** draws a red line from head to COM showing actual body axis
- **AND** draws a white/gray line from COM to floor showing ideal vertical axis
- **AND** highlights axis deviation for balance analysis

### Requirement: Kinetic Chain Visualization
The system SHALL visualize energy flow and force direction through the body's kinetic chain.

#### Scenario: Energy flow skeleton
- **WHEN** displaying kinetic energy distribution
- **THEN** it maps kinetic energy values to colors and line thickness
- **AND** draws bone connections between keypoints with dynamic styling
- **AND** uses blue/thin lines for low energy and red/thick lines for high energy
- **AND** smoothly interpolates colors based on energy magnitude

#### Scenario: Momentum vectors
- **WHEN** showing force direction through joints
- **THEN** it extracts momentum vectors for key joints (hands, feet)
- **AND** scales the vectors for visibility while preserving direction
- **THEN** projects 3D vector start and end points to 2D coordinates
- **AND** draws arrows showing momentum direction and relative magnitude
- **AND** uses color coding to distinguish different joint contributions

### Requirement: Video Output Generation
The system SHALL generate annotated video files with all physics visualizations.

#### Scenario: Frame-by-frame processing
- **WHEN** creating the output video
- **THEN** it loads the original video frame by frame
- **AND** applies all visualizations to each frame using OpenCV drawing functions
- **AND** synchronizes physics data with video frames by timestamp or frame index
- **AND** handles edge cases for first/last frames where velocity data is unavailable

#### Scenario: Video encoding
- **WHEN** writing the annotated video
- **THEN** it initializes VideoWriter with appropriate codec (H.264 recommended)
- **AND** matches the input video's frame rate and resolution
- **AND** writes each processed frame with visualizations to the output file
- **AND** releases video resources properly upon completion
- **AND** validates that the output video plays correctly with all annotations visible