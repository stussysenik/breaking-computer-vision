## Context
The video processing pipeline has successfully processed 67 videos into 4,521 segments with video files (.mp4) and rhythm analysis JSON files. However, each segment directory is missing the corresponding audio segment (.wav) that would match the video clip timing exactly. Researchers need these audio segments for audio-only analysis, machine learning training, and audio synchronization studies.

## Goals / Non-Goals
**Goals:**
- Extract lossless audio segments matching existing video segment timestamps
- Process existing data without reprocessing videos or JSON files
- Maintain perfect timestamp alignment between video and audio segments
- Use production-grade ffmpeg approach for quality preservation
- Provide standalone script that can be run independently

**Non-Goals:**
- Modify existing video processing pipeline
- Reprocess any video files or JSON analysis
- Change the current segment directory structure
- Implement real-time audio processing

## Decisions
- **Decision**: Use ffmpeg-python with `-c copy` for lossless audio extraction
  - **Rationale**: Preserves original 22kHz mono quality, much faster than re-encoding
  - **Alternatives considered**: librosa slicing (memory intensive), pydub (additional dependency)

- **Decision**: Read timestamps from existing JSON files rather than re-detecting scenes
  - **Rationale**: Maintains perfect alignment with existing segments, no redundant processing
  - **Alternatives considered**: Re-run scene detection (would create mismatched timestamps)

- **Decision**: Co-locate source audio in `/audio/` subfolder with segments
  - **Rationale**: Minimizes directory traversal, follows existing data organization
  - **Alternatives considered**: Reading from original `/videos/` directory (more complex pathing)

## Risks / Trade-offs
- **Risk**: Timestamp precision errors causing misalignment
  - **Mitigation**: Use exact JSON timestamps, validate with sample comparisons
- **Risk**: ffmpeg dependency issues on different systems
  - **Mitigation**: Add to requirements.txt, provide setup instructions
- **Risk**: Processing time for 4,521 segments
  - **Mitigation**: Skip existing segments, implement progress tracking

## Migration Plan
**Steps:**
1. Deploy script to `.py/script/extract_audio_segments.py`
2. Update requirements.txt with ffmpeg-python dependency
3. Run script on test subset (video-1) to validate output
4. Execute on full dataset with progress monitoring
5. Validate segment count matches expected 4,521 audio files

**Rollback:**
- Delete generated `.wav` files if needed (no impact on original data)
- Script is standalone - no core pipeline modifications to revert

## Open Questions
- What is the preferred output format? (WAV recommended for quality consistency)
- Should script support batch processing of specific video folders only?
- Progress reporting format needed for large dataset processing?