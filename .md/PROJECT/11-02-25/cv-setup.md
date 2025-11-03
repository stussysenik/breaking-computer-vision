# Technical Setup Guide for Breakdancing Physics Analysis Pipeline

## Overview
This document provides detailed instructions for setting up the open-source components of a computer vision pipeline for analyzing breakdancing videos (e.g., "windmill" moves) to derive physics-based insights such as center of mass (COM), balance, angular velocity, kinetic energy, and momentum. The pipeline integrates:

- **PromptHMR**: Perception engine for context-aware 3D human mesh recovery (SMPL-X parameters) from images/videos, supporting semantic prompts.
- **WHAC**: World-grounding engine to convert camera-frame poses to scaled, world-coordinate trajectories, using a Motion Velocimeter for scale estimation (or height-based calibration as per project notes).
- **HybrIK**: Biomechanical refinement engine to enforce anatomical constraints on poses.
- **DROID-SLAM**: Required dependency for scaleless camera trajectory estimation in PromptHMR (video mode) and WHAC.

These components are based on the following repositories (as of November 2, 2025):
- PromptHMR: https://github.com/yufu-wang/PromptHMR
- WHAC: https://github.com/SMPLCap/WHAC
- HybrIK: https://github.com/jeffffffli/HybrIK
- DROID-SLAM: https://github.com/princeton-vl/DROID-SLAM

Focus is on local setup for NVIDIA GPU (e.g., RTX 2000 Ada with 16GB VRAM). Due to varying PyTorch/CUDA requirements, use separate Conda environments for each component to avoid conflicts. All setups assume a Linux-based OS (e.g., Ubuntu 20.04+); adapt for macOS where noted. No internet access is needed post-setup beyond initial downloads.

## Prerequisites
### Hardware
- **GPU**: NVIDIA RTX 2000 Ada (16GB VRAM) or equivalent (Ampere architecture recommended). Sufficient for inference; training (if needed) may require more (e.g., 24GB+ for DROID-SLAM).
- **CPU**: Intel/AMD x86 or Apple M1 (for non-GPU tasks like NumPy/SciPy physics calculations).
- **Storage**: 20-50 GB for repos, models, datasets, and outputs.
- **RAM**: 32GB+ system RAM recommended for video processing.

### Software
- **OS**: Linux (Ubuntu recommended); macOS compatible for CPU-only parts.
- **CUDA**: Version 12.1+ (driver 535+). Verify with `nvidia-smi`. Match PyTorch CUDA versions per component.
- **Python**: 3.8-3.12 (use Conda for management).
- **Conda**: Install Miniconda/Anaconda for environment isolation.
- **Git**: For cloning repositories.
- **Additional Tools**: Blender (for .glb/.pk mesh visualization), OpenCV/NumPy/SciPy (for custom physics engine—install in a separate env).

Install CUDA globally if not present: Follow NVIDIA docs for your OS (e.g., `sudo apt install nvidia-cuda-toolkit` on Ubuntu).

## Environment Management
Create separate Conda envs due to PyTorch version differences:
- PromptHMR: PyTorch 2.4/2.6 (CUDA 12.1/12.6)
- WHAC: PyTorch (version not specified; assume 2.x compatible)
- HybrIK: PyTorch 1.9.1 (CUDA 10.2/11.1)
- DROID-SLAM: PyTorch up to 2.7 (CUDA 12.x compatible)

Command template: `conda create -n <env_name> python=<version> -y && conda activate <env_name>`

## Component Setup

### 1. DROID-SLAM Setup
**Purpose**: Provides scaleless camera trajectories for PromptHMR (video mode) and WHAC integration. Outputs camera poses and depth maps for 3D alignment in human pose pipelines.

**Prerequisites**:
- Python: 3.x
- CUDA: Match PyTorch (e.g., 12.x)
- GPU: 11GB+ VRAM for inference

**Steps**:
1. **Clone Repository**:
   ```
   git clone --recursive https://github.com/princeton-vl/DROID-SLAM.git
   cd DROID-SLAM
   ```
   (If recursive missed: `git submodule update --init --recursive .`)

2. **Create Environment**:
   ```
   conda create -n droid-slam python=3.10 -y
   conda activate droid-slam
   ```

3. **Install Dependencies**:
   ```
   pip install -r requirements.txt
   pip install moderngl moderngl-window  # Optional for visualization
   pip install thirdparty/lietorch
   pip install thirdparty/pytorch_scatter
   pip install -e .
   ```
   (Tested up to PyTorch 2.7; install PyTorch via `conda install pytorch torchvision torchaudio cudatoolkit=12.1 -c pytorch` if not in requirements.)

4. **Model/Data Downloads**:
   - Pretrained model: `./tools/download_model.sh` (downloads `droid.pth` from Google Drive).
   - Sample data: `./tools/download_sample_data.sh`.
   - Datasets (for testing): `./tools/download_euroc.sh`, `./tools/download_tum.sh`, `./tools/download_eth3d.sh`, `./tools/download_tartanair_test.sh`.

5. **Post-Setup Testing**:
   Run demo:
   ```
   python demo.py --imagedir=data/sfm_bench/rgb --calib=calib/eth.txt --reconstruction_path output.pth
   ```
   View: `python view_reconstruction.py output.pth`.
   For multi-GPU: `--asynchronous --frontend_device cuda:0 --backend_device cuda:1 --disable_vis`.

**Technical Notes**:
- **Input**: Image directories/videos; calibration file (fx fy cx cy [distortion coeffs]).
- **Output**: .pth files with poses/depths; export dense depth with `--reconstruction_path`.
- **Integration**: Feed camera trajectories to WHAC/PromptHMR. Use asynchronous mode for real-time pose pipelines.
- **Updates (2025)**: No new releases; code stable up to PyTorch 2.7.

### 2. PromptHMR Setup
**Purpose**: Extracts SMPL-X parameters from full-context images/videos. Supports prompts for breakdancing-specific poses.

**Prerequisites**:
- Python: Implied 3.10+ (via PyTorch)
- CUDA: 12.1 (for PyTorch 2.4) or 12.6 (for 2.6)
- GPU: 8-16GB VRAM for videos

**Steps**:
1. **Clone Repository**:
   ```
   git clone https://github.com/yufu-wang/PromptHMR.git  # Note: Repo may alias as phmr_dev; use PromptHMR
   cd PromptHMR
   ```

2. **Create Environment**:
   ```
   conda create -n prompt-hmr python=3.10 -y
   conda activate prompt-hmr
   ```

3. **Install Dependencies**:
   ```
   bash scripts/install.sh --pt_version 2.4 --world-video true  # Or 2.6 for CUDA 12.6
   ```
   (Installs PyTorch, Detectron2, SAM2, ViTPose, DROID-SLAM, etc.)

4. **Model/Data Downloads**:
   - SMPL-X: `bash scripts/fetch_smplx.sh` (requires registration/login).
   - Checkpoints/Annotations: `bash scripts/fetch_data.sh` (places in `data/`).

5. **Post-Setup Testing**:
   Single image: `python scripts/demo_phmr.py --image data/examples/example_1.jpg --gravity_align`.
   Video: `python scripts/demo_video.py --input_video data/examples/dance_1.mp4 --static_camera --viser_subsample 4`.
   View in browser (Viser); port-forward if remote.

**Technical Notes**:
- **Input**: Images/videos; optional prompts (e.g., `--prompt "b-boy in windmill"`).
- **Output**: SMPL-X params (.pkl), meshes (.glb/.mcs), visualizations.
- **Integration**: Outputs feed directly to WHAC (SMPL-X params). Use `--world-video true` for multi-person video support.
- **Updates (2025)**: CVPR 2025 paper; flexible PyTorch/CUDA; no training code due to licensing.

### 3. WHAC Setup
**Purpose**: Jointly estimates human meshes and camera trajectories in world coordinates. Uses Motion Velocimeter (GRU-based) for scale.

**Prerequisites**:
- Python: 3.8+
- CUDA: 12.x (assumed; match system)
- GPU: 16GB VRAM

**Steps** (Based on available repo info; README is sparse—supplement with scripts):
1. **Clone Repository**:
   ```
   git clone --recursive https://github.com/SMPLCap/WHAC.git
   cd WHAC
   ```

2. **Create Environment**:
   ```
   conda create -n whac python=3.10 -y
   conda activate whac
   ```

3. **Install Dependencies**:
   ```
   bash scripts/install.sh  # Installs requirements.txt, SMPLest-X, DPVO
   ```
   (Includes PyTorch; install manually if needed: `conda install pytorch torchvision cudatoolkit=12.1 -c pytorch`.)

4. **Model/Data Downloads**:
   - Motion Velocimeter: Download `whac_motion_velocimeter.pth.tar` from Hugging Face to `./pretrained_models`.
   - SMPLest-X: `smplest_x_h40.pth.tar` to `./pretrained_models`.
   - DPVO: `dpvo.pth` to `./pretrained_models`.

5. **Post-Setup Testing**:
   Inference: `bash scripts/inference.sh your_video.mp4 --save_mesh`.
   Outputs scaled trajectories; import .glb to Blender.

**Technical Notes**:
- **Input**: SMPL-X params (from PromptHMR), scaleless trajectory (from DROID-SLAM).
- **Output**: Scaled world poses/trajectories; Blender-compatible meshes.
- **Integration**: Plug-and-play with SMPL-X; replace velocimeter with height calibration (custom NumPy: scale_factor = real_height / model_height in standing frame).
- **Updates (2025)**: ECCV 2024; no major changes noted.

### 4. HybrIK Setup
**Purpose**: Refines poses to biomechanical validity (joint limits, bone lengths) for physics calcs.

**Prerequisites**:
- Python: 3.8
- CUDA: 10.2/11.1
- GPU: 8GB+ VRAM

**Steps**:
1. **Clone Repository**:
   ```
   git clone https://github.com/jeffffffli/HybrIK.git
   cd HybrIK
   ```

2. **Create Environment**:
   ```
   conda create -n hybrik python=3.8 -y
   conda activate hybrik
   ```

3. **Install Dependencies**:
   ```
   conda install pytorch==1.9.1 torchvision==0.10.1 -c pytorch
   conda install -c fvcore -c iopath -c conda-forge fvcore iopath  # For PyTorch3D (optional viz)
   conda install -c bottler nvidiacub
   pip install git+ssh://git@github.com/facebookresearch/pytorch3d.git@stable
   pip install pycocotools
   python setup.py develop  # Or pip install -e .
   ```

4. **Model/Data Downloads**:
   - Pretrained: Download from Google Drive/Baidu to `./pretrained_models` (e.g., `hybrik_hrnet.pth`, `hybrikx_rle_hrnet.pth`).
   - Annotations: Download for Human3.6M, 3DPW, MPI-INF-3DHP to `./data/`.

5. **Post-Setup Testing**:
   Video (SMPL-X): `python scripts/demo_video_x.py --video-name examples/dance.mp4 --out-dir results --save-pk --save-img`.
   Import .pk to Blender via add-on.

**Technical Notes**:
- **Input**: 3D keypoints/poses (from WHAC).
- **Output**: Refined SMPL/SMPL-X params (.pk), images/meshes.
- **Integration**: Feed world-grounded poses; supports SMPL-X for whole-body.
- **Updates (2025)**: TPAMI 2025 (HybrIK-X); Blender add-on, multi-person support.

## Additional Notes
- **Integration Flow**: PromptHMR → DROID-SLAM (trajectory) → WHAC (world-grounding) → HybrIK (refinement) → Custom NumPy/SciPy physics.
- **Conflicts**: Separate envs; activate as needed (e.g., export paths for cross-env use).
- **Calibration**: Use EXIF for focal length; height for scale (custom code in physics env).
- **Troubleshooting**: Check CUDA with `torch.cuda.is_available()`. For remote GPU: SSH with X-forwarding for viz.
- **Next Steps**: After setup, implement pipeline phases as per project PDF (focus on code later).