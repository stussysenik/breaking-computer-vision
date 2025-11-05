# Project Structure Overview

```
production/
├── README.md                           # Main project documentation
├── setup_all.bat                       # Automated setup script
├── validate_all.bat                    # Complete validation script
│
├── environments/                       # Conda environment configurations
│   ├── droid-slam.yml                  # DROID-SLAM environment
│   ├── prompthmr.yml                   # PromptHMR environment
│   ├── whac.yml                        # WHAC environment
│   └── hybrik.yml                      # HybrIK environment
│
├── scripts/                           # Setup and utility scripts
│   └── activate_environments.bat      # Environment activation menu
│
├── models/                            # Pretrained model storage
│   ├── droid-slam/                    # DROID-SLAM models
│   ├── prompthmr/                     # PromptHMR models
│   ├── whac/                          # WHAC models
│   └── hybrik/                        # HybrIK models
│
├── data/                              # Sample and test data
│   ├── images/                        # Test images
│   ├── videos/                        # Test videos
│   └── configs/                       # Configuration files
│
├── validation/                        # Validation and testing scripts
│   ├── validate_droid_slam.py         # DROID-SLAM validation
│   ├── validate_prompthmr.py          # PromptHMR validation
│   ├── validate_whac.py               # WHAC validation
│   ├── validate_hybrik.py             # HybrIK validation
│   └── validate_all.py                # Complete pipeline validation
│
└── docs/                              # Documentation
    ├── windows-setup-guide.md         # Windows setup instructions
    ├── troubleshooting.md             # Common issues and solutions
    ├── project-structure.md           # This file
    ├── droid-slam-setup.md            # DROID-SLAM specific setup
    ├── prompthmr-setup.md             # PromptHMR specific setup
    ├── whac-setup.md                  # WHAC specific setup
    └── hybrik-setup.md                # HybrIK specific setup
```

## Component Details

### DROID-SLAM
- **Environment**: `droid-slam`
- **PyTorch**: 2.4.0 with CUDA 12.1
- **Python**: 3.9
- **Key Dependencies**: OpenCV, NumPy, Matplotlib

### PromptHMR
- **Environment**: `prompthmr`
- **PyTorch**: 2.6.0 with CUDA 12.6
- **Python**: 3.10
- **Key Dependencies**: Transformers, Diffusers, HuggingFace Hub

### WHAC
- **Environment**: `whac`
- **PyTorch**: 2.4.0 with CUDA 12.1
- **Python**: 3.9
- **Key Dependencies**: Scikit-learn, Pandas, TorchMetrics

### HybrIK
- **Environment**: `hybrik`
- **PyTorch**: 1.9.1 with CUDA 11.1
- **Python**: 3.8
- **Key Dependencies**: PyTorch3D, Open3D, SMPL-X

## Usage Patterns

### Development Workflow
1. Run `setup_all.bat` for initial installation
2. Use `scripts/activate_environments.bat` to switch environments
3. Develop in specific conda environments
4. Validate with `validate_all.bat`

### Testing Workflow
1. Run individual component validations
2. Test with sample data in `data/` directory
3. Run complete pipeline validation
4. Check documentation for troubleshooting

### Production Deployment
1. Ensure all validations pass
2. Download required models to `models/` directory
3. Configure environment variables
4. Test with real data
5. Monitor performance and resource usage

## Environment Variables

Set these variables for optimal performance:

```cmd
# CUDA settings
set CUDA_VISIBLE_DEVICES=0
set TORCH_CUDA_ARCH_LIST="8.0;8.6;8.9;9.0"

# Model paths
set SMPLX_MODEL_DIR=%CD%\models\smplx
set HUGGINGFACE_CACHE_DIR=%CD%\models\huggingface

# Performance
set OMP_NUM_THREADS=4
```

## Best Practices

### Development
- Use isolated conda environments for each component
- Keep environments clean with minimal dependencies
- Validate installations after any updates
- Use virtual environments for Python packages when possible

### Performance
- Monitor GPU usage with `nvidia-smi`
- Use appropriate batch sizes for available memory
- Enable mixed precision when supported
- Profile performance bottlenecks

### Maintenance
- Regularly update dependencies
- Clean conda cache: `conda clean --all`
- Backup model configurations
- Document any custom modifications

## Security Considerations

- Keep model files secure and backed up
- Validate input data before processing
- Use proper authentication for model downloads
- Monitor resource usage to prevent abuse