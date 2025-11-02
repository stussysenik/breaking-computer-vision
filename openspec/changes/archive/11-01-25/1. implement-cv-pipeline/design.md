## Context

Building a 3-phase computer vision pipeline for analyzing breakdancing videos. The project requires integrating MMPose for 3D pose estimation, implementing vectorized biomechanical calculations, and creating visualizations that project 3D physics data onto 2D video frames. The system must handle large video files efficiently and provide research-grade biomechanical analysis.

## Goals / Non-Goals

**Goals:**
- Extract accurate 3D human pose data (133 keypoints) from dance videos
- Calculate physics-based biomechanical metrics using established scientific models
- Generate annotated video outputs showing balance, rotation, and energy flow
- Maintain high performance through vectorized NumPy operations
- Integrate with existing video processing infrastructure

**Non-Goals:**
- Real-time processing (batch processing is acceptable)
- Multi-person tracking (single person focus for PoC)
- Custom model training (using pre-trained RTMW3D)
- Web interface (CLI-focused implementation)

## Decisions

- **Architecture**: "Bake-then-use" pattern - expensive inference saved to disk, multiple reads for calculations
- **Model**: MMPose RTMW3D with 133 keypoints (COCO-WholeBody format) for comprehensive body tracking
- **Biomechanics**: de Leva (1996) body segment mass parameters for scientific validity
- **Performance**: NumPy vectorization over Python loops for 100x+ speed improvements
- **Projection**: OpenCV's `cv2.projectPoints` with estimated camera parameters for uncalibrated video
- **Integration**: Extend existing pipeline rather than replace to leverage audio/segmentation infrastructure

**Alternatives considered:**
- MediaPipe for pose estimation: Less accurate 3D data, fewer keypoints
- Real-time processing: Would sacrifice accuracy and increase complexity
- Custom biomechanical models: de Leva is established academic standard

## Risks / Trade-offs

- **Model accuracy**: RTMW3D may have errors on complex dance moves → Mitigation: Manual validation on sample frames
- **Performance**: 3D inference is computationally expensive → Mitigation: Batch processing, GPU acceleration
- **Camera calibration**: Estimated parameters may be inaccurate → Mitigation: Configurable defaults, manual adjustment
- **Memory usage**: Large NumPy arrays for high-resolution videos → Mitigation: Chunked processing, memory management

## Migration Plan

1. **Phase 1**: Set up MMPose environment, implement `run_perception.py`
2. **Phase 2**: Build `PhysicsEngine.py` with vectorized calculations
3. **Phase 3**: Create visualization engine with 3D-to-2D projection
4. **Integration**: Connect to existing pipeline through new entry points
5. **Testing**: Validate with sample videos and known movements

Rollback: Each phase is independent and can be disabled without breaking others.

## Open Questions

- Should we support video formats beyond MP4?
- Do we need configurable biomechanical parameters (body mass, segment masses)?
- Should we include quality assessment for pose estimation confidence?
- What's the target video resolution and frame rate range?