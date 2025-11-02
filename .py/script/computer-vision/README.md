# Note: I need to be on a CUDA NVIDIA 

# Computer Vision Biomechanics Pipeline

A comprehensive computer vision pipeline for analyzing human motion in breakdancing videos using 3D pose estimation, biomechanical analysis, and visualization.

## 📁 Organization

```
computer-vision/
├── __init__.py              # Package initialization and convenience imports
├── README.md                # This file
├── run_perception.py        # 3D pose extraction using MMPose
├── BodySegmentModel.py      # de Leva (1996) body segment mass model
├── PhysicsEngine.py         # Vectorized biomechanical calculations
├── CameraProjection.py      # 3D-to-2D camera projection system
├── VisualizationEngine.py   # Comprehensive visualization overlays
├── run.py                   # Main orchestration script
├── config.py                # Configuration management system
├── error_handling.py        # Error handling and recovery mechanisms
└── tests/                   # Test suite
    ├── __init__.py          # Test utilities and runner
    ├── test_pose_extraction.py  # Pose extraction tests
    └── test_physics_engine.py    # Physics engine tests
```

## 🚀 Quick Start

### 1. Installation
```bash
# Install dependencies
pip install -r requirements.txt

# Setup environment
python setup_environment.py

# Verify installation
python -c "import computer_vision; computer_vision.check_dependencies()"
```

### 2. Basic Usage

#### Pose Extraction Only
```python
from computer_vision import PoseExtractor

extractor = PoseExtractor(device="cpu")
pose_data = extractor.collate_pose_data("input.mp4", "output/")
```

#### Full Biomechanics Analysis
```python
from computer_vision import BiomechanicsPipeline

pipeline = BiomechanicsPipeline(body_mass=70.0, device="cpu")
results = pipeline.process_video(
    "input.mp4",
    "output/",
    enable_visualization=True
)
```

#### Command Line Usage
```bash
# Run complete pipeline
python run.py input.mp4 output_dir/ --mass 70.0 --device cpu

# Run with extended video processing pipeline
python ../run_pipeline.py videos/ segments/ --enable-cv --cv-device cuda
```

## 📊 Core Components

### 🔍 Pose Extraction (`run_perception.py`)
- Uses MMPose RTMW3D model for 3D human pose estimation
- Extracts 133 keypoints in COCO-WholeBody format
- Implements lazy inference with batch processing
- Saves results as NumPy arrays (.npy files)

### ⚖️ Body Segment Model (`BodySegmentModel.py`)
- Implements de Leva (1996) body segment mass distribution
- Maps 133 keypoints to anatomical body segments
- Provides mass-weighted calculations for biomechanics
- Scientifically validated parameters

### ⚡ Physics Engine (`PhysicsEngine.py`)
- Vectorized biomechanical calculations
- Center of mass, velocity, acceleration
- Kinetic energy, momentum, angular velocity
- Balance and stability metrics

### 📷 Camera Projection (`CameraProjection.py`)
- 3D-to-2D projection for uncalibrated videos
- Configurable camera parameters
- Depth estimation and visibility filtering
- Dynamic camera tracking

### 🎨 Visualization Engine (`VisualizationEngine.py`)
- Balance visualization (base of support, stability)
- Rotation dashboard (RPM gauge, body axis)
- Kinetic chain visualization (energy-based coloring)
- Momentum vectors and motion analysis

### 🎛️ Configuration (`config.py`)
- Centralized configuration management
- Environment-specific settings
- JSON-based configuration files
- Runtime parameter updates

### 🛡️ Error Handling (`error_handling.py`)
- Graceful error recovery
- Retry mechanisms with exponential backoff
- Circuit breaker pattern
- Comprehensive error categorization

## 🧪 Testing

```bash
# Run all tests
python tests/__init__.py

# Run specific test modules
python -m unittest tests.test_pose_extraction
python -m unittest tests.test_physics_engine

# Run performance benchmarks
python tests/test_physics_engine.py --benchmark
python tests/test_pose_extraction.py --performance
```

## 📈 Performance

- **Vectorized Operations**: 100x+ speedup over Python loops
- **Memory Efficient**: Optimized data types and chunked processing
- **GPU Support**: CUDA acceleration for pose estimation
- **Batch Processing**: Configurable batch sizes for optimal throughput

## 🔧 Configuration

### Environment Variables
```bash
export CV_DEVICE=cuda                    # Processing device
export CV_BATCH_SIZE=32                  # Batch size for processing
export CV_BODY_MASS=75.0                 # Subject mass in kg
export LOG_LEVEL=INFO                     # Logging level
```

### Configuration File
```python
{
  "computer_vision": {
    "device": "cpu",
    "batch_size": 16,
    "body_mass": 70.0,
    "enable_visualization": true
  },
  "video_processing": {
    "scene_threshold": 3.0,
    "audio_sample_rate": 22050
  }
}
```

## 📝 Examples

### Basic Analysis
```python
from computer_vision import create_physics_engine, create_body_segment_model

# Create components
body_model = create_body_segment_model(target_mass=70.0)
physics_engine = create_physics_engine(body_mass=70.0, sample_rate=30.0)

# Load pose data
import numpy as np
keypoints_3d = np.load("poses.npy")

# Calculate metrics
metrics = physics_engine.calculate_kinetic_metrics(keypoints_3d)
summary = physics_engine.analyze_movement_summary(keypoints_3d)
```

### Custom Visualization
```python
from computer_vision import create_camera_projection, create_visualization_engine
import cv2

# Setup projection and visualization
camera_proj = create_camera_projection(1920, 1080)
viz_engine = create_visualization_engine(camera_proj, physics_engine, 1920, 1080)

# Process video frame
frame = cv2.imread("frame.jpg")
annotated = viz_engine.draw_comprehensive_overlay(frame, 0, keypoints_3d, metrics)
```

## 🐛 Troubleshooting

### Common Issues

1. **MMPose Not Found**
   ```bash
   pip install mmpose==1.3.2 mmcv==2.0.0 mmengine==0.7.0
   ```

2. **CUDA Memory Error**
   - Reduce batch size: `--batch-size 8`
   - Use CPU: `--device cpu`

3. **Import Errors**
   - Ensure all dependencies are installed
   - Check Python path includes the computer-vision directory

4. **Video Processing Fails**
   - Verify video format is supported
   - Check file permissions
   - Ensure sufficient disk space

### Debug Mode
```bash
# Enable debug logging
export LOG_LEVEL=DEBUG

# Run with verbose output
python run.py input.mp4 output/ --verbose
```

## 📚 References

- **de Leva, P. (1996)**: Adjustments to Zatsiorsky-Seluyanov's segment inertia parameters
- **MMPose**: OpenMMLab Pose Estimation Toolbox
- **OpenCV**: Computer Vision Library
- **NumPy**: Scientific Computing Library

## 🤝 Contributing

1. Follow the existing code style
2. Add comprehensive tests for new features
3. Update documentation
4. Ensure all tests pass before submitting

## 📄 License

This project is part of the Breaking Computer Vision research initiative.