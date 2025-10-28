"""
Quality Validator Module

Handles post-download quality validation, file integrity checks,
and quality metrics reporting.
"""

import os
import subprocess
import json
from pathlib import Path


class QualityValidator:
    """Validates downloaded video and audio quality and integrity."""

    def __init__(self):
        """Initialize the quality validator."""
        self.ffmpeg_path = self._find_ffmpeg()

    def _find_ffmpeg(self):
        """Find the ffmpeg executable."""
        try:
            # Try to find ffmpeg in PATH
            result = subprocess.run(['which', 'ffmpeg'],
                                  capture_output=True, text=True)
            if result.returncode == 0:
                return result.stdout.strip()
        except:
            pass

        # Try common locations
        common_paths = [
            '/usr/bin/ffmpeg',
            '/usr/local/bin/ffmpeg',
            '/opt/homebrew/bin/ffmpeg'
        ]

        for path in common_paths:
            if os.path.exists(path):
                return path

        return None

    def validate(self, files):
        """
        Validate downloaded files and extract quality information.

        Args:
            files (dict): Dictionary with 'video' and 'audio' file paths

        Returns:
            dict: Validation results with quality metrics and integrity status
        """
        validation_result = {
            'success': False,
            'video': {
                'exists': False,
                'readable': False,
                'size': 0,
                'duration': 0,
                'resolution': None,
                'fps': None,
                'codec': None,
                'bitrate': None,
                'integrity': False
            },
            'audio': {
                'exists': False,
                'readable': False,
                'size': 0,
                'duration': 0,
                'codec': None,
                'bitrate': None,
                'sample_rate': None,
                'integrity': False
            },
            'errors': []
        }

        # Validate video file
        if files.get('video'):
            video_result = self._validate_video_file(files['video'])
            validation_result['video'].update(video_result)

        # Validate audio file
        if files.get('audio'):
            audio_result = self._validate_audio_file(files['audio'])
            validation_result['audio'].update(audio_result)

        # Overall success if at least one file is valid
        validation_result['success'] = (
            validation_result['video']['integrity'] or
            validation_result['audio']['integrity']
        )

        return validation_result

    def _validate_video_file(self, video_path):
        """Validate a single video file and extract quality metrics."""
        path = Path(video_path)

        result = {
            'exists': path.exists(),
            'readable': False,
            'size': 0,
            'duration': 0,
            'resolution': None,
            'fps': None,
            'codec': None,
            'bitrate': None,
            'integrity': False
        }

        if not result['exists']:
            return result

        # Check file size
        try:
            result['size'] = path.stat().st_size
        except Exception as e:
            result['errors'] = f"Cannot get file size: {e}"
            return result

        # Check if file is readable (not corrupted)
        if not self._is_readable_file(path):
            return result

        result['readable'] = True

        # Extract video metadata using ffprobe
        if self.ffmpeg_path:
            metadata = self._extract_video_metadata(path)
            if metadata:
                result.update(metadata)
                result['integrity'] = True

        return result

    def _validate_audio_file(self, audio_path):
        """Validate a single audio file and extract quality metrics."""
        path = Path(audio_path)

        result = {
            'exists': path.exists(),
            'readable': False,
            'size': 0,
            'duration': 0,
            'codec': None,
            'bitrate': None,
            'sample_rate': None,
            'integrity': False
        }

        if not result['exists']:
            return result

        # Check file size
        try:
            result['size'] = path.stat().st_size
        except Exception as e:
            result['errors'] = f"Cannot get file size: {e}"
            return result

        # Check if file is readable (not corrupted)
        if not self._is_readable_file(path):
            return result

        result['readable'] = True

        # Extract audio metadata using ffprobe
        if self.ffmpeg_path:
            metadata = self._extract_audio_metadata(path)
            if metadata:
                result.update(metadata)
                result['integrity'] = True

        return result

    def _is_readable_file(self, file_path):
        """Check if a media file is readable and not corrupted."""
        try:
            # Simple read test - try to open and read first few bytes
            with open(file_path, 'rb') as f:
                f.read(1024)  # Read first 1KB
            return True
        except Exception:
            return False

    def _extract_video_metadata(self, video_path):
        """Extract video metadata using ffprobe."""
        if not self.ffmpeg_path:
            return None

        try:
            ffprobe_path = self.ffmpeg_path.replace('ffmpeg', 'ffprobe')

            cmd = [
                ffprobe_path,
                '-v', 'quiet',
                '-print_format', 'json',
                '-show_format',
                '-show_streams',
                str(video_path)
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)

            if result.returncode != 0:
                return None

            data = json.loads(result.stdout)

            # Extract video stream information
            video_stream = None
            for stream in data.get('streams', []):
                if stream.get('codec_type') == 'video':
                    video_stream = stream
                    break

            if not video_stream:
                return None

            # Extract relevant information
            metadata = {
                'duration': float(video_stream.get('duration', 0)),
                'codec': video_stream.get('codec_name', 'unknown'),
                'bitrate': int(video_stream.get('bit_rate', 0)) if video_stream.get('bit_rate') else None
            }

            # Extract resolution
            width = video_stream.get('width')
            height = video_stream.get('height')
            if width and height:
                metadata['resolution'] = f"{height}p"

            # Extract FPS
            r_frame_rate = video_stream.get('r_frame_rate', '0/1')
            if '/' in r_frame_rate:
                try:
                    num, den = map(int, r_frame_rate.split('/'))
                    metadata['fps'] = round(num / den, 2)
                except:
                    metadata['fps'] = None
            else:
                metadata['fps'] = float(r_frame_rate) if r_frame_rate else None

            return metadata

        except Exception as e:
            print(f"Warning: Could not extract video metadata: {e}")
            return None

    def _extract_audio_metadata(self, audio_path):
        """Extract audio metadata using ffprobe."""
        if not self.ffmpeg_path:
            return None

        try:
            ffprobe_path = self.ffmpeg_path.replace('ffmpeg', 'ffprobe')

            cmd = [
                ffprobe_path,
                '-v', 'quiet',
                '-print_format', 'json',
                '-show_format',
                '-show_streams',
                str(audio_path)
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)

            if result.returncode != 0:
                return None

            data = json.loads(result.stdout)

            # Extract audio stream information
            audio_stream = None
            for stream in data.get('streams', []):
                if stream.get('codec_type') == 'audio':
                    audio_stream = stream
                    break

            if not audio_stream:
                return None

            # Extract relevant information
            metadata = {
                'duration': float(audio_stream.get('duration', 0)),
                'codec': audio_stream.get('codec_name', 'unknown'),
                'bitrate': int(audio_stream.get('bit_rate', 0)) if audio_stream.get('bit_rate') else None,
                'sample_rate': int(audio_stream.get('sample_rate', 0)) if audio_stream.get('sample_rate') else None
            }

            return metadata

        except Exception as e:
            print(f"Warning: Could not extract audio metadata: {e}")
            return None

    def generate_quality_report(self, validation_results, video_number):
        """Generate a human-readable quality report for a video."""
        report = f"Quality Report - Video {video_number}\n"
        report += "=" * 40 + "\n\n"

        # Video section
        if validation_results['video']['exists']:
            report += "VIDEO FILE:\n"
            report += f"  Status: {'✓ Valid' if validation_results['video']['integrity'] else '✗ Invalid'}\n"
            report += f"  Resolution: {validation_results['video']['resolution'] or 'Unknown'}\n"
            report += f"  FPS: {validation_results['video']['fps'] or 'Unknown'}\n"
            report += f"  Codec: {validation_results['video']['codec'] or 'Unknown'}\n"
            report += f"  Duration: {validation_results['video']['duration']:.2f}s\n"
            report += f"  File Size: {validation_results['video']['size'] / (1024*1024):.2f} MB\n"
            if validation_results['video']['bitrate']:
                report += f"  Bitrate: {validation_results['video']['bitrate']} bps\n"
        else:
            report += "VIDEO FILE: Not present\n"

        report += "\n"

        # Audio section
        if validation_results['audio']['exists']:
            report += "AUDIO FILE:\n"
            report += f"  Status: {'✓ Valid' if validation_results['audio']['integrity'] else '✗ Invalid'}\n"
            report += f"  Codec: {validation_results['audio']['codec'] or 'Unknown'}\n"
            report += f"  Duration: {validation_results['audio']['duration']:.2f}s\n"
            report += f"  File Size: {validation_results['audio']['size'] / (1024*1024):.2f} MB\n"
            if validation_results['audio']['bitrate']:
                report += f"  Bitrate: {validation_results['audio']['bitrate']} bps\n"
            if validation_results['audio']['sample_rate']:
                report += f"  Sample Rate: {validation_results['audio']['sample_rate']} Hz\n"
        else:
            report += "AUDIO FILE: Not present\n"

        # Overall assessment
        report += "\nOVERALL ASSESSMENT:\n"
        if validation_results['success']:
            report += "  ✓ Files downloaded and validated successfully\n"

            # Quality assessment
            video_res = validation_results['video']['resolution']
            video_fps = validation_results['video']['fps']

            if video_res and video_fps:
                if video_res == '1080p' and video_fps >= 24:
                    report += "  ✓ High quality: 1080p @ high FPS\n"
                elif video_res == '720p' and video_fps >= 24:
                    report += "  ✓ Good quality: 720p @ high FPS\n"
                elif video_res and int(video_res.replace('p', '')) >= 480:
                    report += f"  ✓ Acceptable quality: {video_res} @ {video_fps}fps\n"
                else:
                    report += f"  ⚠ Lower quality: {video_res} @ {video_fps}fps\n"
        else:
            report += "  ✗ Validation failed - files may be corrupted\n"

        if validation_results.get('errors'):
            report += "\nERRORS:\n"
            for error in validation_results['errors']:
                report += f"  - {error}\n"

        return report