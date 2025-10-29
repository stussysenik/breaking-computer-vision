## Context
The video processing pipeline is designed to process 256 breakdancing videos, extracting scenes, audio, and beat tracking data. Current implementation suffers from macOS-specific hidden file contamination, poor organization, and unreliable progress tracking that makes production deployment risky.

## Goals / Non-Goals
- Goals: Preserve source directory structure, filter hidden files, fix beat tracking errors, improve resume capability
- Non-Goals: Complete rewrite of processing logic, change core video/audio processing algorithms

## Decisions
- Decision: Preserve `video-1/` structure instead of using full titles for better downstream processing compatibility
- Decision: Skip hidden files upfront using glob patterns rather than try-catch during processing
- Decision: Add graceful fallback for beat tracking when numpy formatting fails
- Decision: Implement timeout mechanisms for scene detection to prevent pipeline hanging
- Alternatives considered:
  - Keep title-based structure (rejected: breaks downstream processing expectations)
  - Post-process cleanup (rejected: inefficient, doesn't prevent root cause)
  - Remove beat tracking entirely (rejected: valuable feature, just needs fixing)

## Risks / Trade-offs
- [Output structure change] → Breaking change for any existing downstream consumers
- [Hidden file filtering] → Potential legitimate files starting with '.' may be skipped (rare for video files)
- [Timeout implementation] → May interrupt legitimate long-running scene detection

## Migration Plan
1. Backup existing segments directory
2. Update pipeline code with new organization logic
3. Run full pipeline with new structure
4. Validate output structure matches expected video-1 format
5. Remove old segments directory after validation

## Open Questions
- Should we implement a migration script to reorganize existing processed content?
- What timeout value is appropriate for scene detection given variable video lengths?