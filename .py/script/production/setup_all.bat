@echo off
echo ========================================
echo Windows CV Pipeline Setup Script
echo ========================================
echo.

:: Check if conda is available
where conda >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Conda not found. Please install Anaconda or Miniconda first.
    echo See docs/QUICK_START.md for installation instructions.
    pause
    exit /b 1
)

echo Checking CUDA availability...
nvidia-smi >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: NVIDIA driver not detected. Please ensure CUDA-compatible GPU is installed.
    echo See docs/TROUBLESHOOTING.md for CUDA setup help.
    pause
)

echo.
echo Step 1: Creating conda environments...
echo.

:: Run environment setup
call setup\setup_environments.bat
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to create environments
    pause
    exit /b 1
)

echo.
echo Step 2: Installing components...
echo.

:: Install DROID-SLAM
echo [1/4] Installing DROID-SLAM...
call setup\install_components\install_droid-slam.bat
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: DROID-SLAM installation failed. Check logs above.
)

:: Install PromptHMR
echo [2/4] Installing PromptHMR...
call setup\install_components\install_prompthmr.bat
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: PromptHMR installation failed. Check logs above.
)

:: Install WHAC
echo [3/4] Installing WHAC...
call setup\install_components\install_whac.bat
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: WHAC installation failed. Check logs above.
)

:: Install HybrIK
echo [4/4] Installing HybrIK...
call setup\install_components\install_hybrik.bat
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: HybrIK installation failed. Check logs above.
)

echo.
echo ========================================
echo Setup completed!
echo ========================================
echo.
echo Next steps:
echo 1. Test installations: validation\validate_all.bat
echo 2. Activate environments: activate\activate_[component].bat
echo 3. Read documentation: docs\ folder
echo.
echo Note: Some components may have failed installation.
echo Check individual component setup guides in docs/ for troubleshooting.
echo.
pause