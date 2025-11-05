@echo off
echo Activating HybrIK environment...

REM Check if conda is available
where conda >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Conda not found. Please install Anaconda/Miniconda first.
    pause
    exit /b 1
)

REM Try to activate the environment
call conda activate hybrik
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to activate hybrik environment.
    echo Please run setup_environments.bat first.
    pause
    exit /b 1
)

echo ✓ HybrIK environment activated

REM Validate environment
echo Validating HybrIK environment...
python -c "
import sys
try:
    import torch
    import scipy
    import numpy as np
    print('✓ Core dependencies available')
    print(f'  PyTorch: {torch.__version__}')
    print(f'  SciPy: {scipy.__version__}')
    print(f'  NumPy: {np.__version__}')
    print(f'  CUDA available: {torch.cuda.is_available()}')

    # Test PyTorch3D if available
    try:
        import pytorch3d
        print(f'  PyTorch3D: {pytorch3d.__version__}')
    except ImportError:
        print('  PyTorch3D: Not available (alternative visualization)')

except ImportError as e:
    print(f'✗ Validation failed: {e}')
    print('Please run: setup_update_existing.bat')
    sys.exit(1)
" 2>nul

if %ERRORLEVEL% NEQ 0 (
    echo ⚠ Environment validation failed - some dependencies may be missing
    echo Run: validation\validate_hybrik.py for detailed check
) else (
    echo ✓ Environment validation passed
)

echo.
echo HybrIK Environment Ready:
echo ========================
echo.
echo Repository location:
echo   repos\HybrIK\
echo.
echo Model requirements:
echo - Download pretrained models from GitHub releases
echo - Place models in: repos\HybrIK\models\
echo.
echo Quick commands:
echo - Check environment: python validation\validate_hybrik.py
echo - Check GPU: python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}, Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"CPU\"}')"
echo - Run demo: python repos\HybrIK\demo.py --video_path path/to/video.mp4
echo - Test biomechanics: python -c "import torch; import numpy as np; joints = torch.randn(1, 63); print(f'Joint parameters: {joints.shape}')"
echo.
echo Features:
echo - Human pose estimation with biomechanical constraints
echo - 3D mesh reconstruction
echo - Real-time processing capabilities
echo.
echo Troubleshooting:
echo - If PyTorch3D fails: Alternative visualization available
echo - If imports fail: run setup_update_existing.bat
echo - Build issues: Check Visual Studio Build Tools installation
echo.
cmd /k