## ADDED Requirements

### Requirement: Production-Grade Audio Standardization
The system SHALL standardize all audio to research-grade specifications before processing.

#### Scenario: Convert audio to standardized format
- **WHEN** processing any video source
- **THEN** extract audio and convert to mono, 22050 Hz .wav format
- **AND** save as `[title]_audio_22k_mono.wav` for librosa processing
- **AND** use standardized audio as source for all beat tracking

#### Scenario: Frame-perfect audio-video alignment
- **WHEN** performing beat tracking analysis
- **THEN** calculate hop_length = sample_rate // video_fps for perfect frame alignment
- **AND** use 'frames' units in librosa.beat_track for video frame synchronization
- **AND** ensure beat_frames align exactly with video frame numbers

### Requirement: Advanced Scene Detection Parameters
The system SHALL use research-grade PySceneDetect configuration for optimal scene segmentation.

#### Scenario: Content-aware scene detection
- **WHEN** detecting scenes in breakdancing videos
- **THEN** use AdaptiveDetector with adaptive_threshold=3.0, min_content_val=15.0
- **AND** set minimum scene duration to 2.0 seconds to filter junk cuts
- **AND** apply frame-window=3 for subtle edit detection in dynamic footage

### Requirement: Research-Grade Output Structure
The system SHALL generate organized outputs following the PRD specification for research reproducibility.

#### Scenario: Generate rhythm timeline JSON
- **WHEN** creating video segments
- **THEN** generate corresponding JSON with complete metadata and beat timeline
- **AND** include source_info, librosa_parameters, and rhythm_timeline sections
- **AND** provide beat_frames and beat_times_sec for frame-perfect alignment

#### Scenario: Create comprehensive logging artifacts
- **WHEN** starting pipeline processing
- **THEN** generate run_summary_YYYYMMDD_HHMMSS.md with parameters and aggregate results
- **AND** create processing_log.csv with per-segment details for research analysis
- **AND** include all critical metrics: BPM, beat_count, processing status, error messages

### Requirement: Hidden File Filtering
The system SHALL filter out hidden files and system-generated files before video processing.

#### Scenario: Skip hidden files during discovery
- **WHEN** scanning for video files in source directories
- **THEN** skip files starting with '.' (including .DS_Store, ._* files)
- **AND** log filtered files for debugging purposes

#### Scenario: Handle macOS duplicate files
- **WHEN** encountering both 'title.mp4' and 'title_video.mp4'
- **THEN** process the original 'title.mp4' for combined content
- **AND** use '[title]_video.mp4' specifically for scene detection source
- **AND** use '[title]_audio.mp3' for audio extraction source

### Requirement: Preserved Directory Structure
The system SHALL maintain the original video-1/ directory structure in output segments.

#### Scenario: Create organized output structure
- **WHEN** processing video from '/videos/video-1/title.mp4'
- **THEN** create output in '/segments/video-1/segments/' and '/segments/video-1/audio/'
- **AND** preserve the video-1 identifier instead of using full video titles

### Requirement: Robust Progress Tracking
The system SHALL provide reliable progress tracking with resume capability.

#### Scenario: Save progress after each video
- **WHEN** a video completes processing successfully
- **THEN** immediately save progress state to disk
- **AND** include estimated completion time based on average processing speed

#### Scenario: Resume from interruption point
- **WHEN** pipeline is restarted with --resume flag
- **THEN** skip videos already in processed_videos list
- **AND** continue from next unprocessed video

### Requirement: Beat Tracking Error Handling
The system SHALL gracefully handle beat tracking failures without stopping pipeline execution.

#### Scenario: Beat tracking numpy format error
- **WHEN** numpy formatting error occurs during beat tracking
- **THEN** log the error and continue with next video
- **AND** mark beat tracking as failed but video processing as successful

### Requirement: Scene Detection Timeout
The system SHALL implement timeout protection for scene detection operations.

#### Scenario: Scene detection hanging
- **WHEN** scene detection exceeds timeout threshold (configurable)
- **THEN** terminate scene detection and mark video as partially processed
- **AND** continue with available segments or skip to next video

### Requirement: Organized Log Structure by Session
The system SHALL organize all log files by session identifier for clean management.

#### Scenario: Session-based log organization
- **WHEN** initializing pipeline session
- **THEN** create session-specific log directory: `logs/session-{session_id}/`
- **AND** organize all logs (pipeline, progress, CSV) under session directory
- **AND** maintain clean root logs directory without scattered files

#### Scenario: Session log file structure
- **WHEN** creating log files for a session
- **THEN** structure files as: `logs/session-{session_id}/{pipeline|progress|processing}_{session_id}.{log|csv|json}`
- **AND** ensure all log files share consistent session identifier
- **AND** provide clear association between session logs and processed data

### Requirement: Enhanced Error Logging
The system SHALL provide detailed error logging for production debugging.

#### Scenario: Video processing failure
- **WHEN** any step of video processing fails
- **THEN** log detailed error information including stack trace
- **AND** include error in failed_videos list with timestamp
- **AND** continue processing next video instead of stopping pipeline

### Requirement: Processing Time Bug Fix
The system SHALL correctly calculate and record video processing times.

#### Scenario: Accurate time tracking
- **WHEN** recording video processing completion
- **THEN** calculate actual elapsed time (not timestamp confusion)
- **AND** store realistic processing durations in progress logs
- **AND** use proper time arithmetic for completion estimation

### Requirement: Beat Tracking Complete Failure Handling
The system SHALL handle systematic beat tracking failures more gracefully.

#### Scenario: Systematic beat tracking failure
- **WHEN** beat tracking fails for all videos with identical numpy errors
- **THEN** log warning about beat tracking system being disabled
- **AND** continue pipeline without beat tracking attempts
- **AND** optionally provide beat tracking bypass flag

### Requirement: Scene Detection Deadlock Prevention
The system SHALL prevent scene detection from hanging indefinitely.

#### Scenario: Scene detection hanging
- **WHEN** scene detection exceeds reasonable time limit (>10 minutes per video)
- **THEN** force terminate scene detection process
- **AND** log specific scene detection timeout error
- **AND** continue with available segments or skip to next video