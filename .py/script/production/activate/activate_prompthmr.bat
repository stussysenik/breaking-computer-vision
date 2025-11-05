@echo off
echo Activating PromptHMR environment...

REM Check if conda is available
where conda >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Conda not found. Please install Anaconda/Miniconda first.
    pause
    exit /b 1
)

REM Try to activate the environment
call conda activate prompthmr
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to activate prompthmr environment.
    echo Please run setup_environments.bat first.
    pause
    exit /b 1
)

echo ✓ PromptHMR environment activated

REM Validate environment
echo Validating PromptHMR environment...
python -c "
import sys
try:
    import torch
    import detectron2
    from segment_anything import sam_model_registry
    print('✓ Core dependencies available')
    print(f'  PyTorch: {torch.__version__}')
    print(f'  Detectron2 available: True')
    print(f'  SAM2 available: True')
    print(f'  CUDA available: {torch.cuda.is_available()}')
except ImportError as e:
    print(f'✗ Validation failed: {e}')
    print('Please run: setup_update_existing.bat')
    sys.exit(1)
" 2>nul

if %ERRORLEVEL% NEQ 0 (
    echo ⚠ Environment validation failed - some dependencies may be missing
    echo Run: validation\validate_prompthmr.py for detailed check
) else (
    echo ✓ Environment validation passed
)

echo.
echo PromptHMR Environment Ready:
echo ===========================
echo.
echo Repository location:
echo   repos\PromptHMR\
echo.
echo Model requirements:
echo - SMPL-X models require registration at https://smpl-x.is.tue.mpg.de/
echo - Place models in: repos\PromptHMR\models\
echo.
echo Quick commands:
echo - Check environment: python validation\validate_prompthmr.py
echo - Check GPU: python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}, Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"CPU\"}')"
echo - Run demo: python repos\PromptHMR\demo.py --img_path path/to/image.jpg
echo.
echo Troubleshooting:
echo - If detectron2 fails: Windows compatibility issues expected
echo - If SMPL-X missing: Manual download required from official website
echo - If imports fail: run setup_update_existing.bat
echo.
cmd /k