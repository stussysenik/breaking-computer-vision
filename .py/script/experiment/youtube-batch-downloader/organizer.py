"""
File Organizer Module

Handles file organization with sequential numbering and standardized naming.
Creates the folder structure (/video1/, /video2/, etc.) and manages file placement.
"""

import os
import shutil
from pathlib import Path


class FileOrganizer:
    """Organizes downloaded files into numbered folder structure."""

    def __init__(self):
        """Initialize the file organizer."""
        self.base_path = Path("/Volumes/Kai/1. PROJECTS/computer-vision/10-26-2025/video dataset/")

        # Ensure base directory exists
        self.base_path.mkdir(parents=True, exist_ok=True)

        # Find the next available video number
        self.next_video_number = self._find_next_video_number()

    def _find_next_video_number(self):
        """Find the next available video number by checking existing folders."""
        existing_numbers = []

        for item in self.base_path.iterdir():
            if item.is_dir() and item.name.startswith('video'):
                try:
                    number = int(item.name[5:])  # Extract number after 'video'
                    existing_numbers.append(number)
                except ValueError:
                    continue

        return max(existing_numbers, default=0) + 1

    def organize(self, files, video_number=None, video_title="Video"):
        """
        Organize downloaded files into numbered folder structure with YouTube titles.

        Args:
            files (dict): Dictionary with 'video', 'audio', and 'combined' file paths
            video_number (int, optional): Specific video number to use
            video_title (str): YouTube video title for file naming

        Returns:
            dict: Organization result with new file paths and folder info
        """
        if video_number is None:
            video_number = self.next_video_number
            self.next_video_number += 1

        # Clean filename (remove invalid characters)
        safe_title = self._sanitize_filename(video_title)

        # Create video folder
        video_folder = self.base_path / f"video{video_number}"
        video_folder.mkdir(exist_ok=True)

        # Target file paths with meaningful names
        target_combined_path = video_folder / f"{safe_title}.mp4"
        target_video_path = video_folder / f"{safe_title}_video.mp4"
        target_audio_path = video_folder / f"{safe_title}_audio.mp3"

        result = {
            'success': False,
            'video_number': video_number,
            'folder': str(video_folder),
            'combined_path': None,
            'video_path': None,
            'audio_path': None,
            'safe_title': safe_title,
            'errors': []
        }

        # Move combined file (if exists)
        if files.get('combined'):
            try:
                shutil.move(files['combined'], target_combined_path)
                result['combined_path'] = str(target_combined_path)
                print(f"  Combined video saved: {target_combined_path.name}")
            except Exception as e:
                error_msg = f"Failed to move combined file: {e}"
                result['errors'].append(error_msg)
                print(f"  Warning: {error_msg}")

        # Move separate video file
        if files.get('video'):
            try:
                shutil.move(files['video'], target_video_path)
                result['video_path'] = str(target_video_path)
                print(f"  Video-only saved: {target_video_path.name}")
            except Exception as e:
                error_msg = f"Failed to move video file: {e}"
                result['errors'].append(error_msg)
                print(f"  Warning: {error_msg}")

        # Move separate audio file
        if files.get('audio'):
            try:
                shutil.move(files['audio'], target_audio_path)
                result['audio_path'] = str(target_audio_path)
                print(f"  Audio-only saved: {target_audio_path.name}")
            except Exception as e:
                error_msg = f"Failed to move audio file: {e}"
                result['errors'].append(error_msg)
                print(f"  Warning: {error_msg}")

        # Check if organization was successful
        if result['combined_path'] or result['video_path'] or result['audio_path']:
            result['success'] = True
        else:
            result['errors'].append("No files were successfully organized")

        return result

    def _sanitize_filename(self, filename):
        """Sanitize filename for filesystem compatibility."""
        # Remove or replace invalid characters
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')

        # Remove leading/trailing spaces and dots
        filename = filename.strip(' .')

        # Limit length
        if len(filename) > 200:
            filename = filename[:200]

        # Ensure it's not empty
        if not filename:
            filename = "untitled"

        return filename

    def get_folder_info(self, video_number):
        """Get information about a specific video folder."""
        video_folder = self.base_path / f"video{video_number}"

        if not video_folder.exists():
            return None

        info = {
            'folder_path': str(video_folder),
            'video_path': None,
            'audio_path': None,
            'video_size': 0,
            'audio_size': 0,
            'total_size': 0
        }

        video_path = video_folder / "video.mp4"
        audio_path = video_folder / "audio.m4a"

        if video_path.exists():
            info['video_path'] = str(video_path)
            info['video_size'] = video_path.stat().st_size

        if audio_path.exists():
            info['audio_path'] = str(audio_path)
            info['audio_size'] = audio_path.stat().st_size

        info['total_size'] = info['video_size'] + info['audio_size']

        return info

    def list_video_folders(self):
        """List all video folders with their basic information."""
        folders = []

        for item in self.base_path.iterdir():
            if item.is_dir() and item.name.startswith('video'):
                try:
                    number = int(item.name[5:])
                    info = self.get_folder_info(number)
                    if info:
                        info['video_number'] = number
                        folders.append(info)
                except ValueError:
                    continue

        # Sort by video number
        folders.sort(key=lambda x: x['video_number'])
        return folders

    def get_statistics(self):
        """Get overall statistics about organized videos."""
        folders = self.list_video_folders()

        if not folders:
            return {
                'total_folders': 0,
                'total_videos': 0,
                'total_audios': 0,
                'total_size_bytes': 0,
                'total_size_gb': 0.0
            }

        total_videos = sum(1 for f in folders if f['video_path'])
        total_audios = sum(1 for f in folders if f['audio_path'])
        total_size = sum(f['total_size'] for f in folders)

        return {
            'total_folders': len(folders),
            'total_videos': total_videos,
            'total_audios': total_audios,
            'total_size_bytes': total_size,
            'total_size_gb': total_size / (1024 ** 3),
            'folders': folders
        }

    def validate_organization(self):
        """Validate that all video folders have the expected structure."""
        folders = self.list_video_folders()
        issues = []

        for folder_info in folders:
            video_number = folder_info['video_number']
            folder_path = Path(folder_info['folder_path'])

            # Check if folder is empty
            if not folder_info['video_path'] and not folder_info['audio_path']:
                issues.append(f"video{video_number}: Empty folder")
                continue

            # Check file naming
            expected_video = folder_path / "video.mp4"
            expected_audio = folder_path / "audio.m4a"

            if expected_video.exists():
                video_files = [f for f in folder_path.iterdir() if f.is_file() and f.suffix == '.mp4']
                if len(video_files) != 1 or video_files[0].name != "video.mp4":
                    issues.append(f"video{video_number}: Incorrect video file naming")

            if expected_audio.exists():
                audio_files = [f for f in folder_path.iterdir() if f.is_file() and f.suffix == '.m4a']
                if len(audio_files) != 1 or audio_files[0].name != "audio.m4a":
                    issues.append(f"video{video_number}: Incorrect audio file naming")

        return {
            'valid': len(issues) == 0,
            'issues': issues,
            'total_folders_checked': len(folders)
        }