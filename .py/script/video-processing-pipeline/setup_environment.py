#!/usr/bin/env python3
"""
Setup script for video processing pipeline dependencies.
Installs required Python packages and validates system dependencies.
"""

import subprocess
import sys
import os
from pathlib import Path


def run_command(command, description):
    """Run a command and handle errors."""
    print(f"\n{description}...")
    try:
        result = subprocess.run(command, shell=True, check=True,
                              capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed:")
        print(f"Error: {e.stderr}")
        return False


def check_python_version():
    """Check if Python version is compatible."""
    print("Checking Python version...")
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} is not compatible")
        print("Please use Python 3.8 or higher")
        return False


def check_ffmpeg():
    """Check if ffmpeg is installed and accessible."""
    print("Checking ffmpeg installation...")
    try:
        result = subprocess.run(['ffmpeg', '-version'],
                              capture_output=True, text=True)
        print("✅ ffmpeg is installed and accessible")
        return True
    except FileNotFoundError:
        print("❌ ffmpeg is not installed or not in PATH")
        print("Please install ffmpeg:")
        print("  - macOS: brew install ffmpeg")
        print("  - Ubuntu: sudo apt install ffmpeg")
        print("  - Windows: Download from https://ffmpeg.org/download.html")
        return False


def install_python_packages():
    """Install Python packages from requirements.txt."""
    requirements_path = Path(__file__).parent / "requirements.txt"

    if not requirements_path.exists():
        print("❌ requirements.txt not found")
        return False

    return run_command(
        f'"{sys.executable}" -m pip install -r "{requirements_path}"',
        "Installing Python packages"
    )


def validate_project_structure():
    """Validate and create necessary project directories."""
    print("Validating project structure...")

    project_root = Path(__file__).parent.parent
    required_dirs = [
        project_root / "videos",
        project_root / "segments",
        project_root / ".py" / "script",
        project_root / ".py" / "logs",
        project_root / ".py" / "logs" / "audio",
        project_root / ".py" / "logs" / "video"
    ]

    for dir_path in required_dirs:
        if not dir_path.exists():
            print(f"Creating directory: {dir_path}")
            dir_path.mkdir(parents=True, exist_ok=True)
        else:
            print(f"✅ Directory exists: {dir_path}")

    return True


def main():
    """Main setup function."""
    print("🎬 Video Processing Pipeline Setup")
    print("=" * 50)

    # Check Python version
    if not check_python_version():
        sys.exit(1)

    # Check ffmpeg
    if not check_ffmpeg():
        sys.exit(1)

    # Install Python packages
    if not install_python_packages():
        sys.exit(1)

    # Validate project structure
    if not validate_project_structure():
        sys.exit(1)

    print("\n🎉 Setup completed successfully!")
    print("You can now run the video processing pipeline.")
    print("Usage: python .py/script/run_pipeline.py")


if __name__ == "__main__":
    main()