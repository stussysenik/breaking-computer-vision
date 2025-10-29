## Why
The current video processing pipeline has organizational and structural issues that hinder data management and research workflow efficiency. The folder structure loses chronological order, processing time format lacks human readability, CSV parameters are insufficient for research curation, and JSON files don't align with the segment-based analysis approach.

## What Changes
- **BREAKING**: Change folder structure from `/segments/[video-title]/` to `/segments/video-[id]/[video-title]/` to maintain chronological order matching videos folder
- Update processing_time_seconds format from decimal seconds to `MINUTES:SECONDS:MILLISECONDS` for better readability
- **BREAKING**: Add 6 new CSV parameters for enhanced research curation: person_count_proxy, laplacian_variance, avg_brightness, camera_shake_proxy, avg_frame_diff, dominant_color_hex
- **BREAKING**: Modify JSON structure to create individual rhythm files per segment instead of master timeline files

## Impact
- Affected specs: video-processing-pipeline (new capability)
- Affected code: Video processing script(s), CSV generation logic, JSON output logic
- Data migration: Existing segment folders will need reorganization to match new structure