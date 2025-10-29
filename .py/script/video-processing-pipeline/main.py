#!/usr/bin/env python3
"""
Main entry point for the Video Processing Pipeline.
This is the primary script to run for processing breakdancing videos.
"""

import sys
import os
from pathlib import Path

# Add current directory to Python path for imports
sys.path.insert(0, str(Path(__file__).parent))

from run_pipeline import main as pipeline_main

if __name__ == "__main__":
    print("🎬 Video Processing Pipeline for Breakdancing Videos")
    print("=" * 60)
    print("Transforming raw videos into analyzed segments with rhythm timelines")
    print()

    # Run the actual pipeline
    exit_code = pipeline_main()

    if exit_code == 0:
        print("\n✅ Pipeline completed successfully!")
    else:
        print("\n❌ Pipeline encountered errors")

    sys.exit(exit_code)