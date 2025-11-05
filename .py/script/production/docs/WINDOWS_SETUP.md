# Windows CV Development Environment Setup Guide

This guide provides step-by-step instructions for setting up a complete computer vision development environment on Windows for the breakdancing physics analysis pipeline.

## Prerequisites

### System Requirements
- Windows 10/11 (64-bit)
- NVIDIA GPU with CUDA support (GTX 1060 or higher recommended)
- At least 16GB RAM
- 100GB+ free disk space

### 1. NVIDIA GPU and Driver Verification

1. **Check your GPU:**
   ```cmd
   nvidia-smi
   ```

2. **Update drivers:**
   - Download latest drivers from [NVIDIA website](https://www.nvidia.com/Download/index.aspx)
   - Install CUDA-compatible drivers (version 528.24 or later)

### 2. CUDA Toolkit 12.1+ Installation

1. **Download CUDA Toolkit:**
   - Visit [CUDA Toolkit Archive](https://developer.nvidia.com/cuda-toolkit-archive)
   - Download CUDA 12.1 or later for Windows

2. **Installation:**
   - Run the installer as Administrator
   - Choose Express (Recommended) installation
   - Verify installation:
     ```cmd
     nvcc --version
     ```

### 3. Anaconda/Miniconda Installation

1. **Download Anaconda:**
   - Visit [Anaconda Distribution](https://www.anaconda.com/products/distribution)
   - Download Windows installer (Python 3.9+)

2. **Installation:**
   - Run installer as Administrator
   - Choose "Add Anaconda to PATH" option
   - Verify installation:
     ```cmd
     conda --version
     ```

### 4. Git for Windows Installation

1. **Download Git:**
   - Visit [Git for Windows](https://git-scm.com/download/win)
   - Download and run installer

2. **Configuration:**
   ```cmd
   git config --global user.name "Your Name"
   git config --global user.email "your.email@example.com"
   ```

### 5. Visual Studio Build Tools Installation

1. **Download Build Tools:**
   - Visit [Visual Studio Tools](https://visualstudio.microsoft.com/downloads/#build-tools-for-visual-studio-2022)
   - Download "Build Tools for Visual Studio 2022"

2. **Installation:**
   - Run installer as Administrator
   - Select "C++ build tools" workload
   - Include Windows 10/11 SDK

## Environment Setup

### Create Project Structure

```cmd
mkdir C:\cv-pipeline
cd C:\cv-pipeline
mkdir repos environments logs
```

### Conda Environment Creation

Create separate environments for each component to avoid version conflicts:

```cmd
# DROID-SLAM Environment (PyTorch 2.4.0, CUDA 12.1)
conda create -n droid-slam python=3.9 -y
conda activate droid-slam

# PromptHMR Environment (PyTorch 2.6.0, CUDA 12.6)
conda create -n prompthmr python=3.10 -y
conda activate prompthmr

# WHAC Environment (PyTorch 2.4.0, CUDA 12.1)
conda create -n whac python=3.9 -y
conda activate whac

# HybrIK Environment (PyTorch 1.9.1, CUDA 11.1)
conda create -n hybrik python=3.7 -y
conda activate hybrik
```

## Component Installation

### DROID-SLAM Installation

```cmd
conda activate droid-slam
cd C:\cv-pipeline\repos

# Clone repository
git clone https://github.com/milesdrift/DROID-SLAM.git
cd DROID-SLAM
git submodule update --init --recursive

# Install PyTorch 2.4.0 with CUDA 12.1
pip install torch==2.4.0 torchvision==0.19.0 torchaudio==2.4.0 --index-url https://download.pytorch.org/whl/cu121

# Install dependencies
pip install -r requirements.txt
pip install opencv-python-headless matplotlib tqdm

# Build the extension
python setup.py build_ext --inplace

# Download pretrained models
mkdir models
cd models
wget https://github.com/milesdrift/DROID-SLAM/releases/download/v1.0/droid-slam-models.zip
tar -xf droid-slam-models.zip
cd ..

# Validate installation
python demo.py --model models/droid-slam.ckpt
```

### PromptHMR Installation

```cmd
conda activate prompthmr
cd C:\cv-pipeline\repos

# Clone repository
git clone https://github.com/nkolot/SPIN.git PromptHMR
cd PromptHMR

# Install PyTorch 2.6.0 with CUDA 12.6
pip install torch==2.6.0 torchvision==0.21.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cu126

# Run installation script with world-video flag
bash install.sh --world-video

# Download SMPL-X models
mkdir models
cd models
# Follow instructions at https://smpl-x.is.tue.mpg.de/ to download models
wget [SMPL-X_MODEL_URL]
cd ..

# Test single image demo
python demo.py --img_path path/to/image.jpg
```

### WHAC Installation

```cmd
conda activate whac
cd C:\cv-pipeline\repos

# Clone repository
git clone https://github.com/ahmedosman/WHAC.git
cd WHAC

# Install PyTorch 2.4.0 with CUDA 12.1
pip install torch==2.4.0 torchvision==0.19.0 torchaudio==2.4.0 --index-url https://download.pytorch.org/whl/cu121

# Install dependencies
pip install -r requirements.txt
pip install smplx

# Download pretrained models
mkdir models
cd models
wget https://huggingface.co/ahmedosman/WHAC/resolve/main/whac_model.pt
cd ..

# Validate inference pipeline
python inference.py --model_path models/whac_model.pt --input_path path/to/smplx/params
```

### HybrIK Installation

```cmd
conda activate hybrik
cd C:\cv-pipeline\repos

# Clone repository
git clone https://github.com/Jeff-sjtu/HybrIK.git
cd HybrIK

# Install PyTorch 1.9.1 with CUDA 11.1
pip install torch==1.9.1+cu111 torchvision==0.10.1+cu111 torchaudio==0.9.1 -f https://download.pytorch.org/whl/torch_stable.html

# Install visualization dependencies
pip install pytorch3d

# Install dependencies
pip install -r requirements.txt

# Download pretrained models
mkdir models
cd models
wget https://github.com/Jeff-sjtu/HybrIK/releases/download/v1.0/hybrik_model.pt
cd ..

# Test video processing pipeline
python demo.py --video_path path/to/video.mp4
```

## Environment Switching

### Activation Scripts

Create batch files for easy environment switching:

**activate_droid-slam.bat:**
```batch
@echo off
call conda activate droid-slam
echo Activated DROID-SLAM environment
cmd /k
```

**activate_prompthmr.bat:**
```batch
@echo off
call conda activate prompthmr
echo Activated PromptHMR environment
cmd /k
```

**activate_whac.bat:**
```batch
@echo off
call conda activate whac
echo Activated WHAC environment
cmd /k
```

**activate_hybrik.bat:**
```batch
@echo off
call conda activate hybrik
echo Activated HybrIK environment
cmd /k
```

## Validation and Testing

### GPU Utilization Testing

Test CUDA availability in each environment:

```cmd
# Test in DROID-SLAM environment
conda activate droid-slam
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}'); print(f'GPU count: {torch.cuda.device_count()}')"

# Test in PromptHMR environment
conda activate prompthmr
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}'); print(f'GPU count: {torch.cuda.device_count()}')"

# Test in WHAC environment
conda activate whac
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}'); print(f'GPU count: {torch.cuda.device_count()}')"

# Test in HybrIK environment
conda activate hybrik
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}'); print(f'GPU count: {torch.cuda.device_count()}')"
```

### Integration Testing

Run the complete pipeline validation:

```cmd
cd C:\cv-pipeline
python validate_pipeline.py --video_path path/to/breakdancing/video.mp4
```

## Troubleshooting

### Common Windows Issues

1. **Path separator issues:**
   - Use Git Bash for scripts with Unix paths
   - Replace forward slashes with backslashes in Windows Command Prompt
   - Use double backslashes in Python scripts on Windows

2. **Compilation errors:**
   - Ensure Visual Studio Build Tools are installed
   - Use pre-compiled wheels when available
   - Try different CUDA versions if compilation fails

3. **DLL errors:**
   - Add CUDA paths to system environment variables:
     - `C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.1\bin`
     - `C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.1\libnvvp`

4. **Memory issues:**
   - Close unnecessary applications
   - Reduce batch sizes in demo scripts
   - Monitor GPU usage with `nvidia-smi`

### Environment Variables

Add these to your Windows environment variables:

```
CUDA_HOME=C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.1
CUDA_PATH=%CUDA_HOME%
PATH=%CUDA_HOME%\bin;%CUDA_HOME%\libnvvp;%PATH%
```

### Getting Help

- Check the logs in `C:\cv-pipeline\logs\` for detailed error messages
- Refer to individual project GitHub issues for component-specific problems
- Join the project Discord for community support

## Next Steps

After completing the setup:

1. Run the validation scripts to ensure all components work
2. Test with sample breakdancing videos
3. Experiment with different pipeline configurations
4. Check the project documentation for advanced usage

For detailed API documentation and examples, see the project README.md.