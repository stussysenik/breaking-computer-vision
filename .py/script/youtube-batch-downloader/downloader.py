"""
YouTube Downloader Module

Handles the core yt-dlp download logic with intelligent format selection,
retry logic, and error handling.
"""

import yt_dlp
import time
import os
from pathlib import Path


class YouTubeDownloader:
    """Core YouTube downloader with intelligent format selection."""

    def __init__(self):
        """Initialize the downloader with configuration."""
        self.base_path = Path("/Volumes/Kai/1. PROJECTS/computer-vision/10-26-2025/video dataset/")

        # Create base directory if it doesn't exist
        self.base_path.mkdir(parents=True, exist_ok=True)

        # Format selector with 5-tier fallback hierarchy
        self.format_selector = (
            "bv[height=1080][vcodec^=avc1][fps>=24]+ba[ext=m4a]/"  # H.264 1080p high FPS
            "bv[height=1080][fps>=24]+ba/"                          # Any codec 1080p high FPS
            "bv[height=720][vcodec^=avc1][fps>=24]+ba/"            # H.264 720p high FPS
            "bv[height>=480][fps>=24]+ba/"                         # Any codec 480p+ high FPS
            "bestvideo+bestaudio/best"                             # Best available (download-first priority)
        )

        # yt-dlp configuration
        self.ydl_opts = {
            'format': self.format_selector,
            'outtmpl': str(self.base_path / 'temp' / '%(title)s.%(ext)s'),
            'restrictfilenames': True,
            'noplaylist': True,
            'no_warnings': False,
            'ignoreerrors': False,
            'extractaudio': False,  # We want separate video and audio files
            'postprocessors': [],
            'quiet': False,
            'no_color': False,
        }

    def download(self, url, video_number):
        """
        Download a single YouTube video with intelligent format selection.
        Creates 3 files: combined video+audio, separate video, separate audio.

        Args:
            url (str): YouTube video URL
            video_number (int): Sequential number for this video

        Returns:
            dict: Download result with success status, file paths, and metadata
        """
        temp_dir = self.base_path / 'temp'
        temp_dir.mkdir(exist_ok=True)

        # Create temporary output templates for this specific download
        temp_combined_template = str(temp_dir / f'combined_{video_number}_%(title)s.%(ext)s')
        temp_video_template = str(temp_dir / f'video_{video_number}_%(title)s.%(ext)s')
        temp_audio_template = str(temp_dir / f'audio_{video_number}_%(title)s.%(ext)s')

        # Configure options for this specific download
        opts = self.ydl_opts.copy()
        opts['outtmpl'] = {
            'default': temp_combined_template,  # Combined file
            'video': temp_video_template,       # Video-only
            'audio': temp_audio_template,       # Audio-only
        }

        # Download separate video and audio, then also create combined
        opts['postprocessors'] = [{
            'key': 'FFmpegVideoConvertor',
            'preferedformat': 'mp4',
        }]

        max_retries = 3
        retry_delay = 2  # seconds, will be doubled each retry

        for attempt in range(max_retries):
            try:
                with yt_dlp.YoutubeDL(opts) as ydl:
                    # Extract info first to validate URL
                    info = ydl.extract_info(url, download=False)

                    if not info:
                        return {
                            'success': False,
                            'error': 'Could not extract video information',
                            'files': [],
                            'metadata': {}
                        }

                    # Download combined video+audio first
                    ydl.download([url])

                    # Also download separate video and audio files
                    self._download_separate_files(url, temp_dir, video_number, info)

                    # Find the downloaded files
                    downloaded_files = self._find_downloaded_files(temp_dir, video_number)

                    if not downloaded_files:
                        return {
                            'success': False,
                            'error': 'Download completed but no files found',
                            'files': [],
                            'metadata': info
                        }

                    # Extract quality information
                    quality_info = self._extract_quality_info(info)

                    return {
                        'success': True,
                        'files': downloaded_files,
                        'metadata': info,
                        'quality': quality_info,
                        'video_number': video_number
                    }

            except yt_dlp.utils.DownloadError as e:
                error_msg = str(e)

                if "Video unavailable" in error_msg or "Private video" in error_msg:
                    return {
                        'success': False,
                        'error': f'Video unavailable: {error_msg}',
                        'files': [],
                        'metadata': {}
                    }

                if attempt < max_retries - 1:
                    print(f"  Retry {attempt + 1}/{max_retries} after {retry_delay}s...")
                    time.sleep(retry_delay)
                    retry_delay *= 2  # Exponential backoff
                else:
                    return {
                        'success': False,
                        'error': f'Download failed after {max_retries} attempts: {error_msg}',
                        'files': [],
                        'metadata': {}
                    }

            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"  Unexpected error, retry {attempt + 1}/{max_retries} after {retry_delay}s...")
                    time.sleep(retry_delay)
                    retry_delay *= 2
                else:
                    return {
                        'success': False,
                        'error': f'Unexpected error: {str(e)}',
                        'files': [],
                        'metadata': {}
                    }

        return {
            'success': False,
            'error': 'Unknown error occurred',
            'files': [],
            'metadata': {}
        }

    def _download_separate_files(self, url, temp_dir, video_number, info):
        """Download separate video and audio files."""
        # Create separate download configurations
        video_opts = {
            'format': 'bv[height=1080][vcodec^=avc1][fps>=24]/bv[height=1080][fps>=24]/bv[height=720][vcodec^=avc1][fps>=24]/bv[height>=480][fps>=24]/bestvideo',
            'outtmpl': str(temp_dir / f'video_{video_number}_%(title)s.%(ext)s'),
            'writethumbnail': False,
            'restrictfilenames': True,
            'noplaylist': True,
            'quiet': False,
        }

        audio_opts = {
            'format': 'ba[ext=m4a]/bestaudio',
            'outtmpl': str(temp_dir / f'audio_{video_number}_%(title)s.%(ext)s'),
            'writethumbnail': False,
            'restrictfilenames': True,
            'noplaylist': True,
            'quiet': False,
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '0',  # Highest quality
            }],
            'audioformat': 'mp3',  # Fallback format
        }

        # Download video-only
        try:
            with yt_dlp.YoutubeDL(video_opts) as ydl:
                ydl.download([url])
        except Exception as e:
            print(f"Warning: Could not download video-only file: {e}")

        # Download audio-only
        try:
            with yt_dlp.YoutubeDL(audio_opts) as ydl:
                ydl.download([url])
        except Exception as e:
            print(f"Warning: Could not download audio-only file: {e}")

    def _find_downloaded_files(self, temp_dir, video_number):
        """Find the downloaded files in temp directory (combined, video-only, audio-only)."""
        files = {'combined': None, 'video': None, 'audio': None}

        # Look for files with our video_number prefix
        for file_path in temp_dir.iterdir():
            if file_path.is_file():
                if file_path.name.startswith(f'combined_{video_number}_'):
                    files['combined'] = str(file_path)
                elif file_path.name.startswith(f'video_{video_number}_'):
                    files['video'] = str(file_path)
                elif file_path.name.startswith(f'audio_{video_number}_'):
                    files['audio'] = str(file_path)

        return files

    def _extract_quality_info(self, info):
        """Extract quality information from video metadata."""
        quality_info = {
            'title': info.get('title', 'Unknown'),
            'duration': info.get('duration', 0),
            'uploader': info.get('uploader', 'Unknown'),
            'upload_date': info.get('upload_date', 'Unknown'),
        }

        # Extract format information
        if 'formats' in info and info['formats']:
            # Find the selected format
            selected_format = None
            for fmt in info['formats']:
                if fmt.get('vcodec') != 'none' and fmt.get('acodec') == 'none':
                    # Video-only format
                    if not selected_format or fmt.get('height', 0) > selected_format.get('height', 0):
                        selected_format = fmt

            if selected_format:
                quality_info.update({
                    'resolution': f"{selected_format.get('height', 'unknown')}p",
                    'fps': selected_format.get('fps', 'unknown'),
                    'codec': selected_format.get('vcodec', 'unknown'),
                    'filesize': selected_format.get('filesize', 0),
                    'ext': selected_format.get('ext', 'unknown')
                })
            else:
                quality_info.update({
                    'resolution': 'unknown',
                    'fps': 'unknown',
                    'codec': 'unknown',
                    'filesize': 0,
                    'ext': 'unknown'
                })
        else:
            # Fallback to basic info
            quality_info.update({
                'resolution': f"{info.get('height', 'unknown')}p",
                'fps': info.get('fps', 'unknown'),
                'codec': info.get('vcodec', 'unknown'),
                'filesize': info.get('filesize', 0),
                'ext': info.get('ext', 'unknown')
            })

        return quality_info

    def cleanup_temp_files(self, video_number):
        """Clean up temporary files for a specific video number."""
        temp_dir = self.base_path / 'temp'

        for file_path in temp_dir.iterdir():
            if file_path.is_file() and (
                file_path.name.startswith(f'combined_{video_number}_') or
                file_path.name.startswith(f'video_{video_number}_') or
                file_path.name.startswith(f'audio_{video_number}_')
            ):
                try:
                    file_path.unlink()
                    print(f"  Cleaned up temp file: {file_path.name}")
                except Exception as e:
                    print(f"Warning: Could not delete temporary file {file_path}: {e}")

    def cleanup_all_temp_files(self):
        """Clean up all temporary files and temp directory."""
        temp_dir = self.base_path / 'temp'

        if temp_dir.exists():
            try:
                import shutil
                shutil.rmtree(temp_dir)
                print(f"Cleaned up temp directory: {temp_dir}")
            except Exception as e:
                print(f"Warning: Could not delete temp directory {temp_dir}: {e}")