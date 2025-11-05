@echo off
echo Installing DROID-SLAM with PyTorch 2.4.0 and CUDA 12.1...
echo.

REM Activate conda environment
call conda activate droid-slam
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to activate droid-slam environment
    echo Please run setup_environments.bat first
    pause
    exit /b 1
)

echo ✓ DROID-SLAM environment activated

REM Create repos directory if it doesn't exist
if not exist "..\..\repos" mkdir "..\..\repos"
cd "..\..\repos"

REM Clone DROID-SLAM repository
if not exist "DROID-SLAM" (
    echo Cloning DROID-SLAM repository from official source...
    git clone https://github.com/princeton-vl/DROID-SLAM.git
    if %ERRORLEVEL% NEQ 0 (
        echo ERROR: Failed to clone DROID-SLAM repository
        pause
        exit /b 1
    )
    echo ✓ DROID-SLAM repository cloned
) else (
    echo ✓ DROID-SLAM repository already exists
)

cd DROID-SLAM

REM Initialize submodules
echo Initializing submodules...
git submodule update --init --recursive
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to initialize submodules
    pause
    exit /b 1
)
echo ✓ Submodules initialized

REM Install PyTorch 2.4.0 with CUDA 12.1
echo Installing PyTorch 2.4.0 with CUDA 12.1...
pip install torch==2.4.0 torchvision==0.19.0 torchaudio==2.4.0 --index-url https://download.pytorch.org/whl/cu121
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to install PyTorch
    pause
    exit /b 1
)
echo ✓ PyTorch 2.4.0 installed

REM Install dependencies
echo Installing additional dependencies...
pip install opencv-python-headless matplotlib tqdm pillow
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to install additional dependencies
    pause
    exit /b 1
)
echo ✓ Additional dependencies installed

REM Install requirements if exists
if exist "requirements.txt" (
    echo Installing requirements.txt...
    pip install -r requirements.txt
    if %ERRORLEVEL% NEQ 0 (
        echo WARNING: Some requirements.txt dependencies may have failed
    )
    echo ✓ requirements.txt processed
)

REM Build the extension with enhanced error handling
echo Building DROID-SLAM extensions...
set DISTUTILS_USE_SDK=1
set MSSdk=1

REM Create installation log
echo Starting DROID-SLAM extension build at %date% %time% > build_log.txt

python setup.py build_ext --inplace >> build_log.txt 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: Extension build may have failed, checking build log...
    type build_log.txt | findstr /i "error"

    echo Trying alternative method...
    pip install -e . >> build_log.txt 2>&1
    if %ERRORLEVEL% NEQ 0 (
        echo ERROR: Failed to build DROID-SLAM extensions
        echo Check build_log.txt for detailed error information
        echo.
        echo Troubleshooting steps:
        echo 1. Ensure Visual Studio Build Tools are installed
        echo 2. Check CUDA compatibility
        echo 3. Try: conda clean --all
        echo 4. Try: pip install --upgrade setuptools wheel
        echo.
        pause
        exit /b 1
    )
) else (
    echo ✓ DROID-SLAM extensions built successfully
    del build_log.txt 2>nul
)

REM Create models directory
if not exist "models" mkdir models

REM Download pretrained models
echo Downloading pretrained models...
cd models

REM Try to download models (provide manual download instructions if automatic fails)
echo Attempting to download DROID-SLAM models...
curl -L -o droid-slam-models.zip https://github.com/milesdrift/DROID-SLAM/releases/download/v1.0/droid-slam-models.zip 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Automatic download failed. Please manually download models:
    echo 1. Visit: https://github.com/milesdrift/DROID-SLAM/releases
    echo 2. Download droid-slam-models.zip
    echo 3. Extract to: repos\DROID-SLAM\models\
    echo.
) else (
    echo Extracting models...
    tar -xf droid-slam-models.zip
    if %ERRORLEVEL% NEQ 0 (
        echo Warning: Could not extract models automatically
        echo Please extract droid-slam-models.zip manually
    )
)

cd ..

REM Validate installation
echo Validating DROID-SLAM installation...
python -c "
import torch
import sys
sys.path.append('.')
try:
    from droid import Droid
    print('✓ DROID-SLAM modules imported successfully')
except ImportError as e:
    print(f'✗ DROID-SLAM import failed: {e}')
    sys.exit(1)

if torch.cuda.is_available():
    print(f'✓ CUDA available: {torch.cuda.get_device_name(0)}')
else:
    print('⚠ CUDA not available, will use CPU (much slower)')
"

if %ERRORLEVEL% NEQ 0 (
    echo WARNING: DROID-SLAM validation had issues
)

REM Test demo script if available
if exist "demo.py" (
    echo Testing demo script help...
    python demo.py --help >nul 2>&1
    if %ERRORLEVEL% EQU 0 (
        echo ✓ Demo script is accessible
    ) else (
        echo ⚠ Demo script may have issues (this is normal without models)
    )
)

echo.
echo 🎉 DROID-SLAM installation completed!
echo.
echo Next steps:
echo 1. Download models manually if automatic download failed
echo 2. Run: python demo.py --model models/droid-slam.ckpt --imagedir path/to/images
echo 3. Use activate_droid-slam.bat to activate this environment
echo.
pause