## Context
The video processing pipeline currently creates a flat structure under `/segments/` that loses chronological organization, lacks sufficient research parameters in CSV logs, uses unreadable time formats, and produces monolithic JSON files that don't align with segment-based analysis needs. Researchers need better data organization and curation capabilities.

## Goals / Non-Goals
- Goals:
  - Maintain chronological order matching source video organization
  - Provide human-readable processing time formats
  - Enable powerful data querying for research curation
  - Create analysis-ready per-segment metadata files
- Non-Goals:
  - Modifying core video/audio processing algorithms
  - Changing segment detection logic
  - Altering file naming conventions for segments themselves

## Decisions
- Decision: Use `/segments/video-[id]/[video-title]/` structure to maintain consistency with `/videos/` folder while preserving descriptive titles
- Decision: Implement MINUTES:SECONDS:MILLISECONDS format using Python's time formatting utilities
- Decision: Use OpenCV-based quality assessment algorithms (laplacian variance, brightness, motion detection) for research parameters
- Decision: Create per-segment JSON files containing only beat times within each segment's time range
- Alternatives considered:
  - Flat structure with video-id prefixes (rejected: loses chronological order)
  - Database storage (rejected: overkill for current scale)
  - Unix timestamp format (rejected: not human-readable)

## Risks / Trade-offs
- [Complexity] → Mitigation: Clear migration scripts and backward compatibility notes
- [Processing time] → Mitigation: Quality assessment functions are lightweight and can be optimized
- [Storage space] → Mitigation: Per-segment JSON files are small; overhead is minimal

## Migration Plan
1. Create backup of existing `/segments/` directory
2. Run reorganization script to create new folder structure
3. Process existing segment files to generate new CSV parameters
4. Split master JSON files into per-segment files
5. Validate data integrity post-migration
6. Update processing scripts to use new structure

## Open Questions
- Should we maintain backwards compatibility for tools that expect old structure?
- What threshold values should be used for quality assessment classifications?