@echo off
echo Activating DROID-SLAM environment...

REM Check if conda is available
where conda >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Conda not found. Please install Anaconda/Miniconda first.
    pause
    exit /b 1
)

REM Try to activate the environment
call conda activate droid-slam
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to activate droid-slam environment.
    echo Please run setup_environments.bat first.
    pause
    exit /b 1
)

echo ✓ DROID-SLAM environment activated

REM Validate environment
echo Validating DROID-SLAM environment...
python -c "
import sys
try:
    import torch
    import moderngl
    import lietorch
    print('✓ Core dependencies available')
    print(f'  PyTorch: {torch.__version__}')
    print(f'  CUDA available: {torch.cuda.is_available()}')
except ImportError as e:
    print(f'✗ Validation failed: {e}')
    print('Please run: setup_update_existing.bat')
    sys.exit(1)
" 2>nul

if %ERRORLEVEL% NEQ 0 (
    echo ⚠ Environment validation failed - some dependencies may be missing
    echo Run: validation\validate_droid_slam.py for detailed check
) else (
    echo ✓ Environment validation passed
)

echo.
echo DROID-SLAM Environment Ready:
echo =============================
echo.
echo Repository location:
echo   repos\DROID-SLAM\
echo.
echo Quick commands:
echo - Check environment: python validation\validate_droid_slam.py
echo - Check GPU: python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}, Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"CPU\"}')"
echo - Run demo: python repos\DROID-SLAM\demo.py --model models\droid-slam.ckpt --imagedir path/to/images
echo.
echo Troubleshooting:
echo - If imports fail: run setup_update_existing.bat
echo - Check build logs: repos\DROID-SLAM\build_log.txt (if exists)
echo.
cmd /k