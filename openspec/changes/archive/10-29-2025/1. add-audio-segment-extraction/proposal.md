## Why
The video processing pipeline successfully creates segmented videos and rhythm analysis JSON files, but is missing the corresponding audio segments for each video clip. This creates a "hole" in the dataset where researchers have video segments and beat timing data but no matching audio clips for analysis.

## What Changes
- Add standalone audio segment extraction script that fills missing audio pieces
- Create new capability to extract WAV audio segments matching existing video segment timestamps
- Use production-grade ffmpeg-python approach with lossless `-c copy` for quality preservation
- Process existing segments without reprocessing videos or JSON files

**BREAKING**: None - this is additive functionality only

## Impact
- Affected specs: New capability `audio-processing`
- Affected code: New standalone script `extract_audio_segments.py`
- Data impact: Adds missing `.wav` files to existing segment directories
- Performance: No impact on existing pipeline (runs separately)