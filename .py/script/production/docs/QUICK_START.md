# Windows CV Pipeline Production Scripts

This directory contains production-ready scripts for setting up and managing the Windows computer vision pipeline for breakdancing physics analysis.

## 🚀 Quick Start

### Prerequisites
- Windows 10/11 (64-bit)
- NVIDIA GPU with CUDA support
- Anaconda/Miniconda installed
- Git for Windows
- Visual Studio Build Tools 2019/2022

### One-Click Setup
```cmd
# Run the complete setup
cd .py/script/production
scripts/install_all_components.bat
```

### Manual Setup Steps

1. **Setup Environments**
   ```cmd
   scripts/setup_environments.bat
   ```

2. **Install Individual Components**
   ```cmd
   scripts/install_droid-slam.bat
   scripts/install_prompthmr.bat
   scripts/install_whac.bat
   scripts/install_hybrik.bat
   ```

3. **Validate Installation**
   ```cmd
   validate_pipeline.py
   ```

## 📁 Directory Structure

```
production/
├── README_WINDOWS_SETUP.md    # This file
├── WINDOWS_SETUP.md           # Comprehensive setup guide
├── validate_pipeline.py       # Main validation script
├── activate_*.bat             # Environment activation scripts
├── docs/
│   └── WINDOWS_TROUBLESHOOTING.md  # Troubleshooting guide
├── scripts/
│   ├── setup_environments.bat       # Create conda environments
│   ├── install_all_components.bat   # Install all components
│   ├── install_droid-slam.bat       # DROID-SLAM installation
│   ├── install_prompthmr.bat        # PromptHMR installation
│   ├── install_whac.bat             # WHAC installation
│   ├── install_hybrik.bat           # HybrIK installation
│   └── test_integration.py          # Integration testing
├── models/                     # Downloaded model files (created during setup)
├── repos/                      # Git repositories (created during setup)
└── environments/               # Conda environments (managed by conda)
```

## 🔄 Environment Management

### Activation Scripts
Each component has a dedicated activation script:

```cmd
# DROID-SLAM (PyTorch 2.4.0, CUDA 12.1)
activate_droid-slam.bat

# PromptHMR (PyTorch 2.6.0, CUDA 12.6)
activate_prompthmr.bat

# WHAC (PyTorch 2.4.0, CUDA 12.1)
activate_whac.bat

# HybrIK (PyTorch 1.9.1, CUDA 11.1)
activate_hybrik.bat
```

### Component Specifications

| Component | PyTorch Version | CUDA Version | Purpose |
|-----------|----------------|--------------|---------|
| DROID-SLAM | 2.4.0 | 12.1 | Camera trajectory estimation |
| PromptHMR | 2.6.0 | 12.6 | SMPL-X parameter extraction |
| WHAC | 2.4.0 | 12.1 | Scale estimation and world coordinates |
| HybrIK | 1.9.1 | 11.1 | Pose refinement with biomechanical constraints |

## 🧪 Testing and Validation

### Component Validation
Each installation script includes validation tests that verify:
- ✅ Environment activation
- ✅ CUDA availability
- ✅ Module imports
- ✅ Model accessibility
- ✅ Demo script functionality

### Integration Testing
```cmd
# Run complete integration test
python scripts/test_integration.py

# Run specific tests
python scripts/test_integration.py --test environment
python scripts/test_integration.py --test cuda
python scripts/test_integration.py --test pipeline
```

### Pipeline Validation
```cmd
# Full pipeline validation
python validate_pipeline.py

# With specific video
python validate_pipeline.py --video_path path/to/video.mp4

# Verbose output
python validate_pipeline.py --verbose
```

## 🔧 Configuration

### Model Locations
- **DROID-SLAM**: `repos/DROID-SLAM/models/`
- **PromptHMR**: `repos/PromptHMR/models/`
- **WHAC**: `repos/WHAC/models/`
- **HybrIK**: `repos/HybrIK/models/`

### Manual Model Downloads
Some models require manual download due to licensing:

1. **PromptHMR/SMPL-X**: Register at https://smpl-x.is.tue.mpg.de/
2. **DROID-SLAM**: Download from GitHub releases
3. **WHAC**: Download from Hugging Face
4. **HybrIK**: Download from GitHub releases

## 🛠️ Usage Examples

### DROID-SLAM
```cmd
activate_droid-slam.bat
python repos/DROID-SLAM/demo.py --model models/droid-slam.ckpt --imagedir path/to/images
```

### PromptHMR
```cmd
activate_prompthmr.bat
python repos/PromptHMR/demo.py --img_path path/to/image.jpg
```

### WHAC
```cmd
activate_whac.bat
python repos/WHAC/inference.py --model_path models/whac_model.pt --input_path path/to/smplx/params
```

### HybrIK
```cmd
activate_hybrik.bat
python repos/HybrIK/demo.py --video_path path/to/video.mp4
```

## 🔍 Troubleshooting

### Common Issues
1. **CUDA not available**: Check NVIDIA drivers and CUDA toolkit installation
2. **Environment activation fails**: Ensure conda is in PATH and properly initialized
3. **Module import errors**: Verify component installation and model downloads
4. **Compilation failures**: Install Visual Studio Build Tools

### Getting Help
- Check `docs/WINDOWS_TROUBLESHOOTING.md` for detailed solutions
- Review log files in `logs/` directory
- Check individual project GitHub issues
- Run validation scripts for diagnostic information

## 📊 System Requirements

### Minimum Requirements
- **OS**: Windows 10/11 (64-bit)
- **GPU**: GTX 1060 or equivalent
- **RAM**: 16GB
- **Storage**: 100GB free space
- **Python**: 3.7+ (managed by conda)

### Recommended Requirements
- **GPU**: RTX 2070 or higher
- **RAM**: 32GB
- **Storage**: 200GB+ SSD
- **CUDA**: 12.1+ (with appropriate drivers)

## 🚨 Important Notes

### Environment Isolation
Each component uses a separate conda environment to avoid version conflicts. Always use the appropriate activation script before working with a component.

### Model Licensing
Some models (especially SMPL-X) require academic registration and have specific licensing terms. Ensure compliance with all licensing requirements.

### Windows Path Handling
- Use backslashes `\` for Windows paths in Command Prompt
- Use forward slashes `/` for Git Bash
- Python scripts handle path conversion automatically

### Performance Optimization
- Use GPU acceleration when available
- Monitor GPU usage with `nvidia-smi`
- Adjust batch sizes for memory constraints
- Use mixed precision if supported

## 🔄 Updates and Maintenance

### Updating Components
```cmd
# Update individual component repositories
cd repos/DROID-SLAM
git pull origin main
git submodule update --init --recursive

# Reinstall if dependencies change
conda activate droid-slam
pip install -r requirements.txt --upgrade
```

### Cleaning Up
```cmd
# Remove conda environments (if needed)
conda env remove -n droid-slam
conda env remove -n prompthmr
conda env remove -n whac
conda env remove -n hybrik

# Clear logs
del /Q logs\*
```

## 📚 Additional Resources

- [CUDA Toolkit Documentation](https://docs.nvidia.com/cuda/)
- [PyTorch Installation Guide](https://pytorch.org/get-started/locally/)
- [Anaconda Documentation](https://docs.anaconda.com/)
- [Windows Subsystem for Linux](https://docs.microsoft.com/en-us/windows/wsl/) (alternative approach)

## 🤝 Contributing

When contributing to this setup:
1. Test on fresh Windows installation
2. Verify all activation scripts work
3. Update documentation accordingly
4. Test with different GPU/CUDA configurations
5. Update validation scripts for new features

---

**Last Updated**: November 2025
**Compatible With**: Windows 10/11, CUDA 11.1-12.6, PyTorch 1.9.1-2.6.0
**Maintained By**: Computer Vision Pipeline Team