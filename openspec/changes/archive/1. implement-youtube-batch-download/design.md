# Design: YouTube Batch Download System

## Architecture Overview
A modular Python command-line batch download system built around yt-dlp with comprehensive format selection, user feedback, and automatic documentation generation.

## Key Components

### 1. Format Selection Strategy
- **Primary**: H.264/avc1 codec at 1920x1080 with highest available FPS
- **Secondary**: VP9/AV01 codec at 1920x1080 with highest FPS
- **Tertiary**: H.264/avc1 codec at 1280x720 with highest FPS
- **Quaternary**: Any codec at 854x480 with highest FPS
- **Final**: Best available quality regardless of specs (download-first priority)
- **Format Selector**: `bv[height=1080][vcodec^=avc1][fps>=24]+ba[ext=m4a]/bv[height=1080][fps>=24]+ba/bv[height=720][vcodec^=avc1][fps>=24]+ba/bv[height>=480][fps>=24]+ba/bestvideo+bestaudio/best`

### 2. File Organization
- **Base Path**: `/Volumes/Kai/1. PROJECTS/computer-vision/10-26-2025/video dataset/`
- **Structure**: `/videoN/` folders where N is sequential (1, 2, 3...)
- **Files per folder**: `video.mp4` and `audio.m4a`

### 3. Script Architecture
```
youtube-batch-downloader/
├── main.py                 # Command-line interface and entry point
├── downloader.py           # Core yt-dlp download logic
├── validator.py            # Quality validation and verification
├── organizer.py            # File structure creation and naming
├── logger.py              # Progress tracking and documentation generation
├── requirements.txt        # Python dependencies (yt-dlp, etc.)
└── README.md              # Basic project information
```

### 4. Download Process
1. Parse video list file from command line argument
2. Validate file existence and URL format
3. Display real-time progress tracking "[1/60] Processing: URL"
4. Select optimal format using 5-tier fallback hierarchy
5. Download video and audio with retry logic
6. Validate downloaded files and log quality metrics
7. Create numbered folder structure with standardized naming
8. Generate comprehensive documentation and reports

### 5. User Interface and Feedback
- **Simple usage**: `python main.py video-list.txt`
- **Real-time progress**: Visual indicators during batch processing
- **Quality feedback**: Show actual resolution, FPS, codec for each download
- **Summary statistics**: Final success/failure counts and batch completion
- **Error messages**: Clear feedback for missing files or network issues

### 6. Documentation Generation
- **USAGE.md**: Complete installation and usage guide with examples
- **download_log.txt**: Timestamped success/failure status per URL
- **quality_report.txt**: Actual vs preferred quality metrics analysis
- **progress.json**: Structured data for programmatic access
- **Auto-generated**: All documentation created automatically after each batch

### 7. Error Handling
- Retry failed downloads (up to 3 attempts with exponential backoff)
- Skip unavailable videos with clear warning messages
- Handle network timeouts and IP blocking gracefully
- Validate command line arguments and file existence
- Validate downloaded files integrity and completeness

## Technical Considerations

### Dependencies
- `yt-dlp` (latest version)
- `ffmpeg` for format conversion/merging if needed
- Bash/Python for orchestration

### Performance
- Sequential downloads to avoid IP blocking
- Rate limiting between requests
- Progress tracking for batch operations

### Validation
- Verify video resolution, FPS, and codec (documenting actual quality)
- Check audio file integrity
- Validate file structure creation
- Report download statistics including quality variations
- Log successful downloads even when quality deviates from preferences