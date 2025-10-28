# YouTube Batch Download Specification

## ADDED Requirements

### Requirement: Batch URL Processing
The system SHALL parse and process a batch file containing YouTube video URLs for automated downloading.

#### Scenario:
Given a text file containing YouTube URLs, the system must read all URLs and prepare them for download processing.

#### Scenario:
When processing the video-list.txt file, the system must handle various YouTube URL formats and prepare them for sequential download.

#### Scenario:
When encountering invalid URLs, the system must skip them and log the error without stopping the entire batch process.

### Requirement: Optimal Format Selection
The system SHALL automatically select optimal video formats prioritizing H.264 codec, 1080p resolution, and highest available FPS, but SHALL prioritize successful downloads over strict quality requirements.

#### Scenario:
When downloading a YouTube video, the system must select the best available format using the following priority hierarchy: H.264/avc1 codec at 1920x1080 with highest FPS (≥24) > VP9/AV01 codec at 1920x1080 with highest FPS (≥24) > H.264/avc1 codec at 1280x720 with highest FPS (≥24) > Any available codec at 854x480 with highest FPS (≥24) > Best available quality regardless of resolution or codec.

#### Scenario:
When multiple format options are available for a video, the system must implement comprehensive fallback logic: first try H.264 at 1080p, then VP9 at 1080p, then H.264 at 720p, then any codec at 480p, and finally accept any available quality to ensure download completion.

#### Scenario:
When all preferred formats are unavailable, the system SHALL download the best available format to ensure no video is missed, documenting the actual quality obtained in the download log.

### Requirement: File Organization
The system SHALL create and organize downloaded files into a numbered folder structure with separate video and audio files.

#### Scenario:
After successfully downloading video content, the system must organize files into a structured dataset format.

#### Scenario:
When downloading completes successfully, the system must create `/videoN/` folders containing `video.mp4` and `audio.m4a` files for each video.

#### Scenario:
When some videos fail to download, the system must maintain sequential numbering for successful downloads without gaps.

### Requirement: Download Execution
The system SHALL execute batch downloads with robust error handling, retry logic, and progress tracking.

#### Scenario:
The system must execute the download process for all videos in the list with proper error handling.

#### Scenario:
When downloading multiple videos, the system must process them sequentially with appropriate delays to avoid IP blocking.

#### Scenario:
When a video download fails, the system must retry up to 3 times with exponential backoff before moving to the next video.

### Requirement: Format Validation
The system SHALL validate downloaded video files and log actual quality obtained, accepting all successfully downloaded files regardless of quality variations.

#### Scenario:
After each download completes, the system must verify file integrity and document the actual resolution, FPS, and codec obtained.

#### Scenario:
When validation completes, the system must log the achieved quality metrics: actual resolution (ideally 1080p, acceptable 720p, minimum 480p), actual FPS (targeting highest available, minimum 24), and actual codec used.

#### Scenario:
When files are downloaded at lower quality than preferred, the system must log the deviation but consider the download successful, prioritizing dataset completeness over strict quality requirements.

### Requirement: Command Line Interface
The system SHALL provide a simple command-line interface that accepts the video list file as a parameter.

#### Scenario:
When executing `python main.py video-list.txt`, the system shall automatically read all URLs from the specified file and begin batch processing.

#### Scenario:
When no parameters are provided, the system shall display usage instructions and examples.

#### Scenario:
When the specified video list file doesn't exist, the system shall provide a clear error message and exit gracefully.

### Requirement: Progress Tracking and User Feedback
The system SHALL provide real-time progress tracking and comprehensive user feedback during download operations.

#### Scenario:
During batch processing, the system shall display progress indicators like "[1/60] Processing: URL" and real-time status updates.

#### Scenario:
When each video completes, the system shall show success status with quality information: "✓ Downloaded: video1/ (1080p H.264 @ 30fps)".

#### Scenario:
When videos fail after retries, the system shall display clear warnings: "⚠ Skipped: Video unavailable after 3 attempts".

#### Scenario:
When the entire batch completes, the system shall display summary statistics: "Batch complete! 57/60 videos downloaded successfully".

### Requirement: Logging and Documentation Generation
The system SHALL automatically generate comprehensive logs and documentation files in markdown format.

#### Scenario:
After batch completion, the system shall generate `USAGE.md` with complete installation, usage instructions, and examples.

#### Scenario:
The system shall create `download_log.txt` containing success/failure status for each processed URL with timestamps.

#### Scenario:
The system shall generate `quality_report.txt` documenting actual vs preferred quality metrics for all downloaded videos.

#### Scenario:
The system shall create `progress.json` containing real-time progress data and batch statistics for programmatic access.

### Requirement: Comprehensive Download Summary
The system SHALL generate a detailed markdown summary document listing exactly what was downloaded for reference and scrutiny.

#### Scenario:
After batch completion, the system shall create `DOWNLOAD_SUMMARY.md` containing complete details of every successful download including video number, original URL, actual resolution, FPS, codec, file sizes, and folder location.

#### Scenario:
The summary document shall include a table format with columns: Video #, Original URL, Resolution, FPS, Codec, Video Size, Audio Size, Folder Path, Quality Status (Preferred/Downgraded/Fallback).

#### Scenario:
For failed downloads, the summary shall document the reason for failure and number of retry attempts made.

#### Scenario:
The summary shall include overall batch statistics: total videos processed, successful downloads, failed downloads, total storage used, and quality distribution breakdown.

### Requirement: URL Format Processing
The system SHALL properly parse and extract YouTube URLs from the numbered text file format.

#### Scenario:
When processing video-list.txt, the system shall extract URLs from lines formatted as "1. https://www.youtube.com/watch?v=EXAMPLE" by removing numbering prefixes and extracting only the URL portion.

#### Scenario:
The system shall handle various URL formats: youtube.com, youtu.be, playlist URLs, and URLs with additional parameters like ?si= or &list=.

#### Scenario:
When parsing fails for a line, the system shall log the problematic line and continue processing other valid URLs.

#### Scenario:
The system shall validate extracted URLs as proper YouTube URLs before attempting downloads.

### Requirement: Script Architecture and Modularity
The system SHALL be implemented as a modular Python script with clear separation of concerns.

#### Scenario:
The script shall be organized into separate modules: main.py (entry point), downloader.py (core logic), validator.py (quality checks), organizer.py (file structure), and logger.py (documentation).

#### Scenario:
Each module shall have clear responsibilities and well-defined interfaces to enable maintenance and testing.

#### Scenario:
The system shall include a `requirements.txt` file listing all Python dependencies for easy installation.

#### Scenario:
All functionality shall be accessible through the simple command `python main.py video-list.txt` as requested.

### Requirement: Duplicate URL Handling
The system SHALL detect and handle duplicate YouTube URLs in the input file to prevent redundant downloads.

#### Scenario:
When processing the video list file, the system shall identify duplicate video URLs and skip subsequent occurrences after the first successful download.

#### Scenario:
When a duplicate URL is detected, the system shall log "Duplicate detected: [URL] - Skipping, already downloaded as videoN" where N is the original video number.

#### Scenario:
If the first occurrence of a duplicate URL failed to download, the system shall attempt to download the duplicate occurrence on its next processing position.

#### Scenario:
When duplicate detection occurs, the system shall maintain sequential numbering for successful downloads without gaps while documenting which URLs were skipped as duplicates.

#### Scenario:
The system shall treat URLs with different YouTube formats but identical video IDs as duplicates (e.g., youtube.com/watch?v=ABC123 and youtu.be/ABC123).