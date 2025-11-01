## ADDED Requirements

### Requirement: Audio Segment Extraction
The system SHALL provide a standalone script that extracts audio segments matching existing video segment timestamps from processed data.

#### Scenario: Extract audio segments for processed video
- **WHEN** the audio segment extraction script is run on a directory containing processed video segments
- **AND** each video folder contains JSON files with segment timestamps and a standardized audio source file
- **THEN** the script SHALL create WAV audio segments with identical timestamps to the video segments
- **AND** each audio segment SHALL be named using the same pattern as the corresponding video segment (scene-XXX_start-XX.XX.XXX_end-XX.XX.XXX.wav)

#### Scenario: Skip existing segments
- **WHEN** the script encounters an audio segment file that already exists
- **THEN** the script SHALL skip processing that segment and continue to the next one
- **AND** log the skip action for progress tracking

#### Scenario: Handle missing source audio
- **WHEN** a video folder does not contain the expected standardized audio source file
- **THEN** the script SHALL log an error and continue processing other video folders
- **AND** not crash or terminate the entire batch processing

### Requirement: Lossless Audio Quality Preservation
The system SHALL preserve the original audio quality when extracting segments.

#### Scenario: Extract audio segment without quality loss
- **WHEN** extracting an audio segment from a 22kHz mono WAV source file
- **THEN** the extracted segment SHALL maintain identical 22kHz mono WAV quality
- **AND** use ffmpeg `-c copy` mode to avoid re-encoding
- **AND** preserve sample rate, bit depth, and channel configuration exactly

#### Scenario: Validate audio segment integrity
- **WHEN** an audio segment extraction is completed
- **THEN** the script SHALL validate that the output file can be read successfully
- **AND** log any validation failures for debugging

### Requirement: Timestamp Precision Alignment
The system SHALL maintain precise timestamp alignment between video and audio segments.

#### Scenario: Parse segment timestamps from JSON
- **WHEN** processing video segment JSON files containing scene start/end times
- **THEN** the script SHALL extract exact start_time and end_time values
- **AND** use these precise timestamps for audio segment boundaries
- **AND** format timestamps consistently with existing segment naming convention

#### Scenario: Generate matching segment filenames
- **WHEN** creating an audio segment filename
- **THEN** the filename SHALL match the corresponding video segment filename exactly (except for extension)
- **AND** follow the pattern: scene-XXX_start-HH.MM.SS.mmm_end-HH.MM.SS.mmm.wav
- **AND** use zero-padded scene numbers (001, 002, etc.)

### Requirement: Batch Processing Capability
The system SHALL efficiently process multiple videos and thousands of segments.

#### Scenario: Process entire segments directory
- **WHEN** the script is run with the base segments directory path
- **THEN** it SHALL discover all video-X folders and process each one sequentially
- **AND** provide progress tracking showing current video and segment counts
- **AND** estimate remaining processing time based on average segment processing time

#### Scenario: Resume interrupted processing
- **WHEN** the script is interrupted and restarted on the same dataset
- **THEN** it SHALL skip previously processed segments and continue from where it left off
- **AND** maintain a progress log showing completed and remaining work