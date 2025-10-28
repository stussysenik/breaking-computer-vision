"""
Logger Module

Handles comprehensive logging, documentation generation, and progress tracking
for the YouTube batch download process.
"""

import json
import datetime
from pathlib import Path


class BatchLogger:
    """Comprehensive logging and documentation generator."""

    def __init__(self):
        """Initialize the batch logger."""
        self.base_path = Path("/Volumes/Kai/1. PROJECTS/computer-vision/10-26-2025/video dataset/")
        self.base_path.mkdir(parents=True, exist_ok=True)

        # Initialize logging data
        self.session_start = datetime.datetime.now()
        self.session_id = self.session_start.strftime("%Y%m%d_%H%M%S")

        # Tracking data
        self.download_results = []
        self.successful_downloads = []
        self.failed_downloads = []
        self.quality_metrics = []

    def log_success(self, url, video_number, download_result, quality_info):
        """Log a successful download."""
        success_entry = {
            'timestamp': datetime.datetime.now().isoformat(),
            'video_number': video_number,
            'url': url,
            'status': 'success',
            'download_result': download_result,
            'quality_info': quality_info
        }

        self.download_results.append(success_entry)
        self.successful_downloads.append(success_entry)

        # Extract quality metrics
        if quality_info:
            quality_entry = {
                'video_number': video_number,
                'url': url,
                'timestamp': datetime.datetime.now().isoformat(),
                'resolution': quality_info.get('resolution', 'unknown'),
                'fps': quality_info.get('fps', 'unknown'),
                'codec': quality_info.get('codec', 'unknown'),
                'duration': quality_info.get('duration', 0),
                'title': quality_info.get('title', 'unknown'),
                'uploader': quality_info.get('uploader', 'unknown')
            }
            self.quality_metrics.append(quality_entry)

    def log_failure(self, url, video_number, error_message):
        """Log a failed download."""
        failure_entry = {
            'timestamp': datetime.datetime.now().isoformat(),
            'video_number': video_number,
            'url': url,
            'status': 'failed',
            'error': error_message
        }

        self.download_results.append(failure_entry)
        self.failed_downloads.append(failure_entry)

    def generate_reports(self):
        """Generate comprehensive download summary with URLs."""
        self._generate_comprehensive_summary()

    def _generate_usage_md(self):
        """Generate comprehensive USAGE.md documentation."""
        usage_content = f"""# YouTube Batch Downloader - Usage Guide

Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Overview

This YouTube Batch Downloader provides automated downloading with intelligent format selection,
organized file structure, and comprehensive quality validation.

## Installation

1. **Install Python Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Install FFmpeg** (required for quality validation):
   ```bash
   # On macOS with Homebrew:
   brew install ffmpeg

   # On Ubuntu/Debian:
   sudo apt-get install ffmpeg

   # On Windows:
   # Download from https://ffmpeg.org/download.html
   ```

3. **Verify Installation:**
   ```bash
   python main.py --help
   ```

## Usage

### Basic Usage
```bash
python main.py video-list.txt
```

### Command Line Arguments
- `video-list.txt`: Text file containing YouTube URLs (one per line)

### Video List Format
Create a text file with one YouTube URL per line:
```
https://www.youtube.com/watch?v=dQw4w9WgXcQ
https://youtu.be/abc123def456
https://www.youtube.com/watch?v=xyz789uvw012
```

Comments (lines starting with #) and empty lines are ignored.

## Format Selection

The downloader uses intelligent format selection with this priority order:

1. **Primary**: H.264/avc1 codec at 1920x1080 with ≥24 FPS
2. **Secondary**: Any codec at 1920x1080 with ≥24 FPS
3. **Tertiary**: H.264/avc1 codec at 1280x720 with ≥24 FPS
4. **Quaternary**: Any codec at ≥854x480 with ≥24 FPS
5. **Fallback**: Best available quality (download-first priority)

## File Organization

Downloaded files are organized in this structure:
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

Each video gets its own numbered folder with separate video and audio files.

## Features

### Real-time Progress
- Visual progress tracking: "[1/60] Processing: URL"
- Success/failure indicators with quality information
- Final batch completion summary

### Quality Validation
- Automatic validation of downloaded files
- Quality metrics reporting (resolution, FPS, codec)
- File integrity checks

### Error Handling
- Retry logic with exponential backoff (up to 3 attempts)
- Graceful handling of unavailable videos
- Network timeout protection

### Documentation
- Automatic generation of usage guides and reports
- Download logs with timestamps
- Quality analysis reports

## Session Statistics

**Current Session:** {self.session_id}
**Start Time:** {self.session_start.strftime('%Y-%m-%d %H:%M:%S')}

**Downloads:**
- Total URLs Processed: {len(self.download_results)}
- Successful: {len(self.successful_downloads)}
- Failed: {len(self.failed_downloads)}
- Success Rate: {(len(self.successful_downloads)/len(self.download_results)*100):.1f}%

## Troubleshooting

### Common Issues

1. **"Video unavailable" errors**
   - Video may be private, deleted, or region-restricted
   - Check if URL is correct and video is publicly accessible

2. **FFmpeg not found**
   - Install FFmpeg and ensure it's in your system PATH
   - Verify installation with `ffmpeg -version`

3. **Permission denied errors**
   - Check write permissions to the target directory
   - Ensure the target drive is mounted and accessible

4. **Network timeout issues**
   - Check internet connection
   - Some videos may require multiple retries

### Quality Variations

The downloader prioritizes download completion over exact format specifications.
If preferred formats aren't available, it will automatically fall back to the best
available quality to ensure successful downloads.

## Support

For issues and questions:
1. Check the generated logs and reports
2. Verify all dependencies are installed
3. Ensure target directory is accessible
4. Check video URLs are valid and accessible
"""

        usage_file = self.base_path / "USAGE.md"
        with open(usage_file, 'w', encoding='utf-8') as f:
            f.write(usage_content)

    def _generate_download_log(self):
        """Generate detailed download log."""
        log_content = f"""# YouTube Batch Download Log
Session: {self.session_id}
Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Summary
Total URLs: {len(self.download_results)}
Successful: {len(self.successful_downloads)}
Failed: {len(self.failed_downloads)}
Success Rate: {(len(self.successful_downloads)/len(self.download_results)*100):.1f}%

## Detailed Results

"""

        for result in self.download_results:
            timestamp = result['timestamp'][:19]  # Remove microseconds
            video_number = result['video_number']
            url = result['url']
            status = result['status'].upper()

            if status == 'SUCCESS':
                quality = result.get('quality_info', {})
                resolution = quality.get('resolution', 'unknown')
                fps = quality.get('fps', 'unknown')
                codec = quality.get('codec', 'unknown')
                title = quality.get('title', 'unknown')

                log_content += f"[{timestamp}] SUCCESS - Video {video_number}\n"
                log_content += f"  URL: {url}\n"
                log_content += f"  Title: {title}\n"
                log_content += f"  Quality: {resolution} @ {fps}fps ({codec})\n"
                log_content += f"  Folder: video{video_number}/\n\n"
            else:
                error = result.get('error', 'Unknown error')
                log_content += f"[{timestamp}] FAILED - Video {video_number}\n"
                log_content += f"  URL: {url}\n"
                log_content += f"  Error: {error}\n\n"

        log_file = self.base_path / "download_log.txt"
        with open(log_file, 'w', encoding='utf-8') as f:
            f.write(log_content)

    def _generate_quality_report(self):
        """Generate quality analysis report."""
        report_content = f"""# YouTube Download Quality Report
Session: {self.session_id}
Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Quality Distribution

"""

        if self.quality_metrics:
            # Analyze quality metrics
            resolutions = {}
            codecs = {}
            fps_ranges = {'<24': 0, '24-30': 0, '30-60': 0, '>60': 0}

            for metric in self.quality_metrics:
                # Resolution distribution
                res = metric.get('resolution', 'unknown')
                resolutions[res] = resolutions.get(res, 0) + 1

                # Codec distribution
                codec = metric.get('codec', 'unknown')
                codecs[codec] = codecs.get(codec, 0) + 1

                # FPS distribution
                fps = metric.get('fps', 0)
                if isinstance(fps, (int, float)):
                    if fps < 24:
                        fps_ranges['<24'] += 1
                    elif 24 <= fps < 30:
                        fps_ranges['24-30'] += 1
                    elif 30 <= fps < 60:
                        fps_ranges['30-60'] += 1
                    else:
                        fps_ranges['>60'] += 1

            report_content += "### Resolution Distribution\n"
            for res, count in sorted(resolutions.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / len(self.quality_metrics)) * 100
                report_content += f"- {res}: {count} videos ({percentage:.1f}%)\n"

            report_content += "\n### Codec Distribution\n"
            for codec, count in sorted(codecs.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / len(self.quality_metrics)) * 100
                report_content += f"- {codec}: {count} videos ({percentage:.1f}%)\n"

            report_content += "\n### FPS Distribution\n"
            for range_name, count in fps_ranges.items():
                if count > 0:
                    percentage = (count / len(self.quality_metrics)) * 100
                    report_content += f"- {range_name} FPS: {count} videos ({percentage:.1f}%)\n"

            report_content += "\n## Individual Video Quality\n\n"
            for metric in self.quality_metrics:
                video_number = metric['video_number']
                title = metric.get('title', 'Unknown')[:60]  # Truncate long titles
                if len(title) == 60:
                    title += "..."
                resolution = metric.get('resolution', 'unknown')
                fps = metric.get('fps', 'unknown')
                codec = metric.get('codec', 'unknown')

                report_content += f"**Video {video_number}:** {title}\n"
                report_content += f"- Quality: {resolution} @ {fps}fps ({codec})\n"
                report_content += f"- URL: {metric['url']}\n\n"
        else:
            report_content += "No successful downloads to analyze.\n"

        quality_file = self.base_path / "quality_report.txt"
        with open(quality_file, 'w', encoding='utf-8') as f:
            f.write(report_content)

    def _generate_progress_json(self):
        """Generate structured JSON progress data."""
        session_end = datetime.datetime.now()
        session_duration = (session_end - self.session_start).total_seconds()

        progress_data = {
            'session_info': {
                'session_id': self.session_id,
                'start_time': self.session_start.isoformat(),
                'end_time': session_end.isoformat(),
                'duration_seconds': session_duration
            },
            'statistics': {
                'total_urls': len(self.download_results),
                'successful_downloads': len(self.successful_downloads),
                'failed_downloads': len(self.failed_downloads),
                'success_rate': len(self.successful_downloads) / len(self.download_results) if self.download_results else 0
            },
            'downloads': self.download_results,
            'quality_metrics': self.quality_metrics,
            'failed_urls': [entry['url'] for entry in self.failed_downloads],
            'successful_urls': [entry['url'] for entry in self.successful_downloads]
        }

        progress_file = self.base_path / "progress.json"
        with open(progress_file, 'w', encoding='utf-8') as f:
            json.dump(progress_data, f, indent=2, ensure_ascii=False)

    def _generate_comprehensive_summary(self):
        """Generate single comprehensive download summary with all information and URLs."""
        session_end = datetime.datetime.now()
        session_duration = session_end - self.session_start

        # Calculate quality statistics
        resolution_counts = {}
        codec_counts = {}
        if self.quality_metrics:
            for metric in self.quality_metrics:
                res = metric.get('resolution', 'unknown')
                codec = metric.get('codec', 'unknown')
                resolution_counts[res] = resolution_counts.get(res, 0) + 1
                codec_counts[codec] = codec_counts.get(codec, 0) + 1

        summary_content = f"""# YouTube Batch Download Summary

**Session ID:** {self.session_id}
**Generated:** {session_end.strftime('%Y-%m-%d %H:%M:%S')}
**Duration:** {session_duration}

## Quick Stats

| Metric | Count | Percentage |
|--------|-------|------------|
| Total URLs Processed | {len(self.download_results)} | 100% |
| Successful Downloads | {len(self.successful_downloads)} | {(len(self.successful_downloads)/len(self.download_results)*100):.1f}% |
| Failed Downloads | {len(self.failed_downloads)} | {(len(self.failed_downloads)/len(self.download_results)*100):.1f}% |

## Download Results

"""

        for result in self.download_results:
            video_number = result['video_number']
            status = "✅ SUCCESS" if result['status'] == 'success' else "❌ FAILED"

            if result['status'] == 'success':
                quality = result.get('quality_info', {})
                title = quality.get('title', 'Unknown')
                url = result['url']
                resolution = quality.get('resolution', 'N/A')
                fps = quality.get('fps', 'N/A')
                codec = quality.get('codec', 'N/A')
                duration = f"{quality.get('duration', 0):.0f}s" if quality.get('duration') else "N/A"

                summary_content += f"""### {status} - Video {video_number}

**Title:** {title}

**Original URL:** {url}

**Quality:** {resolution} @ {fps}fps ({codec})
**Duration:** {duration}

**Files Location:** video{video_number}/
- `video{video_number}/[title].mp4` (combined video+audio)
- `video{video_number}/[title]_video.mp4` (video-only)
- `video{video_number}/[title]_audio.mp3` (audio-only, highest quality)

---

"""
            else:
                url = result['url']
                error = result.get('error', 'Unknown error')

                summary_content += f"""### {status} - Video {video_number}

**URL:** {url}

**Error:** {error}

---

"""

        # Quality analysis
        if self.quality_metrics:
            summary_content += """## Quality Analysis

**Resolution Distribution:**
"""
            for res, count in sorted(resolution_counts.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / len(self.quality_metrics)) * 100
                summary_content += f"- {res}: {count} videos ({percentage:.1f}%)\n"

            summary_content += "\n**Codec Distribution:**\n"
            for codec, count in sorted(codec_counts.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / len(self.quality_metrics)) * 100
                summary_content += f"- {codec}: {count} videos ({percentage:.1f}%)\n\n"

        # File organization info
        summary_content += """## File Organization

All files are organized in the base directory:
```
/Volumes/Kai/1. PROJECTS/computer-vision/10-26-2025/video dataset/
├── video1/
│   ├── [Video Title].mp4          (combined video+audio)
│   ├── [Video Title]_video.mp4    (video-only)
│   └── [Video Title]_audio.mp3    (audio-only, highest quality)
├── video2/
│   └── ...
└── DOWNLOAD_SUMMARY.md            (this file)
```

**Note:** Files retain their original YouTube titles (sanitized for filesystem compatibility).

---

*Generated by YouTube Batch Downloader*
"""

        summary_file = self.base_path / "DOWNLOAD_SUMMARY.md"
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write(summary_content)