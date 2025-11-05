@echo off
echo ========================================
echo Windows CV Pipeline - Update Existing Environments
echo ========================================
echo.
echo This script updates EXISTING conda environments with missing dependencies
echo and installs all CV components (DROID-SLAM, PromptHMR, HybrIK, WHAC)
echo.

REM Check if conda is available
where conda >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Conda not found. Please install Anaconda or Miniconda first.
    pause
    exit /b 1
)

echo ✓ Conda found

REM Check CUDA availability
echo.
echo Checking CUDA availability...
nvidia-smi >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: NVIDIA driver not detected. Please ensure CUDA-compatible GPU is installed.
    pause
) else (
    echo ✓ CUDA detected
)

echo.
echo Step 1: Updating existing conda environments with missing dependencies...
echo.

REM Create backup timestamp
set BACKUP_TIMESTAMP=%date:~-4%-%date:~4,2%-%date:~7,2%_%time:~0,2%-%time:~3,2%-%time:~6,2%
set BACKUP_TIMESTAMP=%BACKUP_TIMESTAMP: =0%

echo Creating environment backups before update...
mkdir backups\env_backups_%BACKUP_TIMESTAMP% 2>nul

REM Backup existing environments
echo Backing up DROID-SLAM environment...
conda env export -n droid-slam > backups\env_backups_%BACKUP_TIMESTAMP%\droid-slam_backup.yml 2>nul

echo Backing up PromptHMR environment...
conda env export -n prompthmr > backups\env_backups_%BACKUP_TIMESTAMP%\prompthmr_backup.yml 2>nul

echo Backing up WHAC environment...
conda env export -n whac > backups\env_backups_%BACKUP_TIMESTAMP%\whac_backup.yml 2>nul

echo Backing up HybrIK environment...
conda env export -n hybrik > backups\env_backups_%BACKUP_TIMESTAMP%\hybrik_backup.yml 2>nul

echo ✓ Environment backups created in backups\env_backups_%BACKUP_TIMESTAMP%\

REM Update DROID-SLAM environment
echo [1/4] Updating DROID-SLAM environment...
echo Performing dry-run first...
conda env update -n droid-slam -f environments\droid-slam.yml --dry-run --prune
echo.
set /p continue_droid="Continue with DROID-SLAM update? (y/n): "
if /i not "%continue_droid%"=="y" (
    echo Skipping DROID-SLAM update
) else (
    conda env update -n droid-slam -f environments\droid-slam.yml --prune
    if %ERRORLEVEL% NEQ 0 (
        echo WARNING: Failed to update droid-slam environment. Check logs above.
        echo You can restore from backup: conda env create -f backups\env_backups_%BACKUP_TIMESTAMP%\droid-slam_backup.yml
    ) else (
        echo ✓ DROID-SLAM environment updated
    )
)

REM Update PromptHMR environment
echo [2/4] Updating PromptHMR environment...
echo Performing dry-run first...
conda env update -n prompthmr -f environments\prompthmr.yml --dry-run --prune
echo.
set /p continue_prompt="Continue with PromptHMR update? (y/n): "
if /i not "%continue_prompt%"=="y" (
    echo Skipping PromptHMR update
) else (
    conda env update -n prompthmr -f environments\prompthmr.yml --prune
    if %ERRORLEVEL% NEQ 0 (
        echo WARNING: Failed to update prompthmr environment. Check logs above.
        echo You can restore from backup: conda env create -f backups\env_backups_%BACKUP_TIMESTAMP%\prompthmr_backup.yml
    ) else (
        echo ✓ PromptHMR environment updated
    )
)

REM Update WHAC environment
echo [3/4] Updating WHAC environment...
echo Performing dry-run first...
conda env update -n whac -f environments\whac.yml --dry-run --prune
echo.
set /p continue_whac="Continue with WHAC update? (y/n): "
if /i not "%continue_whac%"=="y" (
    echo Skipping WHAC update
) else (
    conda env update -n whac -f environments\whac.yml --prune
    if %ERRORLEVEL% NEQ 0 (
        echo WARNING: Failed to update whac environment. Check logs above.
        echo You can restore from backup: conda env create -f backups\env_backups_%BACKUP_TIMESTAMP%\whac_backup.yml
    ) else (
        echo ✓ WHAC environment updated
    )
)

REM Update HybrIK environment
echo [4/4] Updating HybrIK environment...
echo Performing dry-run first...
conda env update -n hybrik -f environments\hybrik.yml --dry-run --prune
echo.
set /p continue_hybrik="Continue with HybrIK update? (y/n): "
if /i not "%continue_hybrik%"=="y" (
    echo Skipping HybrIK update
) else (
    conda env update -n hybrik -f environments\hybrik.yml --prune
    if %ERRORLEVEL% NEQ 0 (
        echo WARNING: Failed to update hybrik environment. Check logs above.
        echo You can restore from backup: conda env create -f backups\env_backups_%BACKUP_TIMESTAMP%\hybrik_backup.yml
    ) else (
        echo ✓ HybrIK environment updated
    )
)

REM Create progress tracking
echo Creating progress tracking...
set PROGRESS_FILE=backups\setup_progress_%BACKUP_TIMESTAMP%.txt
echo Setup Progress Log - %date% %time% > %PROGRESS_FILE%
echo ======================================== >> %PROGRESS_FILE%

echo.
echo Step 2: Installing CV components...
echo Progress will be tracked in: %PROGRESS_FILE%
echo.

REM Install DROID-SLAM
echo [1/4] Installing DROID-SLAM...
echo [%date% %time%] Starting DROID-SLAM installation... >> %PROGRESS_FILE%
call setup\install_components\install_droid-slam.bat
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: DROID-SLAM installation failed. Check logs above.
    echo [%date% %time%] DROID-SLAM installation FAILED >> %PROGRESS_FILE%
) else (
    echo ✓ DROID-SLAM installed
    echo [%date% %time%] DROID-SLAM installation SUCCESS >> %PROGRESS_FILE%
)

REM Install PromptHMR
echo [2/4] Installing PromptHMR...
echo [%date% %time%] Starting PromptHMR installation... >> %PROGRESS_FILE%
call setup\install_components\install_prompthmr.bat
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: PromptHMR installation failed. Check logs above.
    echo [%date% %time%] PromptHMR installation FAILED >> %PROGRESS_FILE%
) else (
    echo ✓ PromptHMR installed
    echo [%date% %time%] PromptHMR installation SUCCESS >> %PROGRESS_FILE%
)

REM Install WHAC
echo [3/4] Installing WHAC...
echo [%date% %time%] Starting WHAC installation... >> %PROGRESS_FILE%
call setup\install_components\install_whac.bat
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: WHAC installation failed. Check logs above.
    echo [%date% %time%] WHAC installation FAILED >> %PROGRESS_FILE%
) else (
    echo ✓ WHAC installed
    echo [%date% %time%] WHAC installation SUCCESS >> %PROGRESS_FILE%
)

REM Install HybrIK
echo [4/4] Installing HybrIK...
echo [%date% %time%] Starting HybrIK installation... >> %PROGRESS_FILE%
call setup\install_components\install_hybrik.bat
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: HybrIK installation failed. Check logs above.
    echo [%date% %time%] HybrIK installation FAILED >> %PROGRESS_FILE%
) else (
    echo ✓ HybrIK installed
    echo [%date% %time%] HybrIK installation SUCCESS >> %PROGRESS_FILE%
)

echo.
echo Setup completed at %date% %time% >> %PROGRESS_FILE%
echo Progress log saved to: %PROGRESS_FILE% >> %PROGRESS_FILE%

echo.
echo ========================================
echo Setup completed!
echo ========================================
echo.
echo Environments updated and components installed!
echo.
echo Next steps:
echo 1. Test installations: validation\validate_all.bat
echo 2. Activate environments: activate\activate_[component].bat
echo 3. Read component-specific guides: docs\ folder
echo.
echo Note: Some components may have failed installation.
echo Check individual component setup guides in docs/ for troubleshooting.
echo.
pause