@echo off
echo Setting up Windows CV Pipeline environments...
echo.

REM Check if conda is available
conda --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Conda not found. Please install Anaconda/Miniconda first.
    pause
    exit /b 1
)
echo ✓ Conda found

REM Check for Visual Studio Build Tools
echo Checking for Visual Studio Build Tools...
where cl >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: Visual Studio Build Tools not found in PATH.
    echo Please install Visual Studio Build Tools 2019 or later with:
    echo   - C++ build tools
    echo   - Windows 10 SDK
    echo   - CMake tools
    echo.
    echo You can install from: https://visualstudio.microsoft.com/visual-cpp-build-tools/
    echo.
    set /p continue="Continue anyway? (y/n): "
    if /i not "%continue%"=="y" (
        pause
        exit /b 1
    )
) else (
    echo ✓ Visual Studio Build Tools found
)

REM Check CUDA driver version
echo Checking CUDA driver...
nvidia-smi >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: nvidia-smi not found. Please install NVIDIA drivers.
    echo Required: CUDA 12.1 compatible drivers (version 527.41+)
    echo.
    set /p continue="Continue anyway? (y/n): "
    if /i not "%continue%"=="y" (
        pause
        exit /b 1
    )
) else (
    echo ✓ NVIDIA drivers found
    nvidia-smi | findstr "CUDA Version"
)

REM Check conda-build for Windows packages
echo Checking for conda-build...
conda list conda-build | findstr "con" >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo Installing conda-build for Windows package compatibility...
    conda install -n base conda-build -y
    if %ERRORLEVEL% NEQ 0 (
        echo WARNING: conda-build installation failed
    ) else (
        echo ✓ conda-build installed
    )
) else (
    echo ✓ conda-build found
)

echo.

REM Create/update conda environments using YAML files
echo Creating DROID-SLAM environment (Python 3.9, PyTorch 2.4.0, CUDA 12.1)...
conda env create -f environments\droid-slam.yml --force
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to create droid-slam environment from YAML
    pause
    exit /b 1
)
echo ✓ DROID-SLAM environment created

echo Creating PromptHMR environment (Python 3.11, PyTorch 2.4.0, CUDA 12.1)...
conda env create -f environments\prompthmr.yml --force
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to create prompthmr environment from YAML
    pause
    exit /b 1
)
echo ✓ PromptHMR environment created

echo Creating WHAC environment (Python 3.9, PyTorch 2.4.0, CUDA 12.1)...
conda env create -f environments\whac.yml --force
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to create whac environment from YAML
    pause
    exit /b 1
)
echo ✓ WHAC environment created

echo Creating HybrIK environment (Python 3.9, PyTorch 2.4.0, CUDA 12.1)...
conda env create -f environments\hybrik.yml --force
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to create hybrik environment from YAML
    pause
    exit /b 1
)
echo ✓ HybrIK environment created

echo.
echo All conda environments created successfully!
echo.
echo Environment details:
conda env list
echo.
echo Next steps:
echo 1. Run setup_update_existing.bat to update existing environments
echo 2. Run component-specific installation scripts
echo 3. Download pretrained models
echo 4. Run validation scripts
echo.
pause