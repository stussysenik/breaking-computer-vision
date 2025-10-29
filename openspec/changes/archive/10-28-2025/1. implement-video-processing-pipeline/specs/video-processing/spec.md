## ADDED Requirements

### Requirement: Video Scene Segmentation
The system SHALL automatically detect and segment video content based on scene changes using content-aware detection algorithms.

#### Scenario: Scene detection on raw video
- **WHEN** processing a video file with multiple scenes
- **THEN** the system SHALL detect scene boundaries using AdaptiveDetector
- **AND** SHALL generate timestamp pairs for each detected scene

#### Scenario: Minimum scene length filtering
- **WHEN** detected scenes are shorter than 2.0 seconds
- **THEN** the system SHALL filter out short scenes to reduce noise
- **AND** SHALL only process scenes meeting minimum duration requirements

#### Scenario: Video segment extraction
- **WHEN** scene boundaries are identified
- **THEN** the system SHALL extract video segments from source video
- **AND** SHALL save segments with descriptive filenames including start/end timestamps

### Requirement: Audio Beat Tracking and Synchronization
The system SHALL extract audio tracks from video segments and perform beat tracking with frame-perfect synchronization to video content.

#### Scenario: Audio standardization
- **WHEN** processing source audio files
- **THEN** the system SHALL convert audio to mono 22.05kHz WAV format
- **AND** SHALL maintain audio quality while standardizing for analysis

#### Scenario: Frame-synchronized beat tracking
- **WHEN** analyzing video segment audio
- **THEN** the system SHALL calculate hop_length = sample_rate // video_fps
- **AND** SHALL use librosa beat_track with units='frames' for video synchronization

#### Scenario: Rhythm timeline generation
- **WHEN** beats are detected in audio
- **THEN** the system SHALL generate rhythm timeline with beat frames and timestamps
- **AND** SHALL include estimated BPM and beat timing metadata

### Requirement: Batch Processing with Progress Tracking
The system SHALL support batch processing of multiple video files with resumable progress tracking and comprehensive error handling.

#### Scenario: Progress state management
- **WHEN** processing multiple videos
- **THEN** the system SHALL maintain progress state in JSON checkpoint files
- **AND** SHALL allow resuming from interruption without reprocessing completed videos

#### Scenario: Error recovery
- **WHEN** processing fails on a specific video
- **THEN** the system SHALL log detailed error information
- **AND** SHALL continue processing remaining videos without stopping entire batch

#### Scenario: Selective processing
- **WHEN** resuming interrupted processing
- **THEN** the system SHALL skip already processed videos based on checkpoint state
- **AND** SHALL only process videos that failed or weren't completed

### Requirement: Organized Output Structure
The system SHALL organize output files in a structured directory hierarchy with traceable lineage from source videos to processed segments.

#### Scenario: Directory mirroring
- **WHEN** processing videos from /videos/video-X/ structure
- **THEN** the system SHALL create corresponding /segments/video-X/ structure
- **AND** SHALL maintain original directory hierarchy for traceability

#### Scenario: Co-located metadata
- **WHEN** creating video segments
- **THEN** the system SHALL co-locate JSON rhythm timeline files with video segments
- **AND** SHALL use matching base filenames for easy association

#### Scenario: Comprehensive file naming
- **WHEN** saving processed segments
- **THEN** the system SHALL use descriptive naming: scene-XXX_start-YYYY_end-ZZZ.mp4
- **AND** SHALL include source video ID and temporal information in filenames

### Requirement: Dual Logging System
The system SHALL generate both human-readable and machine-readable logs for monitoring, debugging, and research analysis.

#### Scenario: Human-readable run summary
- **WHEN** completing batch processing
- **THEN** the system SHALL generate markdown summary with run parameters and aggregate statistics
- **AND** SHALL include success/failure counts, processing time, and top errors

#### Scenario: Machine-readable processing log
- **WHEN** processing each segment
- **THEN** the system SHALL append row to CSV log with segment metadata and processing status
- **AND** SHALL include source info, timing details, beat tracking results, and error codes

#### Scenario: Real-time progress reporting
- **WHEN** processing videos
- **THEN** the system SHALL provide console updates for current video and segment progress
- **AND** SHALL display estimated remaining time and current processing rates

### Requirement: Simple Execution Interface
The system SHALL provide a simple command-line interface for executing the complete pipeline with configurable parameters.

#### Scenario: Single command execution
- **WHEN** running the pipeline
- **THEN** users SHALL execute: python run_pipeline.py [source_dir] [target_dir]
- **AND** the system SHALL process all videos with default parameters

#### Scenario: Dry-run mode
- **WHEN** testing pipeline configuration
- **THEN** users SHALL use --dry-run flag to validate setup without processing
- **AND** the system SHALL report what would be processed without creating files

#### Scenario: Configuration override
- **WHEN** customizing detection parameters
- **THEN** users SHALL provide optional command-line arguments for thresholds and settings
- **AND** the system SHALL use provided values instead of defaults