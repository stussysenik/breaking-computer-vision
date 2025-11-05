@echo off
echo ========================================
echo Windows CV Pipeline - Install All Components
echo ========================================
echo.

REM Check if running in correct directory
if not exist "..\..\scripts" (
    echo ERROR: Please run this script from the production\scripts directory
    pause
    exit /b 1
)

echo This script will install all CV pipeline components:
echo - DROID-SLAM (PyTorch 2.4.0, CUDA 12.1)
echo - PromptHMR (PyTorch 2.6.0, CUDA 12.6)
echo - WHAC (PyTorch 2.4.0, CUDA 12.1)
echo - HybrIK (PyTorch 1.9.1, CUDA 11.1)
echo.

set /p continue="Do you want to continue? (y/n): "
if /i not "%continue%"=="y" (
    echo Installation cancelled
    pause
    exit /b 0
)

echo.
echo Starting installation process...
echo.

REM Install each component
echo ========================================
echo Installing DROID-SLAM...
echo ========================================
call install_droid-slam.bat
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: DROID-SLAM installation had issues
    echo Continuing with other components...
) else (
    echo ✓ DROID-SLAM installation completed
)
echo.

echo ========================================
echo Installing PromptHMR...
echo ========================================
call install_prompthmr.bat
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: PromptHMR installation had issues
    echo Continuing with other components...
) else (
    echo ✓ PromptHMR installation completed
)
echo.

echo ========================================
echo Installing WHAC...
echo ========================================
call install_whac.bat
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: WHAC installation had issues
    echo Continuing with other components...
) else (
    echo ✓ WHAC installation completed
)
echo.

echo ========================================
echo Installing HybrIK...
echo ========================================
call install_hybrik.bat
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: HybrIK installation had issues
    echo Continuing with validation...
) else (
    echo ✓ HybrIK installation completed
)
echo.

echo ========================================
echo Running final validation...
echo ========================================
call ..\validate_pipeline.py
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: Final validation had issues
) else (
    echo ✓ Final validation passed
)

echo.
echo ========================================
echo Installation Summary
echo ========================================
echo.

REM Check activation scripts
echo Checking activation scripts...
for %%f in (
    "activate_droid-slam.bat"
    "activate_prompthmr.bat"
    "activate_whac.bat"
    "activate_hybrik.bat"
) do (
    if exist "..\%%f" (
        echo ✓ %%f exists
    ) else (
        echo ✗ %%f missing
    }
)

echo.
echo Checking component directories...
for %%d in (
    "repos\DROID-SLAM"
    "repos\PromptHMR"
    "repos\WHAC"
    "repos\HybrIK"
) do (
    if exist "..\..\%%d" (
        echo ✓ %%d exists
    ) else (
        echo ✗ %%d missing
    }
)

echo.
echo ========================================
echo 🎉 Installation Complete!
echo ========================================
echo.
echo What was installed:
echo ✓ Conda environments for each component
echo ✓ Component repositories with submodules
echo ✓ PyTorch with appropriate CUDA versions
echo ✓ Required dependencies and visualization tools
echo ✓ Model download scripts (manual download may be required)
echo ✓ Activation scripts for easy environment switching
echo.
echo Next steps:
echo 1. Download any missing model files manually
echo    - DROID-SLAM: https://github.com/milesdrift/DROID-SLAM/releases
echo    - PromptHMR: https://smpl-x.is.tue.mpg.de/
echo    - WHAC: https://huggingface.co/ahmedosman/WHAC
echo    - HybrIK: https://github.com/Jeff-sjtu/HybrIK/releases
echo.
echo 2. Use activation scripts to switch environments:
echo    - activate_droid-slam.bat
echo    - activate_prompthmr.bat
echo    - activate_whac.bat
echo    - activate_hybrik.bat
echo.
echo 3. Run validation tests:
echo    python validate_pipeline.py
echo.
echo 4. Test with sample data or your own videos
echo.
echo For troubleshooting, see: docs\WINDOWS_TROUBLESHOOTING.md
echo.
pause