## ADDED Requirements

### Requirement: Biomechanical Mass Model
The system SHALL create a scientifically accurate body segment mass distribution using de Leva (1996) parameters.

#### Scenario: Mass vector creation
- **WHEN** the biomechanics engine initializes
- **THEN** it creates a mass_weights_vector of shape `(133,)` that sums to 1.0
- **AND** maps each of the 133 RTMW3D keypoints to appropriate body segments
- **AND** uses de Leva (1996) male data for segment mass percentages
- **AND** applies assumed total body mass (default 75kg) for absolute calculations

#### Scenario: Keypoint to segment mapping
- **WHEN** creating the mass distribution
- **THEN** it assigns segment masses to relevant keypoints (e.g., forearm mass to wrist/elbow)
- **AND** handles bilateral symmetry for left/right body segments
- **AND** validates that all 133 keypoints have appropriate mass assignments
- **AND** ensures mass conservation (total equals 1.0 or 100%)

### Requirement: Center of Mass Calculation
The system SHALL calculate the body's center of mass for every frame using vectorized operations.

#### Scenario: COM calculation
- **WHEN** provided with pose data of shape `(N, 133, 3)` and mass vector of shape `(133,)`
- **THEN** it calculates center of mass using np.average with mass weights
- **AND** returns an array of shape `(N, 3)` containing COM positions for each frame
- **AND** performs the calculation in O(N) time using vectorized NumPy operations
- **AND** avoids Python loops over frames for performance

#### Scenario: Validation
- **WHEN** COM calculation completes
- **THEN** the output contains no NaN or infinite values
- **AND** the COM trajectory is physically plausible (smooth movement)
- **AND** each frame's COM is within reasonable bounds of the body keypoints

### Requirement: Kinematic Calculations
The system SHALL calculate linear and angular velocities from pose data using numerical differentiation.

#### Scenario: Linear velocity calculation
- **WHEN** provided with pose data and video frame rate
- **THEN** it calculates linear velocity using np.gradient along the time axis
- **AND** converts from units/frame to units/second using the frame rate
- **AND** returns velocity array of shape `(N, 133, 3)` for all keypoints
- **AND** uses central difference method for numerical stability

#### Scenario: Angular velocity calculation
- **WHEN** calculating whole-body rotation
- **THEN** it tracks shoulder plane orientation change between frames
- **AND** calculates angular velocity in radians per second
- **AND** converts to RPM (Revolutions Per Minute) for display
- **AND** handles edge cases for the first and last frames

### Requirement: Kinetic Energy and Momentum
The system SHALL calculate kinetic energy and momentum vectors for each joint using biomechanical principles.

#### Scenario: Kinetic energy calculation
- **WHEN** provided with velocity data and segment masses
- **THEN** it calculates KE using the formula 0.5 * m * |v|^2
- **AND** returns KE array of shape `(N, 133)` for all joints across all frames
- **AND** uses NumPy broadcasting for efficient computation
- **AND** handles mass vector reshaping for proper dimensional alignment

#### Scenario: Momentum calculation
- **WHEN** calculating momentum vectors
- **THEN** it computes momentum as m * v for each joint
- **AND** returns momentum array of shape `(N, 133, 3)` with vector components
- **AND** applies proper NumPy broadcasting for mass-velocity multiplication
- **AND** provides both magnitude and vector components for visualization

### Requirement: Performance Optimization
The system SHALL use vectorized NumPy operations to ensure high performance processing.

#### Scenario: Vectorized operations
- **WHEN** performing any biomechanical calculation
- **THEN** it processes the entire `(N, K, 3)` array at once using NumPy functions
- **AND** avoids Python for loops that iterate over frames
- **AND** uses np.gradient, np.average, and other vectorized functions
- **AND** achieves processing time scaling linearly with frame count, not quadratically

#### Scenario: Memory efficiency
- **WHEN** processing large pose datasets
- **THEN** it manages memory usage through efficient array operations
- **AND** avoids unnecessary array copies in intermediate calculations
- **AND** uses appropriate data types (float32 vs float64) for memory/accuracy balance
- **AND** provides memory usage estimates for large video files