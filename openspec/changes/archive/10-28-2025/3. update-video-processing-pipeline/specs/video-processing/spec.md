## ADDED Requirements

### Requirement: Organized Segment Storage Structure
The system SHALL organize video segments using a hierarchical structure that maintains chronological order and preserves video metadata.

#### Scenario: Segment folder creation
- **WHEN** processing video-1 titled "Team Worldwide vs Jinjo Crew"
- **THEN** create directory `/segments/video-1/Team Worldwide vs Jinjo Crew/`
- **AND** all segment files are placed within this directory

#### Scenario: Chronological order preservation
- **WHEN** processing multiple videos in sequence
- **THEN** segment folders maintain video-1, video-2, video-3 ordering
- **AND** video titles are nested within their respective video-id folders

### Requirement: Human-Readable Processing Time Format
The system SHALL display processing durations in MINUTES:SECONDS:MILLISECONDS format for improved readability.

#### Scenario: Processing time formatting
- **WHEN** a segment takes 125.75 seconds to process
- **THEN** record as "02:05.750" in the processing_time_seconds column
- **AND** ensure consistent formatting across all CSV entries

### Requirement: Enhanced Video Quality Assessment Parameters
The system SHALL calculate and record 6 additional quality assessment parameters for each video segment.

#### Scenario: Person count proxy calculation
- **WHEN** analyzing a segment with multiple dancers
- **THEN** calculate person_count_proxy using motion detection and clustering
- **AND** record integer value representing estimated person count

#### Scenario: Sharpness assessment
- **WHEN** processing video frames
- **THEN** calculate laplacian_variance to quantify image sharpness
- **AND** record numeric value for motion blur detection

#### Scenario: Lighting quality measurement
- **WHEN** analyzing segment frames
- **THEN** calculate avg_brightness from pixel intensity values
- **AND** record value for identifying poorly lit segments

#### Scenario: Camera movement detection
- **WHEN** processing consecutive frames
- **THEN** calculate camera_shake_proxy using frame-to-frame motion vectors
- **AND** record value for identifying unstable footage

#### Scenario: Motion intensity analysis
- **WHEN** analyzing segment content
- **THEN** calculate avg_frame_diff to quantify movement intensity
- **AND** record value for distinguishing between different dance styles

#### Scenario: Color dominance detection
- **WHEN** processing segment frames
- **THEN** calculate dominant_color_hex using K-means clustering
- **AND** record hex value for identifying problematic lighting conditions

### Requirement: Per-Segment Rhythm Metadata Files
The system SHALL create individual JSON files containing rhythm analysis data for each video segment only.

#### Scenario: Segment-specific JSON creation
- **WHEN** processing scene-001 spanning 12.345 to 18.987 seconds
- **THEN** create file `scene-001_start-00.00.12.345_end-00.00.18.987.json`
- **AND** JSON contains only beat times within the 6.642 second segment duration
- **AND** include segment-specific tempo estimation if available

#### Scenario: Rhythm data filtering
- **WHEN** master rhythm timeline contains beats at [0.5, 1.2, 1.8, 12.4, 13.0, 19.5] seconds
- **AND** segment spans 12.345 to 18.987 seconds
- **THEN** per-segment JSON contains only [12.4, 13.0] beats
- **AND** adjust beat times relative to segment start (12.4 becomes 0.055, 13.0 becomes 0.655)