## Why
We need to create a production-ready computer vision preprocessing pipeline that transforms raw "in-the-wild" breakdancing videos into clean, analyzable assets with synchronized rhythm timelines for downstream pose estimation and musicality analysis.

## What Changes
- Add comprehensive video scene segmentation capability using PySceneDetect AdaptiveDetector
- Add audio beat tracking and rhythm timeline extraction using librosa
- Add batch processing system with progress tracking and resume capability
- Add dual logging system (human-readable + machine-readable)
- Add modular Python script architecture with SRP principles
- **BREAKING**: New directory structure in `/segments/` with organized output

## Impact
- Affected specs: None (new capability)
- Affected code: New Python script in `.py/script/`
- Dependencies: PySceneDetect, librosa, ffmpeg-python, pandas