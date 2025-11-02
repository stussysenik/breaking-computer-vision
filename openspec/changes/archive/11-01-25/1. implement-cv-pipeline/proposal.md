## Why

Create a comprehensive 3-phase computer vision pipeline that processes breakdancing videos to extract 3D pose data, calculate biomechanical metrics, and generate visualized output with physics overlays.

## What Changes

- **Phase 1**: Implement 3D pose estimation using MMPose RTMW3D model to generate `3d_pose_data.npy` files from input videos
- **Phase 2**: Create vectorized biomechanics engine to calculate center of mass, velocities, kinetic energy, and momentum from pose data
- **Phase 3**: Build visualization engine that projects 3D physics data onto 2D video frames with OpenCV annotations
- **Integration**: Extend existing video processing pipeline to support computer vision workflows
- **Performance**: Implement NumPy vectorization and "bake-then-use" architecture for optimal performance

## Impact

- **New capabilities**:
  - `pose-estimation` - 3D human pose extraction from video
  - `biomechanics-engine` - Physics calculations on pose data
  - `visualization-engine` - 3D-to-2D projection and video annotation
- **Affected code**:
  - `.py/script/video-processing-pipeline/` (extend existing infrastructure)
  - New scripts: `run_perception.py`, `PhysicsEngine.py`, `run.py`
- **Dependencies**: Add MMPose, advanced NumPy operations, OpenCV projection techniques
- **Data artifacts**: `3d_pose_data.npy`, metric arrays, annotated video outputs