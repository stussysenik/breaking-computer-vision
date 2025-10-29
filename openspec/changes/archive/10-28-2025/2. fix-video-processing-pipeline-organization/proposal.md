## Why
The current video processing pipeline has critical production-readiness issues that prevent reliable processing of the 256-video dataset: improper output organization losing the video-1 structure, hidden file contamination causing failures, poor progress tracking with weak resume capability, and beat tracking errors with numpy formatting.

## What Changes
- **BREAKING**: Modify output directory structure to preserve original `video-1/` organization instead of using full video titles
- Add robust file filtering to skip hidden files (`.DS_Store`, `._*`) and duplicate detection
- Improve progress tracking with better resume functionality and completion estimation
- Fix numpy beat tracking formatting errors with graceful fallback handling
- Add timeouts for scene detection operations to prevent hanging
- Enhanced error handling with detailed logging for production debugging

## Impact
- Affected specs: video-processing (new capability)
- Affected code: `run_pipeline.py`, `pipeline_core.py` - main pipeline orchestration and processing logic
- Breaking change: Output directory structure will change from `/segments/[Full Video Title]/` to `/segments/video-1/` format