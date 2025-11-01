# Video Processing Pipeline for Breakdancing Videos

A production-ready computer vision preprocessing pipeline that transforms raw "in-the-wild" breakdancing videos into clean, analyzable assets with synchronized rhythm timelines for downstream pose estimation and musicality analysis.

## Features

- **Scene Detection**: Automatic segmentation using PySceneDetect AdaptiveDetector
- **Audio Processing**: Beat tracking and rhythm timeline extraction using librosa
- **Audio Segment Extraction**: Generate matching audio clips for video segments
- **Progress Tracking**: Resume capability for long-running operations
- **Dual Logging**: Human-readable summaries and machine-readable CSV logs
- **Modular Architecture**: Clean separation of concerns with maintainable code

## Quick Start

### 1. Setup Environment

```bash
# Navigate to this directory
cd .py/script/video-processing-pipeline

# Run the automated setup script
python setup_environment.py
```

### 2. Prepare Videos

Organize your videos with the required 3-file structure in each video folder:

```
videos/
├── video-1/
│   ├── [title].mp4                     (Original combined)
│   ├── [title]_video.mp4               (Source for PySceneDetect)
│   ├── [title]_audio.mp3               (Original audio)
│   └── [title]_audio_22k_mono.wav      (Standardized source for librosa)
├── video-2/
│   ├── [title].mp4
│   ├── [title]_video.mp4
│   ├── [title]_audio.mp3
│   └── [title]_audio_22k_mono.wav
└── ...
```

### 3. Run Pipeline

```bash
# Basic usage
python main.py

# With custom directories
python main.py /path/to/videos /path/to/output

# Dry run (test without creating files)
python main.py --dry-run

# Resume from interrupted session
python main.py --resume
```

## Output Structure

The pipeline creates an organized output structure that mirrors the input:

```
segments/
├── run_summary_YYYYMMDD_HHMMSS.md      (Log: Human-readable run summary)
├── processing_log.csv                  (Log: Machine-readable per-segment log)
├── video-1/
│   ├── scene-001_start-00.00.12.345_end-00.00.18.987.mp4
│   ├── scene-001_start-00.00.12.345_end-00.00.18.987.json
│   ├── scene-002_start-00.00.25.000_end-00.00.35.123.mp4
│   ├── scene-002_start-00.00.25.000_end-00.00.35.123.json
│   └── ... (all other segments from video-1)
├── video-2/
│   └── ...
└── video-67/
    └── ...
```

## Configuration

Edit `config.yaml` to adjust pipeline parameters:

```yaml
# Scene detection sensitivity
scene_detection:
  adaptive_threshold: 3.0
  min_scene_len: 2.0

# Beat tracking parameters
beat_tracking:
  start_bpm: 100.0
  tightness: 100.0
```

## Command Line Options

```
usage: main.py [-h] [--dry-run] [--resume] [--log-dir LOG_DIR] [source_dir] [target_dir]

positional arguments:
  source_dir            Source directory containing video files (default: videos)
  target_dir            Target directory for processed segments (default: segments)

optional arguments:
  -h, --help            show this help message and exit
  --dry-run             Simulate processing without creating files
  --resume              Resume from previous interrupted session
  --log-dir LOG_DIR     Directory for log files (default: ../logs)
```

## Pipeline Architecture

This pipeline follows the "Ingestion Funnel" design for breakdancing video preprocessing:

### Core Components

1. **AudioProcessor**: Handles audio extraction, standardization to 22kHz mono WAV
2. **VideoSegmenter**: Manages scene detection using PySceneDetect AdaptiveDetector
3. **BeatTracker**: Performs rhythm analysis with librosa beat tracking
4. **ProgressTracker**: Manages state and resume capability
5. **PipelineLogger**: Provides comprehensive logging and monitoring

### Processing Stages

1. **File Resolution**: Resolves 3-file structure (title.mp4, title_video.mp4, title_audio.mp3)
2. **Audio Standardization**: Convert audio to 22kHz mono WAV for librosa compatibility
3. **Scene Detection**: Identify scene boundaries using AdaptiveDetector with 2.0s minimum
4. **Video Segmentation**: Create MP4 segments at scene boundaries
5. **Beat Tracking**: Extract rhythm timeline synchronized with video FPS
6. **Metadata Generation**: Create rhythm timeline JSON files for each segment

## File Formats

### Input
- **3-file structure per video folder:**
  - `[title].mp4` - Original combined video
  - `[title]_video.mp4` - Video-only source for PySceneDetect
  - `[title]_audio.mp3` - Audio source for librosa
- Video formats: MP4, AVI, MOV, MKV, FLV, WebM
- Audio formats: MP3 (source), standardized to WAV

### Output
- **Video segments:** MP4 (scene-based cutting)
- **Analysis files:** JSON (rhythm timelines with beat_frames and beat_times_sec)
- **Logs:**
  - `run_summary_YYYYMMDD_HHMMSS.md` (human-readable summary)
  - `processing_log.csv` (machine-readable per-segment log)

## Dependencies

See `requirements.txt` for the complete list of dependencies including:
- OpenCV (video processing)
- PySceneDetect (scene detection)
- librosa (audio analysis)
- ffmpeg-python (video/audio manipulation)
- pandas (data handling)

## Performance

- **Processing Time**: ~2-3 minutes per video
- **Memory Usage**: Stream processing for large files
- **Resume Capability**: Recovery from interruptions
- **Progress Tracking**: Real-time status updates

## Troubleshooting

### Common Issues

1. **FFmpeg not found**: Install ffmpeg with `brew install ffmpeg` (macOS) or `sudo apt install ffmpeg` (Ubuntu)
2. **NumPy compatibility**: The requirements.txt ensures compatible versions
3. **Memory errors**: Ensure sufficient disk space for temporary files

### Error Recovery

The pipeline tracks progress and can resume from interruptions:
```bash
# Check progress
python main.py --dry-run

# Resume from last session
python main.py --resume
```

## Logging

The pipeline generates comprehensive logging for research reproducibility:
- **Console output:** Real-time progress monitoring
- **Run summary:** `run_summary_YYYYMMDD_HHMMSS.md` with aggregate statistics
- **Processing log:** `processing_log.csv` with per-segment details for data analysis
- **Session logs:** Detailed logs in `../logs/` directory

## Audio Segment Extraction

After running the main video processing pipeline, you can extract matching audio segments for each video segment using the standalone audio extraction script.

### Purpose

The audio segment extraction script creates corresponding `.wav` audio files for all video segments, ensuring perfect timestamp synchronization between audio and video clips for audio-only analysis.

### Usage

```bash
# Extract audio for all videos
python extract_audio_segments.py --segments-root /path/to/segments

# Extract audio for specific video
python extract_audio_segments.py --segments-root /path/to/segments --video-id video-1

# Verbose logging
python extract_audio_segments.py --segments-root /path/to/segments --log-level DEBUG
```

### Expected Structure

The script expects the following directory structure created by the main pipeline:

```
segments/
├── video-1/
│   └── [Video Name]/
│       ├── scene-001_start-0.0_end-60.1.mp4
│       ├── scene-002_start-60.1_end-75.1.mp4
│       ├── analysis/
│       │   ├── segment_001_rhythm.json
│       │   ├── segment_002_rhythm.json
│       │   └── ...
│       ├── audio/
│       │   └── [Video Name]_audio_22k_mono.wav
│       └── [Output: scene-001_start-0.0_end-60.1.wav]
│       └── [Output: scene-002_start-60.1_end-75.1.wav]
└── video-2/
    └── ...
```

### Features

- **Lossless Audio Extraction**: Uses ffmpeg with `-c copy` for quality preservation
- **Perfect Timestamp Alignment**: Reads exact timing from existing JSON analysis files
- **Resume Capability**: Skips already processed segments
- **Progress Tracking**: Real-time progress bar and detailed logging
- **Organized Logging**: All session logs stored in `.py/script/logs/audio/`
- **Error Handling**: Graceful handling of missing files and corrupted data

### Output

- Creates `.wav` files matching video segment timestamps
- Maintains 22kHz mono quality consistency
- Same naming convention as video segments: `scene-{nnn}_start-{X.X}_end-{X.X}.wav`
- Processing summary with performance statistics
- Session logs stored in `.py/script/logs/audio/audio_extraction_YYYYMMDD_HHMMSS.log`

### Performance

- **Speed**: ~6-10 segments per second on average hardware
- **Quality**: Lossless extraction from source audio
- **Memory**: Efficient processing with minimal memory usage
- **Resume**: Can continue from interruptions

## Dry Run Mode

Use `--dry-run` to test the pipeline without creating files:
- Simulates the entire workflow
- Logs what would be processed with `[DRY RUN]` prefixes
- Validates file structure and parameters
- Useful for testing before running resource-intensive processing