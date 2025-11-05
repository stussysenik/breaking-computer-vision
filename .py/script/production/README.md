# Production Windows CV Pipeline Setup

This directory contains production-grade scripts for setting up the computer vision pipeline on Windows machines with NVIDIA GPU support. All scripts use **PowerShell execution** for reliable Windows compatibility.

## 🎯 Components

- **DROID-SLAM**: Visual SLAM system with moderngl and lietorch
- **PromptHMR**: Human mesh recovery with detectron2-windows and SAM2
- **WHAC**: Whole-body human motion capture with SMPL-X and PyRender
- **HybrIK**: Hybrid inverse kinematics with PyTorch3D and biomechanical constraints

## 📁 Directory Structure

```
production/
├── README.md                    # This file - Main entry point
├── setup_update_existing.bat   # ⭐ UPDATE EXISTING environments (start here)
├── setup/                      # Environment and component setup
│   ├── setup_environments.bat  # Create fresh conda environments
│   └── install_components/     # Individual component installers
├── environments/               # Conda environment configurations (YAML)
├── activate/                   # Environment activation scripts with validation
├── validation/                 # YML-aware testing and validation scripts
├── backups/                    # Environment backups (created automatically)
└── repos/                      # GitHub repositories (created during setup)
```

## 🚀 PowerShell Quick Start

### **IMPORTANT: PowerShell Execution Required**

All commands must be run in **PowerShell**, not cmd or bash. Run from directory:
```
.py\script\production\
```

### 🔄 **Updating Existing Environments (Recommended)**

If you already have conda environments:
```powershell
# From .py\script\production\ directory
.\setup_update_existing.bat
```

### 🆕 **Fresh Environment Setup**

If you need completely new environments:
```powershell
# From .py\script\production\ directory
.\setup\setup_environments.bat
```

### ✅ **Validation and Testing**

After setup completes:
```powershell
# Run comprehensive validation
python validation\validate_all.py

# Test individual components
python validation\validate_droid_slam.py
python validation\validate_prompthmr.py
python validation\validate_hybrik.py
python validation\validate_whac.py
```

## 🛠️ Requirements

### **System Requirements**
- **Windows 10/11** (x64)
- **NVIDIA GPU** with CUDA 12.1+ support
- **CUDA Drivers** version 527.41+ for CUDA 12.1

### **Software Requirements**
- **Anaconda/Miniconda** (latest version)
- **Visual Studio Build Tools 2019+** with:
  - C++ build tools
  - Windows 10 SDK
  - CMake tools
- **Git** for Windows
- **PowerShell** (built into Windows)

### **Installation Links**
- Visual Studio Build Tools: https://visualstudio.microsoft.com/visual-cpp-build-tools/
- CUDA Drivers: https://www.nvidia.com/Download/index.aspx
- Miniconda: https://docs.conda.io/en/latest/miniconda.html

## 🔧 Usage

### **Environment Activation**
```powershell
# From .py\script\production\ directory
.\activate\activate_droid-slam.bat    # DROID-SLAM environment
.\activate\activate_prompthmr.bat    # PromptHMR environment
.\activate\activate_hybrik.bat       # HybrIK environment
.\activate\activate_whac.bat          # WHAC environment
```

### **Environment Details**
- **droid-slam**: Python 3.9, PyTorch 2.4.0, CUDA 12.1, moderngl, lietorch, torch-scatter
- **prompthmr**: Python 3.11, PyTorch 2.4.0, CUDA 12.1, detectron2-windows, SAM2, SMPL-X
- **whac**: Python 3.9, PyTorch 2.4.0, CUDA 12.1, pycocotools-windows, SMPL-X, PyRender
- **hybrik**: Python 3.9, PyTorch 2.4.0, CUDA 12.1, PyTorch3D (source), pycocotools-windows

## 📋 Model Downloads

### **Automatic Downloads**
Some models are downloaded automatically during setup.

### **Manual Downloads Required**
- **PromptHMR SMPL-X models**: Register at https://smpl-x.is.tue.mpg.de/
- **WHAC models**: Download from https://huggingface.co/ahmedosman/WHAC
- **HybrIK models**: Download from GitHub releases

### **Model Placement**
Place downloaded models in:
```
repos/[COMPONENT]/models/
```

## 🔍 Troubleshooting

### **Common Issues**

#### **Build Failures**
```powershell
# Clean and retry
conda clean --all
pip install --upgrade setuptools wheel
```

#### **CUDA Issues**
```powershell
# Check CUDA status
nvidia-smi
python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}, Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"CPU\"}')"
```

#### **Environment Rollback**
```powershell
# Restore from backup (automatic backups created during setup)
conda env create -f backups\env_backups_[TIMESTAMP]\[COMPONENT]_backup.yml
```

### **Getting Help**
1. Check validation output: `python validation\validate_all.py`
2. Review setup logs in `backups\setup_progress_[TIMESTAMP].txt`
3. Check component-specific build logs in `repos\[COMPONENT]\`

## 📚 Advanced Usage

### **PowerShell Script Execution**
All batch files are PowerShell-compatible. For PowerShell scripts:
```powershell
# Execution policy (run once if needed)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Run scripts
.\script_name.ps1
```

### **Development Workflow**
```powershell
# Activate environment
.\activate\activate_[component].bat

# Run component
python repos\[COMPONENT]\demo.py --help

# Validate environment
python validation\validate_[component].py
```

## 🔬 Validation Features

### **YML-Aware Validation**
The validation system automatically:
- Reads YAML requirements from `environments/*.yml`
- Verifies all dependencies are installed
- Tests functional capabilities
- Provides detailed error reporting

### **Component-Specific Testing**
- **DROID-SLAM**: Tests moderngl, lietorch, torch-scatter, CUDA functionality
- **PromptHMR**: Tests detectron2-windows, SAM2, SMPL-X integration
- **HybrIK**: Tests PyTorch3D, biomechanical constraints, scientific computing
- **WHAC**: Tests SMPL-X, whole-body motion capture, PyRender

## 🚨 Safety Features

### **Automatic Backups**
- Environment exports before updates
- Progress tracking logs
- Rollback capabilities

### **Error Handling**
- Graceful failure handling
- Detailed error messages
- Troubleshooting guidance

### **Dry-Run Support**
- Preview changes before applying
- User confirmation for major operations
- Safe environment updates

---

**🎉 Ready to dance!** Once setup is complete and validation passes, you can proceed to analyze dancing videos with your CV pipeline.