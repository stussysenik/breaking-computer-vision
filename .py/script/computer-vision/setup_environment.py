#!/usr/bin/env python3
"""
Setup script for Computer Vision Biomechanics Pipeline dependencies.
Installs required Python packages and validates system dependencies for pose estimation.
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


def check_mmpose_environment():
    """Check if MMPose environment is properly set up."""
    print("Checking MMPose environment...")
    try:
        # Test MMPose import
        import mmpose
        print(f"✅ MMPose version {mmpose.__version__} is installed")

        # Test MMPoseInferencer
        from mmpose.apis import MMPoseInferencer
        print("✅ MMPoseInferencer is available")

        # Test PyTorch
        import torch
        print(f"✅ PyTorch version {torch.__version__} is available")

        # Check CUDA availability
        if torch.cuda.is_available():
            print(f"✅ CUDA is available with {torch.cuda.device_count()} device(s)")
            print("  GPU acceleration is enabled")
        else:
            print("⚠️  CUDA is not available, will use CPU (slower processing)")

        return True

    except ImportError as e:
        print(f"❌ MMPose environment check failed: {e}")
        print("Please install MMPose dependencies:")
        print("pip install torch torchvision mmcv mmengine mmpose")
        return False


def validate_project_structure():
    """Validate and create necessary project directories."""
    print("Validating project structure...")

    current_dir = Path(__file__).parent
    required_dirs = [
        current_dir / "tests",
        current_dir.parent / "logs",
        current_dir.parent / "logs" / "computer-vision"
    ]

    for dir_path in required_dirs:
        if not dir_path.exists():
            print(f"Creating directory: {dir_path}")
            dir_path.mkdir(parents=True, exist_ok=True)
        else:
            print(f"✅ Directory exists: {dir_path}")

    return True


def test_imports():
    """Test that all core modules can be imported."""
    print("Testing module imports...")

    try:
        from run_perception import PoseExtractor
        print("✅ PoseExtractor import successful")
    except ImportError as e:
        print(f"❌ PoseExtractor import failed: {e}")
        return False

    try:
        from BodySegmentModel import BodySegmentModel
        print("✅ BodySegmentModel import successful")
    except ImportError as e:
        print(f"❌ BodySegmentModel import failed: {e}")
        return False

    try:
        from PhysicsEngine import PhysicsEngine
        print("✅ PhysicsEngine import successful")
    except ImportError as e:
        print(f"❌ PhysicsEngine import failed: {e}")
        return False

    try:
        from CameraProjection import CameraProjection
        print("✅ CameraProjection import successful")
    except ImportError as e:
        print(f"❌ CameraProjection import failed: {e}")
        return False

    try:
        from VisualizationEngine import VisualizationEngine
        print("✅ VisualizationEngine import successful")
    except ImportError as e:
        print(f"❌ VisualizationEngine import failed: {e}")
        return False

    return True


def run_basic_test():
    """Run a basic test to ensure everything is working."""
    print("Running basic functionality test...")

    try:
        # Test body segment model
        from BodySegmentModel import create_body_segment_model
        model = create_body_segment_model(target_mass=70.0)
        print(f"✅ Body segment model created with {len(model.mass_weights_vector)} keypoints")

        # Test physics engine
        from PhysicsEngine import create_physics_engine
        import numpy as np

        engine = create_physics_engine(body_mass=70.0, sample_rate=30.0)
        test_keypoints = np.random.randn(10, 133, 3) * 0.1
        test_keypoints[:, 18, 1] = 1.5  # Set head height

        com = engine.calculate_center_of_mass(test_keypoints)
        print(f"✅ Physics engine working, COM shape: {com.shape}")

        print("✅ Basic functionality test passed")
        return True

    except Exception as e:
        print(f"❌ Basic functionality test failed: {e}")
        return False


def main():
    """Main setup function."""
    print("🧬 Computer Vision Biomechanics Pipeline Setup")
    print("=" * 50)

    # Check Python version
    if not check_python_version():
        sys.exit(1)

    # Check ffmpeg
    if not check_ffmpeg():
        print("⚠️  ffmpeg is required for video processing but is not installed")
        print("Some features may not work without ffmpeg")

    # Install Python packages
    if not install_python_packages():
        sys.exit(1)

    # Check MMPose environment
    if not check_mmpose_environment():
        print("\n⚠️  MMPose environment setup failed.")
        print("Computer vision features will not be available.")
        print("Please check the error messages above and install missing dependencies.")

    # Validate project structure
    if not validate_project_structure():
        sys.exit(1)

    # Test imports
    if not test_imports():
        print("❌ Module import tests failed")
        sys.exit(1)

    # Run basic test
    if not run_basic_test():
        print("❌ Basic functionality test failed")
        sys.exit(1)

    print("\n🎉 Computer Vision Pipeline setup completed successfully!")
    print("You can now run the computer vision biomechanics pipeline.")
    print("\nUsage examples:")
    print("  # Run complete biomechanics analysis")
    print("  python run.py input.mp4 output_dir/")
    print("")
    print("  # Run with GPU acceleration")
    print("  python run.py input.mp4 output_dir/ --device cuda")
    print("")
    print("  # Run tests")
    print("  python tests/__init__.py")


if __name__ == "__main__":
    main()