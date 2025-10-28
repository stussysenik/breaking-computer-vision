# YouTube Batch Downloader

A powerful Python command-line tool for batch downloading YouTube videos with intelligent format selection, organized file structure, and comprehensive quality validation.

## Features

- **Intelligent Format Selection**: Prioritizes H.264 codec, 1080p resolution, and high FPS with automatic fallback
- **Organized File Structure**: Creates numbered folders (/video1/, /video2/, etc.) with separate video and audio files
- **Robust Error Handling**: Retry logic with exponential backoff and graceful failure handling
- **Quality Validation**: Post-download verification with comprehensive quality metrics
- **Real-time Progress**: Visual progress tracking with detailed feedback
- **Automatic Documentation**: Generates usage guides, logs, and quality reports

## Quick Start

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Install FFmpeg** (if not already installed):
   ```bash
   # macOS
   brew install ffmpeg

   # Ubuntu/Debian
   sudo apt-get install ffmpeg
   ```

3. **Create Video List**:
   Create a text file with YouTube URLs (one per line):
   ```
   https://www.youtube.com/watch?v=dQw4w9WgXcQ
   https://youtu.be/abc123def456
   ```

4. **Run the Downloader**:
   ```bash
   python main.py video-list.txt
   ```

## File Organization

Downloaded files are organized as:
```
/Volumes/Kai/1. PROJECTS/computer-vision/10-26-2025/video dataset/
├── video1/
│   ├── video.mp4
│   └── audio.m4a
├── video2/
│   ├── video.mp4
│   └── audio.m4a
└── ...
```

## Format Selection Priority

1. **Primary**: H.264/avc1 codec at 1920x1080 with ≥24 FPS
2. **Secondary**: Any codec at 1920x1080 with ≥24 FPS
3. **Tertiary**: H.264/avc1 codec at 1280x720 with ≥24 FPS
4. **Quaternary**: Any codec at ≥854x480 with ≥24 FPS
5. **Fallback**: Best available quality (download-first priority)

## Generated Documentation

Each download session automatically generates:
- `USAGE.md` - Complete installation and usage guide
- `download_log.txt` - Detailed chronological download log
- `quality_report.txt` - Quality analysis and distribution
- `progress.json` - Structured data for programmatic access
- `DOWNLOAD_SUMMARY.md` - Comprehensive download summary

## Requirements

- Python 3.6+
- yt-dlp (automatically installed via requirements.txt)
- FFmpeg (must be installed separately)
- Write access to target directory

## Usage Examples

```bash
# Basic usage
python main.py video-list.txt

# With full path
python main.py /path/to/video-list.txt

# Get help
python main.py --help
```

## Error Handling

- **Retry Logic**: Up to 3 attempts with exponential backoff
- **Network Issues**: Graceful handling of timeouts and connection problems
- **Unavailable Videos**: Clear error messages and automatic skipping
- **File Integrity**: Validation of downloaded files

## Quality Assurance

- Automatic validation of video resolution, FPS, and codec
- File integrity checks to prevent corruption
- Comprehensive quality reporting with actual vs preferred metrics
- Success tracking regardless of quality variations

## Troubleshooting

Common issues and solutions are documented in the auto-generated `USAGE.md` file.

## Architecture

The downloader consists of modular components:
- `main.py` - Command-line interface and orchestration
- `downloader.py` - Core yt-dlp download logic
- `organizer.py` - File structure management
- `validator.py` - Quality validation and verification
- `logger.py` - Progress tracking and documentation generation