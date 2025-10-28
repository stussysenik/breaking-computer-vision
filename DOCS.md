# Comprehensive Documentation: Breaking Computer Vision

## Table of Contents
1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Installation & Setup](#installation--setup)
4. [Usage Guide](#usage-guide)
5. [API Reference](#api-reference)
6. [Configuration](#configuration)
7. [Development Guide](#development-guide)
8. [Troubleshooting](#troubleshooting)
9. [Contributing](#contributing)

## Project Overview

### Purpose
The Breaking Computer Vision project is a specialized dataset building system focused on automated YouTube video downloading and processing for computer vision applications. The project's primary goal is to streamline the creation of high-quality video datasets by automating the labor-intensive process of manually downloading and organizing videos from YouTube.

### Project Goals
- **Automate Dataset Creation**: Eliminate manual video downloading for computer vision training
- **Quality Assurance**: Ensure consistent video quality with intelligent format selection
- **Structured Organization**: Create organized file structures ready for ML pipelines
- **Error Resilience**: Implement robust error handling and retry mechanisms
- **Documentation Generation**: Auto-generate comprehensive usage and quality reports

### Target Audience
- Computer Vision researchers and engineers
- ML engineers needing video datasets
- Data scientists working on video analysis projects
- Development teams requiring automated dataset building tools

## Architecture

### System Components

#### 1. YouTube Batch Download System
The core component responsible for automated video acquisition from YouTube URLs.

**Key Features:**
- Intelligent format selection with 5-tier fallback hierarchy
- Sequential processing with rate limiting
- Separate video and audio file extraction
- Comprehensive error handling and retry logic

#### 2. File Organization Module
Manages the structured directory layout for downloaded content.

**Directory Structure:**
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

#### 3. Quality Validation System
Ensures downloaded files meet quality requirements and documents actual vs preferred specifications.

#### 4. Documentation Generator
Automatically creates comprehensive project documentation and usage guides.

### Technology Stack

#### Core Technologies
- **Python 3.8+**: Primary programming language
- **yt-dlp**: YouTube downloading library with enhanced features
- **ffmpeg**: Media processing and format conversion
- **JSON/Markdown**: Configuration and documentation formats

#### Dependencies
```
yt-dlp>=2023.1.0
requests>=2.28.0
```

### Module Architecture

#### Main Modules
1. **main.py**: Command-line interface and entry point
2. **downloader.py**: Core yt-dlp download logic and format selection
3. **validator.py**: Quality validation and file verification
4. **organizer.py**: File structure creation and sequential numbering
5. **logger.py**: Progress tracking and documentation generation

#### Data Flow
```
Input File (video-list.txt)
    ↓
URL Processing & Validation
    ↓
Format Selection (5-tier hierarchy)
    ↓
Download Execution (with retries)
    ↓
Quality Validation
    ↓
File Organization
    ↓
Documentation Generation
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- ffmpeg (for media processing)
- Sufficient disk space for video storage

### Installation Steps

#### 1. Clone the Repository
```bash
git clone <repository-url>
cd breaking-computer-vision
```

#### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

#### 3. Verify ffmpeg Installation
```bash
ffmpeg -version
```
If not installed, install using your system's package manager:
- **macOS**: `brew install ffmpeg`
- **Ubuntu**: `sudo apt install ffmpeg`
- **Windows**: Download from ffmpeg.org

#### 4. Create Target Directory
```bash
mkdir -p "/Volumes/Kai/1. PROJECTS/computer-vision/10-26-2025/video dataset/"
```

### Configuration Setup

#### Environment Variables
Create a `.env` file if needed:
```
OUTPUT_PATH=/Volumes/Kai/1. PROJECTS/computer-vision/10-26-2025/video dataset/
MAX_RETRIES=3
RATE_LIMIT=1
```

#### Verify Setup
Test the installation with a sample URL:
```bash
python main.py --test https://www.youtube.com/watch?v=EXAMPLE
```

## Usage Guide

### Basic Usage

#### 1. Prepare Video List
Create a text file (e.g., `video-list.txt`) with YouTube URLs:
```
1. https://www.youtube.com/watch?v=VIDEO_ID_1
2. https://www.youtube.com/watch?v=VIDEO_ID_2
3. https://youtu.be/VIDEO_ID_3
```

#### 2. Execute Batch Download
```bash
python main.py video-list.txt
```

#### 3. Monitor Progress
The system provides real-time progress updates:
```
[1/60] Processing: https://www.youtube.com/watch?v=VIDEO_ID_1
✓ Downloaded: video1/ (1080p H.264 @ 30fps)
[2/60] Processing: https://www.youtube.com/watch?v=VIDEO_ID_2
⚠ Skipped: Video unavailable after 3 attempts
```

### Advanced Usage

#### Custom Output Directory
```bash
python main.py video-list.txt --output /custom/path/
```

#### Quality Override
Force specific quality settings:
```bash
python main.py video-list.txt --resolution 720 --codec h264
```

#### Parallel Processing (Experimental)
Increase concurrent downloads:
```bash
python main.py video-list.txt --parallel 2
```

### Command Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--output` | Custom output directory | `/Volumes/Kai/.../video dataset/` |
| `--resolution` | Preferred resolution (1080/720/480) | 1080 |
| `--codec` | Preferred codec (h264/vp9/any) | h264 |
| `--retries` | Maximum retry attempts | 3 |
| `--parallel` | Parallel downloads (experimental) | 1 |
| `--help` | Show help message | - |

## API Reference

### Main Module (main.py)

#### Functions

##### `main()`
**Purpose**: Entry point for the application
**Parameters**: Command line arguments
**Returns**: Exit code (0 for success, 1 for error)

##### `parse_arguments()`
**Purpose**: Parse and validate command line arguments
**Returns**: argparse.Namespace object

##### `validate_input_file(file_path)`
**Purpose**: Validate input file existence and format
**Parameters**:
- `file_path` (str): Path to video list file
**Returns**: Boolean indicating validity

### Downloader Module (downloader.py)

#### Classes

##### `YouTubeDownloader`
**Purpose**: Handles video downloading using yt-dlp

**Methods**:
- `__init__(config)`: Initialize downloader with configuration
- `download_video(url, output_path)`: Download single video
- `select_best_format()`: Select optimal format using hierarchy
- `retry_download(url, attempts)`: Implement retry logic

**Format Selection Priority**:
1. H.264/avc1 at 1920x1080 with ≥24fps
2. VP9/AV01 at 1920x1080 with ≥24fps
3. H.264/avc1 at 1280x720 with ≥24fps
4. Any codec at 854x480 with ≥24fps
5. Best available quality

### Validator Module (validator.py)

#### Classes

##### `QualityValidator`
**Purpose**: Validates downloaded video quality and integrity

**Methods**:
- `validate_video_file(file_path)`: Check video integrity and quality
- `check_resolution(file_path, expected)`: Verify video resolution
- `check_framerate(file_path, expected)`: Verify video frame rate
- `check_codec(file_path, preferred)`: Verify video codec
- `generate_quality_report()`: Create quality metrics report

### Organizer Module (organizer.py)

#### Classes

##### `FileOrganizer`
**Purpose**: Manages file organization and directory structure

**Methods**:
- `create_video_folder(index)`: Create numbered directory
- `organize_files(video_file, audio_file, index)`: Move files to folders
- `generate_folder_structure()`: Create directory tree
- `maintain_sequential_numbering()`: Ensure continuous numbering

### Logger Module (logger.py)

#### Classes

##### `ProgressLogger`
**Purpose**: Tracks progress and generates documentation

**Methods**:
- `log_progress(current, total, url)`: Log current progress
- `log_success(video_info)`: Log successful download
- `log_failure(url, reason)`: Log failed download
- `generate_summary()`: Create batch completion summary
- `create_download_log()`: Generate detailed download log
- `create_quality_report()`: Generate quality analysis report

## Configuration

### Configuration File Format
Create a `config.json` file:
```json
{
  "output_path": "/Volumes/Kai/1. PROJECTS/computer-vision/10-26-2025/video dataset/",
  "format_preferences": {
    "resolution": "1080",
    "codec": "h264",
    "min_fps": 24
  },
  "download_settings": {
    "max_retries": 3,
    "rate_limit": 1,
    "timeout": 300
  },
  "organization": {
    "separate_audio": true,
    "sequential_numbering": true,
    "folder_prefix": "video"
  }
}
```

### Environment Variables
| Variable | Description | Default |
|----------|-------------|---------|
| `YOUTUBE_DL_OUTPUT_PATH` | Override default output directory | - |
| `YOUTUBE_DL_MAX_RETRIES` | Override retry count | 3 |
| `YOUTUBE_DL_RATE_LIMIT` | Override rate limit (seconds) | 1 |
| `YOUTUBE_DL_CONFIG` | Path to custom config file | config.json |

### Format Selector String
The system uses a comprehensive format selector:
```
bv[height=1080][vcodec^=avc1][fps>=24]+ba[ext=m4a]/
bv[height=1080][fps>=24]+ba/
bv[height=720][vcodec^=avc1][fps>=24]+ba/
bv[height>=480][fps>=24]+ba/
bestvideo+bestaudio/best
```

## Development Guide

### Project Structure
```
breaking-computer-vision/
├── main.py                 # Entry point and CLI
├── downloader.py           # Core download logic
├── validator.py            # Quality validation
├── organizer.py            # File organization
├── logger.py              # Progress tracking and docs
├── requirements.txt        # Python dependencies
├── config.json            # Configuration file
├── README.md              # Project overview
├── DOC.md                 # Comprehensive documentation
├── REF.md                 # Quick reference
└── openspec/              # OpenSpec specifications
    ├── AGENTS.md
    ├── project.md
    └── changes/
        └── implement-youtube-batch-download/
```

### Development Workflow

#### 1. Setting Up Development Environment
```bash
git clone <repository>
cd breaking-computer-vision
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirements-dev.txt  # If available
```

#### 2. Code Style Guidelines
- Follow PEP 8 for Python code formatting
- Use type hints for function signatures
- Write comprehensive docstrings
- Keep functions focused and modular

#### 3. Testing
```bash
# Run unit tests
python -m pytest tests/

# Run integration tests
python -m pytest tests/integration/

# Test with sample data
python main.py --test-mode test-video-list.txt
```

#### 4. Adding New Features
1. Create feature branch: `git checkout -b feature-name`
2. Implement changes following existing patterns
3. Add tests for new functionality
4. Update documentation
5. Submit pull request

### OpenSpec Integration
This project uses OpenSpec for managing changes and specifications. Refer to `openspec/AGENTS.md` for guidelines on proposing and implementing changes.

## Troubleshooting

### Common Issues

#### 1. Download Failures
**Problem**: Videos fail to download after multiple retries
**Solutions**:
- Check internet connectivity
- Verify YouTube URL validity
- Update yt-dlp: `pip install --upgrade yt-dlp`
- Check for IP blocking and add delays

#### 2. Format Selection Issues
**Problem**: Wrong video format downloaded
**Solutions**:
- Verify format selector string
- Check video availability in preferred formats
- Review quality logs for actual vs expected formats

#### 3. File Permission Errors
**Problem**: Cannot create output directories
**Solutions**:
- Check write permissions to output path
- Run with appropriate user privileges
- Verify sufficient disk space

#### 4. ffmpeg Errors
**Problem**: Audio/video processing fails
**Solutions**:
- Verify ffmpeg installation: `ffmpeg -version`
- Update ffmpeg to latest version
- Check system PATH includes ffmpeg

### Debug Mode
Enable debug logging:
```bash
python main.py video-list.txt --debug
```

### Log Files
Check these files for detailed error information:
- `download_log.txt`: Download status and errors
- `quality_report.txt`: Quality validation results
- `progress.json`: Structured progress data

## Contributing

### Contributing Guidelines

#### 1. Code of Conduct
- Be respectful and inclusive
- Provide constructive feedback
- Follow project conventions

#### 2. Pull Request Process
1. Fork the repository
2. Create feature branch
3. Implement changes with tests
4. Update documentation
5. Submit pull request with clear description

#### 3. Bug Reports
Use the issue tracker with:
- Clear description of the issue
- Steps to reproduce
- Expected vs actual behavior
- System information

#### 4. Feature Requests
Submit feature requests with:
- Problem description
- Proposed solution
- Use case examples
- Implementation suggestions (optional)

### Development Standards

#### Code Quality
- Maintain test coverage above 80%
- Follow PEP 8 style guidelines
- Use meaningful variable and function names
- Add type hints where appropriate

#### Documentation
- Update README.md for user-facing changes
- Update DOC.md for architectural changes
- Update REF.md for API changes
- Include docstrings for all public functions

#### Testing
- Write unit tests for new functionality
- Include integration tests for critical paths
- Test error handling scenarios
- Verify backward compatibility

## Version History

### v1.0.0 (Current)
- Initial YouTube batch download implementation
- Intelligent format selection with 5-tier hierarchy
- Comprehensive error handling and retry logic
- Automatic documentation generation
- Modular architecture with clear separation of concerns

### Future Roadmap
- [ ] Parallel download support
- [ ] Playlist download capabilities
- [ ] GUI interface option
- [ ] Cloud storage integration
- [ ] Advanced quality controls
- [ ] Real-time download monitoring dashboard

---

*This documentation is maintained alongside the codebase. For the most up-to-date information, always check the latest version in the repository.*