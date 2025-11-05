@echo off
echo ========================================
echo Complete CV Pipeline Validation
echo ========================================
echo.

:: Check if conda is available
where conda >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Conda not found. Please install Anaconda or Miniconda first.
    pause
    exit /b 1
)

:: Check CUDA availability
echo Checking CUDA availability...
nvidia-smi >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: NVIDIA driver not detected.
    echo Some validations may fail without CUDA support.
    pause
)

echo.
echo Available conda environments:
conda env list

echo.
echo ========================================
echo Running validation tests...
echo ========================================
echo.

:: Run Python validation script
cd /d "%~dp0"
python validation/validate_all.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ========================================
    echo VALIDATION FAILED
    echo ========================================
    echo.
    echo Please check error messages above and:
    echo 1. Ensure all environments are created
    echo 2. Verify CUDA installation
    echo 3. Check component-specific requirements
    echo.
    pause
    exit /b 1
) else (
    echo.
    echo ========================================
    echo ALL VALIDATIONS PASSED!
    echo ========================================
    echo.
    echo Your CV pipeline is ready for production use.
    echo.
    pause
)