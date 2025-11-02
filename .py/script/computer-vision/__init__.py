"""
Computer Vision Biomechanics Pipeline

This package provides comprehensive computer vision capabilities for analyzing
human motion in breakdancing videos, including 3D pose estimation,
biomechanical analysis, and visualization.

Main Components:
- PoseExtractor: 3D pose estimation using MMPose
- BodySegmentModel: de Leva (1996) body segment mass model
- PhysicsEngine: Vectorized biomechanical calculations
- CameraProjection: 3D-to-2D projection system
- VisualizationEngine: Comprehensive visualization overlays
"""

from .run_perception import PoseExtractor
from .BodySegmentModel import BodySegmentModel, create_body_segment_model
from .PhysicsEngine import PhysicsEngine, create_physics_engine
from .CameraProjection import CameraProjection, create_camera_projection
from .VisualizationEngine import VisualizationEngine, create_visualization_engine
from .run import BiomechanicsPipeline
from .config import ConfigManager, PipelineConfig, VideoProcessingConfig, ComputerVisionConfig
from .error_handling import ErrorHandler, PipelineError, retry_on_failure

__version__ = "1.0.0"
__author__ = "Computer Vision Pipeline Team"

# Convenience imports for common use cases
__all__ = [
    # Main classes
    'PoseExtractor',
    'BodySegmentModel',
    'PhysicsEngine',
    'CameraProjection',
    'VisualizationEngine',
    'BiomechanicsPipeline',

    # Factory functions
    'create_body_segment_model',
    'create_physics_engine',
    'create_camera_projection',
    'create_visualization_engine',

    # Configuration
    'ConfigManager',
    'PipelineConfig',
    'VideoProcessingConfig',
    'ComputerVisionConfig',

    # Error handling
    'ErrorHandler',
    'PipelineError',
    'retry_on_failure',
]

# Package metadata
PACKAGE_INFO = {
    'name': 'computer-vision-biomechanics',
    'version': __version__,
    'description': 'Computer vision pipeline for biomechanical analysis of dance videos',
    'dependencies': [
        'numpy>=1.21.0',
        'opencv-python>=4.8.0',
        'torch>=2.0.0',
        'mmpose>=1.3.2',
        'scipy>=1.9.0'
    ]
}


def get_package_info():
    """Get package information."""
    return PACKAGE_INFO.copy()


def check_dependencies():
    """Check if all required dependencies are available."""
    missing_deps = []

    try:
        import numpy
    except ImportError:
        missing_deps.append('numpy')

    try:
        import cv2
    except ImportError:
        missing_deps.append('opencv-python')

    try:
        import torch
    except ImportError:
        missing_deps.append('torch')

    try:
        import mmpose
    except ImportError:
        missing_deps.append('mmpose')

    try:
        import scipy
    except ImportError:
        missing_deps.append('scipy')

    if missing_deps:
        print(f"Missing dependencies: {', '.join(missing_deps)}")
        print("Install with: pip install " + " ".join(missing_deps))
        return False

    print("All dependencies are available!")
    return True


if __name__ == "__main__":
    print(f"Computer Vision Biomechanics Pipeline v{__version__}")
    print("=" * 50)
    check_dependencies()