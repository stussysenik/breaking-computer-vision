Here is a complete, step-by-step guide for an agentic software engineer to set up and run the entire local auto-labeling pipeline using Autodistill, Grounding DINO, and a pre-trained pose model.

### The Goal: A "First-Pass" Labeled Dataset

By the end of this process, you will have a folder containing your extracted image frames and a corresponding `annotations.json` file with AI-generated keypoint skeletons for every detected dancer. This is the "draft" you will then upload to Roboflow for fast refinement.

### How Many Clips? The "Sprint" Approach

You are right to question the numbers. The best approach is to work in iterative sprints.

*   **Sprint 1 (Your First Batch): Start with 10 clips.** - Use a script to process the list
- while ffmpeg itself doesn't directly take a list for this kind of operation (the -i flag expects a single input), you will use a very simple shell script (or Python script) to read your .md file line by line and run the ffmpeg command on each video.

This is a standard and powerful technique for batch processing.

***

### The Agentic SWE's Setup and Execution Manual

This process assumes you are working within your `breaking-computer-vision` project folder and have a terminal and code editor (like VSCode/Cursor) open.

#### **Phase 1: Environment Setup (15 Minutes)**

This is the one-time setup to get your tools ready.

1.  **Navigate to Your Project Directory:**
    *   Open your terminal and `cd` into your main project folder.

2.  **Create and Activate a Python Virtual Environment:**
    *   `python3 -m venv venv`
    *   `source venv/bin/activate` (On macOS/Linux) or `.\venv\Scripts\activate` (On Windows). Your terminal prompt should now show `(venv)`.

3.  **Install the "Dream Team" Tools:**
    *   Run this single `pip` command to install Autodistill and its necessary components (Grounding DINO for finding and YOLOv8-Pose for detailing):
        `pip install autodistill-grounding-dino autodistill-yolov8`
    *   Also, ensure you have your `ffmpeg` tool installed and accessible from your terminal for frame extraction.

#### **Phase 2: Data Preparation (Your First Sprint - 10 Clips)**

1.  **Create Your Working Directories:**
    *   In your project folder, create two new directories:
        *   `mkdir -p sprints/sprint1/input_frames`
        *   `mkdir -p sprints/sprint1/output_annotations`

2.  **Select Your 10 "Golden" Segments:**
    *   From your `/Volumes/Kai/.../video dataset/` folder, identify the 10 diverse video segments you want to use for this first sprint.

3.  **Extract Frames from Each Segment:**
    *   For each of your 10 chosen video segments, run the `ffmpeg` command. The goal is to extract frames at a manageable rate (e.g., 2 frames per second) and put them all into your `input_frames` folder.
    Of course. This is a crucial step for standardizing your dataset and ensuring your labeling workflow is consistent and efficient. You have videos with various frame rates (25fps and above) and you want to extract frames at specific, uniform rates (25, 30, 50, and 60 fps) for your different analysis needs.

Using `ffmpeg` is the correct and most powerful way to do this. The key is to use the `fps` video filter, which is more precise and reliable for this task than using the `-r` option. The `fps` filter forces the output to conform to a specific, constant frame rate by either duplicating or dropping frames from the source video as needed.[1]

Here are the exact commands you should use. These commands are designed to be run from your terminal in the directory where your scripts live.

### The Guiding Principle: Use the `fps` Filter for Precision

The `-vf` flag in `ffmpeg` stands for "video filter," and `fps` is the filter you will use. The general structure of the command is:

`ffmpeg -i <input_video_path> -vf fps=<target_fps> <output_path_and_naming_convention>`

Let's break down the exact settings for each of your target frame rates.

***

### Exact `ffmpeg` Settings for Each Target Frame Rate

These commands will take an input video and generate a sequence of high-quality JPG images in your specified output folder.

**Assumptions:**
*   `input_segment.mp4` is the path to your source video segment.
*   `output_frames_folder/` is the directory where you want to save the extracted images.
*   `segment_name` is a unique identifier for the video segment you are processing.

#### **1. To Extract Frames at 25 FPS**

*   **Use Case:** This is a common standard for PAL video formats (used in Europe and other parts of the world). It's a good baseline.
*   **Command:**
    ```bash
    ffmpeg -i input_segment.mp4 -vf fps=25 -q:v 2 output_frames_folder/segment_name_frame_%04d.jpg
    ```

#### **2. To Extract Frames at 30 FPS**

*   **Use Case:** The standard for NTSC video formats (used in North America and Japan) and very common for web video. This is likely the most frequent target you will use.
*   **Command:**
    ```bash
    ffmpeg -i input_segment.mp4 -vf fps=30 -q:v 2 output_frames_folder/segment_name_frame_%04d.jpg
    ```

#### **3. To Extract Frames at 50 FPS**

*   **Use Case:** This is often used for high-quality PAL broadcasts or for creating smooth slow-motion effects from 25fps footage.
*   **Command:**
    ```bash
    ffmpeg -i input_segment.mp4 -vf fps=50 -q:v 2 output_frames_folder/segment_name_frame_%04d.jpg
    ```

#### **4. To Extract Frames at 60 FPS**

*   **Use Case:** The standard for high-frame-rate web video, gaming, and sports broadcasting. It provides the smoothest motion and is excellent for analyzing very fast actions.
*   **Command:**
    ```bash
    ffmpeg -i input_segment.mp4 -vf fps=60 -q:v 2 output_frames_folder/segment_name_frame_%04d.jpg
    ```

### Breakdown of the Command Options

*   **`-i input_segment.mp4`**: Specifies the input file.
*   **`-vf fps=30`**: This is the core of the command. It applies a video filter (`-vf`) that forces the frame rate to exactly 30 frames per second. `ffmpeg` will intelligently duplicate or drop frames to hit this target.[1]
*   **`-q:v 2`**: This sets the quality for the output JPG images. It's a scale from 1 to 31, where lower numbers mean higher quality. A value of `2` is very high quality and visually almost indistinguishable from the original, while keeping file sizes reasonable.
*   **`output_frames_folder/segment_name_frame_%04d.jpg`**: This defines the output naming convention.
    *   `%04d` is a placeholder that creates a four-digit, zero-padded number for each frame (e.g., `frame_0001.jpg`, `frame_0002.jpg`, etc.). This is crucial for ensuring the frames are sorted correctly by your labeling software.
    *   Using `.jpg` is recommended for a good balance of quality and file size, which will speed up all subsequent processing steps.

### How to Integrate This into Your Workflow

You will use these commands in **Phase 2: Data Preparation** of your workflow. For each of your "golden" segments in a sprint, you will run the appropriate `ffmpeg` command to generate the frames you need for that specific batch. For consistency, it's a good practice to standardize on a single frame rate for your initial dataset (e.g., 30 fps), and only use the higher frame rates if you find you need more temporal detail for analyzing extremely fast moves.

    *   **Pro Tip:** Use JPG (`.jpg`) instead of PNG for smaller file sizes, which will make the next steps faster. Use the `-q:v 2` flag in `ffmpeg` for high-quality JPGs.
    *   Repeat this command for all 10 segments. You should now have a folder with several hundred to a few thousand JPG images.

#### **Phase 3: The Auto-Labeling Script (The Core Task)**

This is where you tell the AI what to do. You will create one simple Python script.

1.  **Create the Script File:**
    *   In your project's `scripts` folder, create a new file named `run_autolabel_sprint1.py`.

2.  **Write the Script:**
    *   Open this file in your code editor. You will write a short Python script that does the following (no code generated here, but these are the logical steps your agentic SWE will implement):
        1.  Import the necessary classes from the `autodistill` libraries.
        2.  Define the "ontology." This is a Python dictionary that maps your text prompts to the class names you want in your dataset. For your project, it's very simple:
            `ontology = {"person": "person"}`
            You can also be more descriptive, like `{"person": "dancer"}` or `{"person": "person in a wheelchair"}`. Grounding DINO is smart enough to understand these.
        3.  Instantiate the "base model" (Grounding DINO) with your ontology.
        4.  Instantiate the "target model" (YOLOv8-Pose).
        5.  Create a "pipeline" that connects the base model to the target model.
        6.  Call the `.label()` method on the pipeline, passing it the path to your `input_frames` folder and your `output_annotations` folder.

#### **Phase 4: Execution and Refinement (The Final Steps)**

1.  **Run the Auto-Labeling Script:**
    *   From your terminal (with the virtual environment still active), run your script:
        `python scripts/run_autolabel_sprint1.py`
    *   This process will take some time, depending on your hardware (CPU vs. GPU) and the number of frames. It will download the pre-trained model weights on the first run. Be patient.
    *   **Output:** When it's done, your `sprints/sprint1/output_annotations` folder will contain your original images, a folder of labels, and a `data.yaml` file that configures the dataset.

2.  **Upload the Labeled Dataset to Roboflow:**
    *   Go to your Roboflow project.
    *   Click on the **"Upload"** tab.
    *   Select the **"YOLOv8"** format.
    *   Drag your entire `sprints/sprint1/output_annotations` folder into the upload window. Roboflow will recognize the format, ingest the images, and automatically apply the keypoint annotations that Autodistill generated.

3.  **Refine and Interpolate in Roboflow:**
    *   Go to the **"Annotate"** tab. You will see your images with the draft skeletons already drawn.
    *   Your job is now to be the supervisor. Go through the frames, correct any major errors, and use the **interpolation** feature to create smooth animations between your corrected keyframes.
    *   **This is where your domain expertise is crucial.** You know what a move is supposed to look like. Spend 15-20 minutes refining the labels for this first batch.

4.  **Export Your v0.1 Dataset:**
    *   Go to the **"Generate"** tab, create a new version, and **"Export"** it in **COCO JSON** format.
    *   You now have your very first high-quality, AI-assisted, human-refined dataset.

You are now ready to repeat this process for your next sprint, scaling up to your goal of 100 clips (10 batches of these in total). This methodical, tool-assisted workflow is the key to tackling a large-scale labeling task without getting overwhelmed.