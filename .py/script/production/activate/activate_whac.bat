@echo off
echo Activating WHAC environment...

REM Check if conda is available
where conda >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Conda not found. Please install Anaconda/Miniconda first.
    pause
    exit /b 1
)

REM Try to activate the environment
call conda activate whac
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to activate whac environment.
    echo Please run setup_environments.bat first.
    pause
    exit /b 1
)

echo ✓ WHAC environment activated

REM Validate environment
echo Validating WHAC environment...
python -c "
import sys
try:
    import torch
    import numpy as np
    print('✓ Core dependencies available')
    print(f'  PyTorch: {torch.__version__}')
    print(f'  NumPy: {np.__version__}')
    print(f'  CUDA available: {torch.cuda.is_available()}')

    # Test SMPL-X if available
    try:
        import smplx
        print(f'  SMPL-X: {smplx.__version__}')
    except ImportError:
        print('  SMPL-X: Not available (critical for WHAC)')

    # Test PyRender if available
    try:
        import pyrender
        print(f'  PyRender: {pyrender.__version__}')
    except ImportError:
        print('  PyRender: Not available (optional)')

except ImportError as e:
    print(f'✗ Validation failed: {e}')
    print('Please run: setup_update_existing.bat')
    sys.exit(1)
" 2>nul

if %ERRORLEVEL% NEQ 0 (
    echo ⚠ Environment validation failed - some dependencies may be missing
    echo Run: validation\validate_whac.py for detailed check
) else (
    echo ✓ Environment validation passed
)

echo.
echo WHAC Environment Ready:
echo ======================
echo.
echo Repository location:
echo   repos\WHAC\
echo.
echo Model requirements:
echo - Download WHAC models from https://huggingface.co/ahmedosman/WHAC
echo - Place models in: repos\WHAC\models\
echo - SMPL-X models also required (see below)
echo.
echo Quick commands:
echo - Check environment: python validation\validate_whac.py
echo - Check GPU: python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}, Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"CPU\"}')"
echo - Run inference: python repos\WHAC\inference.py --model_path models/whac_model.pt --input_path path/to/smplx/params
echo - Test SMPL-X: python -c "import torch; beta = torch.zeros(10); body_pose = torch.zeros(63); print(f'SMPL-X params ready')"
echo.
echo Features:
echo - Whole-body human motion capture
echo - SMPL-X body model integration
echo - Hand and face tracking
echo - Temporal motion processing
echo.
echo Model Downloads:
echo - WHAC models: https://huggingface.co/ahmedosman/WHAC
echo - SMPL-X models: https://smpl-x.is.tue.mpg.de/ (requires registration)
echo.
echo Troubleshooting:
echo - If SMPL-X missing: Manual download required from official website
echo - If model loading fails: Check model file paths
echo - If imports fail: run setup_update_existing.bat
echo.
cmd /k