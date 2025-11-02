Here are the specific project instructions for your engineer to set up Phase 1, "The 'Eyes."

## 1\. 🎯 Core Objective & Architecture

Your primary task is to write a single Python script that executes **Phase 1: The Perception Engine**.

  * **Objective:** To process an input video file (e.g., `input_dance_video.mp4`) one time and generate a single output file named `3d_pose_data.npy`.
  * **Architecture:** You **must** follow the "bake-then-use" approach. This script is a decoupled, standalone executable. Its *only* job is to run the expensive neural network inference and save the results. All physics calculations will be done in a separate phase that reads this file.

-----

## 2\. 🛠️ Model & Tool Selection

  * **Model Investigated:** `BioPose` was analyzed but is **not a viable option**. It is an academic publication with no publicly available open-source code or pre-trained weights.
  * **Selected Model:** You will use **RTMW3D** (Real-Time Multi-person Whole-body 3D).
  * **Reasoning:** This model is the designated alternative because it is fully open-sourced within the `mmpose` toolbox and provides 133 whole-body keypoints (body, hands, and face), which are critical for the project's biomechanical goals.
  * **Implementation API:** You will use the high-level **`MMPoseInferencer`** API from the `mmpose` library. This is the correct entry point and handles the full pipeline, including object detection and 2D-to-3D lifting.

-----

## 3\. 📋 SWE Action Plan: `run_perception.py`

You will create a script, `run_perception.py`, that performs the following four steps:

1.  **Install & Initialize:** Install `mmpose` and its dependencies. In the script, you will initialize the `MMPoseInferencer` for a 3D pose estimation task.
2.  **Execute Inference:** Run the inferencer on the input video path. You must specify an output directory for the raw per-frame predictions (e.g., `pose_data_json/`) and *disable* the default visualization (`vis_out_dir=None`).
3.  **Iterate & Collate:** The inferencer returns a generator. You **must** iterate through this generator to execute the inference for all frames. As you iterate, you will parse the resulting data (e.g., from the `results` list) to extract the 3D keypoint array for each frame.
4.  **Save Final Deliverable:** Combine all per-frame keypoint arrays into a single, large NumPy array and save it to disk as `3d_pose_data.npy`.

-----

## 4\. ⌨️ Implementation Guidance (Pseudocode)

Use the following pseudocode from the blueprint as your guide.

> **Note:** You will need to adapt the logic in "Step 2: Collate Data" to match the *exact* JSON output structure provided by the `MMPoseInferencer`. The key is to find the array of 3D keypoints (shape `(133, 3)`) for the first detected person in each frame.

```python

import numpy as np
import os
import json
from mmpose.apis import MMPoseInferencer

# --- Configuration ---
# The SWE must find the correct model alias or config paths
# in the mmpose model zoo.
# A generic alias 'human3d' is available, but for RTMW3D,
# a specific config path might be needed from the 'projects/' dir.
INFERENCER_ALIAS = 'human3d'
VIDEO_INPUT_PATH = 'input_dance_video.mp4'
PREDICTION_OUTPUT_DIR = 'pose_data_json'
FINAL_NPY_OUTPUT = '3d_pose_data.npy'

# --- 1. Run Inference ---
# Instantiate the inferencer for a 3D pose model
inferencer = MMPoseInferencer(pose3d=INFERENCER_ALIAS)

# Run inference on the video. This returns a generator.
# 'pred_out_dir' saves the raw keypoint data.
print("Running 3D HMR inference...")
result_generator = inferencer(
    VIDEO_INPUT_PATH,
    vis_out_dir=None, # We will do our own visualization
    pred_out_dir=PREDICTION_OUTPUT_DIR
)

# Iterate through the generator to execute the inference
results = [res for res in result_generator]
print(f"Inference complete. Raw data saved to {PREDICTION_OUTPUT_DIR}")

# --- 2. Collate Data ---
# The output is a series of JSON files or a list of dicts.
# We must collate them into a single NumPy array for the Cognition Engine.
frame_predictions = []
num_frames = len(results)

# This assumes 1 person per frame for the PoC.
# The RTMW3D model provides 133 keypoints.
#
# --- This collation logic is illustrative ---
# --- The SWE must adapt this to the actual JSON structure from MMPose ---
# A more likely scenario is 'results' already contains the data.
for i in range(num_frames):
    # This logic depends on the 'results' dict structure
    if 'predictions' in results[i] and len(results[i]['predictions']) > 0:
        # Get keypoints for the first detected person
        # Shape is (num_keypoints, 3) for (x, y, z)
        # Note: The blueprint pseudocode has a small error here.
        # It should likely be results[i]['predictions'][0]['keypoints']
        # Please verify this structure.
        keypoints_3d = results[i]['predictions'][0]['keypoints'] 
        frame_predictions.append(keypoints_3d)

# Stack all frame data into a single array
# Shape: (N_frames, K_keypoints, C_coordinates) -> (N, 133, 3)
all_pose_data = np.array(frame_predictions)

# --- 3. Save the final, clean array ---
np.save(FINAL_NPY_OUTPUT, all_pose_data)
print(f"Data collated and saved to {FINAL_NPY_OUTPUT} with shape {all_pose_data.shape}")
```

-----

## 5\. ✅ Final Deliverable

The **sole deliverable** for Phase 1 is the file `3d_pose_data.npy`.

This file must contain a single NumPy array with the exact shape: **`(N, K, 3)`**.

  * **N:** The total number of frames in the video.
  * **K:** The number of keypoints from the model (**133** for RTMW3D).
  * **C:** The 3 coordinates (x, y, z).

This file will be the "single source of truth" for all subsequent phases.

Once you have this `3d_pose_data.npy` file generated, we can proceed with the instructions for Phase 2, the "Cognition Engine."