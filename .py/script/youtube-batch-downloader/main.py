#!/usr/bin/env python3
"""
YouTube Batch Downloader - Main Entry Point

A command-line tool for batch downloading YouTube videos with intelligent format selection,
organized file structure, and comprehensive quality validation.

Usage:
    python main.py video-list.txt
"""

import argparse
import sys
import os
from pathlib import Path

from downloader import YouTubeDownloader
from organizer import FileOrganizer
from logger import BatchLogger
from validator import QualityValidator


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Batch download YouTube videos with intelligent format selection",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python main.py video-list.txt
    python main.py /path/to/video-list.txt

The video-list.txt file should contain one YouTube URL per line.
        """
    )

    parser.add_argument(
        'video_list',
        help='Path to text file containing YouTube URLs (one per line)'
    )

    return parser.parse_args()


def validate_video_list_file(file_path):
    """Validate that the video list file exists and is readable."""
    path = Path(file_path)

    if not path.exists():
        print(f"Error: File '{file_path}' does not exist.")
        return False

    if not path.is_file():
        print(f"Error: '{file_path}' is not a file.")
        return False

    if not os.access(file_path, os.R_OK):
        print(f"Error: Cannot read file '{file_path}'. Check permissions.")
        return False

    return True


def load_video_urls(file_path):
    """Load YouTube URLs from the specified file."""
    urls = []

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if line and not line.startswith('#'):  # Skip empty lines and comments
                    urls.append(line)
    except Exception as e:
        print(f"Error reading file '{file_path}': {e}")
        return []

    return urls


def main():
    """Main entry point for the YouTube batch downloader."""
    try:
        args = parse_arguments()

        # Validate input file
        if not validate_video_list_file(args.video_list):
            sys.exit(1)

        # Load video URLs
        urls = load_video_urls(args.video_list)

        if not urls:
            print("Error: No valid YouTube URLs found in the file.")
            sys.exit(1)

        print(f"Found {len(urls)} YouTube URLs to process.")

        # Initialize components
        downloader = YouTubeDownloader()
        organizer = FileOrganizer()
        logger = BatchLogger()
        validator = QualityValidator()

        # Process downloads
        success_count = 0
        total_count = len(urls)

        for i, url in enumerate(urls, 1):
            print(f"\n[{i}/{total_count}] Processing: {url}")

            try:
                # Download video and audio
                result = downloader.download(url, i)

                if result['success']:
                    # Organize files with YouTube title (auto-detect next folder number)
                    video_title = result['quality'].get('title', f'Video_{i}')
                    organization_result = organizer.organize(result['files'], None, video_title)
                    actual_video_number = organization_result['video_number']

                    # Validate quality
                    validation_result = validator.validate(result['files'])

                    # Log success with actual video number
                    logger.log_success(url, actual_video_number, result, result['quality'])

                    # Extract quality info for display
                    quality = result['quality']
                    print(f"✓ Success: {quality.get('resolution', 'unknown')} @ {quality.get('fps', 'unknown')}fps ({quality.get('codec', 'unknown')})")
                    print(f"  Title: {video_title[:60]}{'...' if len(video_title) > 60 else ''}")
                    print(f"  Saved in: video{actual_video_number}/")
                    success_count += 1

                    # Clean up temp files for this video
                    downloader.cleanup_temp_files(actual_video_number)
                else:
                    # Log failure
                    logger.log_failure(url, i, result['error'])
                    print(f"✗ Failed: {result['error']}")

            except Exception as e:
                logger.log_failure(url, i, str(e))
                print(f"✗ Error: {e}")

        # Generate final reports
        logger.generate_reports()

        # Clean up any remaining temp files
        downloader.cleanup_all_temp_files()

        # Print summary
        print(f"\n{'='*50}")
        print(f"BATCH COMPLETION SUMMARY")
        print(f"{'='*50}")
        print(f"Total URLs: {total_count}")
        print(f"Successful: {success_count}")
        print(f"Failed: {total_count - success_count}")
        print(f"Success Rate: {(success_count/total_count)*100:.1f}%")

        if success_count > 0:
            print(f"\nDownloaded files organized in: {organizer.base_path}")
            print(f"Comprehensive summary generated: DOWNLOAD_SUMMARY.md (with URLs and file details)")

        sys.exit(0 if success_count > 0 else 1)

    except KeyboardInterrupt:
        print("\n\nDownload interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()