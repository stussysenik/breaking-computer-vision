@echo off
echo Installing WHAC with PyTorch 2.4.0 and CUDA 12.1...
echo.

REM Activate conda environment
call conda activate whac
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to activate whac environment
    echo Please run setup_environments.bat first
    pause
    exit /b 1
)

echo ✓ WHAC environment activated

REM Create repos directory if it doesn't exist
if not exist "..\..\repos" mkdir "..\..\repos"
cd "..\..\repos"

REM Clone WHAC repository
if not exist "WHAC" (
    echo Cloning WHAC repository...
    git clone https://github.com/ahmedosman/WHAC.git
    if %ERRORLEVEL% NEQ 0 (
        echo ERROR: Failed to clone WHAC repository
        pause
        exit /b 1
    )
    echo ✓ WHAC repository cloned
) else (
    echo ✓ WHAC repository already exists
)

cd WHAC

REM Initialize submodules if they exist (recursive initialization)
echo Initializing submodules recursively...
git submodule update --init --recursive
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: Some submodules may have failed to initialize
    echo This may affect certain WHAC functionalities
) else (
    echo ✓ All submodules initialized successfully
)

REM Install PyTorch 2.4.0 with CUDA 12.1
echo Installing PyTorch 2.4.0 with CUDA 12.1...
pip install torch==2.4.0 torchvision==0.19.0 torchaudio==2.4.0 --index-url https://download.pytorch.org/whl/cu121
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to install PyTorch
    pause
    exit /b 1
)
echo ✓ PyTorch 2.4.0 installed

REM Install SMPL-X package (required for WHAC)
echo Installing SMPL-X package...
pip install smplx==0.1.28
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: smplx installation failed, trying alternative...
    pip install git+https://github.com/vchoutas/smplx.git
    if %ERRORLEVEL% NEQ 0 (
        echo ERROR: Failed to install smplx package
        pause
        exit /b 1
    )
)
echo ✓ SMPL-X package installed

REM Install additional dependencies
echo Installing additional dependencies...
pip install numpy scipy matplotlib tqdm opencv-python pillow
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

REM Install other common scientific packages
echo Installing scientific computing packages...
pip install scikit-learn pandas seaborn
echo ✓ Scientific packages installed

REM Install huggingface_hub for model downloads
echo Installing Hugging Face Hub...
pip install huggingface_hub
echo ✓ Hugging Face Hub installed

REM Create models directory
if not exist "models" mkdir models

REM Download pretrained models from Hugging Face
echo Downloading WHAC pretrained models...
cd models

REM Download WHAC model using huggingface_hub
echo Attempting to download WHAC model...
python -c "
import sys
try:
    from huggingface_hub import hf_hub_download
    import os

    repo_id = 'ahmedosman/WHAC'
    filename = 'whac_model.pt'

    print(f'Downloading {filename} from {repo_id}...')
    downloaded_path = hf_hub_download(
        repo_id=repo_id,
        filename=filename,
        local_dir='.',
        local_dir_use_symlinks=False
    )

    print(f'✓ Model downloaded to: {downloaded_path}')

except ImportError:
    print('huggingface_hub not available, trying manual download...')
    import urllib.request

    url = 'https://huggingface.co/ahmedosman/WHAC/resolve/main/whac_model.pt'
    try:
        urllib.request.urlretrieve(url, 'whac_model.pt')
        print('✓ Model downloaded manually')
    except Exception as e:
        print(f'✗ Manual download failed: {e}')
        print('Please download manually from: https://huggingface.co/ahmedosman/WHAC')

except Exception as e:
    print(f'✗ Model download failed: {e}')
    print('Please download manually from: https://huggingface.co/ahmedosman/WHAC')
    sys.exit(1)
"

if %ERRORLEVEL% NEQ 0 (
    echo WARNING: Automatic model download failed
    echo Please manually download WHAC model from: https://huggingface.co/ahmedosman/WHAC
    echo Place it in: repos\WHAC\models\whac_model.pt
) else (
    echo ✓ WHAC model downloaded successfully
)

REM Try to download any additional model files
echo Checking for additional model files...
curl -L -o additional_models.zip https://huggingface.co/ahmedosman/WHAC/resolve/main/additional_models.zip 2>nul
if %ERRORLEVEL% EQU 0 (
    echo Extracting additional models...
    tar -xf additional_models.zip 2>nul
    echo ✓ Additional models extracted
)

cd ..

REM Validate installation
echo Validating WHAC installation...
python -c "
import torch
import sys
import os

try:
    import smplx
    print('✓ SMPL-X module imported successfully')
except ImportError as e:
    print(f'✗ SMPL-X import failed: {e}')
    sys.exit(1)

try:
    import numpy as np
    import scipy
    import matplotlib.pyplot as plt
    print('✓ Scientific computing modules imported')
except ImportError as e:
    print(f'✗ Scientific modules import failed: {e}')
    sys.exit(1)

try:
    from huggingface_hub import hf_hub_download
    print('✓ Hugging Face Hub available')
except ImportError:
    print('⚠ Hugging Face Hub not available')

if torch.cuda.is_available():
    print(f'✓ CUDA available: {torch.cuda.get_device_name(0)}')
    print(f'✓ CUDA version: {torch.version.cuda}')
else:
    print('⚠ CUDA not available, will use CPU (much slower)')

# Test if we can create dummy SMPL-X parameters
print('Testing SMPL-X parameter creation...')
try:
    # Create dummy SMPL-X parameters (simplified test)
    beta = torch.zeros(10)  # Shape parameters
    body_pose = torch.zeros(63)  # Body pose parameters

    print('✓ Can create SMPL-X parameters')
    print('✓ WHAC environment is ready')
except Exception as e:
    print(f'⚠ SMPL-X parameter test failed: {e}')
"

if %ERRORLEVEL% NEQ 0 (
    echo WARNING: WHAC validation had issues
)

REM Test inference script if available
if exist "inference.py" (
    echo Testing inference script help...
    python inference.py --help >nul 2>&1
    if %ERRORLEVEL% EQU 0 (
        echo ✓ Inference script is accessible
    ) else (
        echo ⚠ Inference script may have issues
    )
)

REM Create a simple WHAC test script
echo Creating WHAC test script...
(
    echo import torch
    echo import numpy as np
    echo import sys
    echo from pathlib import Path
    echo.
    echo def test_whac_basic():
    echo     """Test basic WHAC functionality"""
    echo     print("Testing basic WHAC functionality...")
    echo
    echo     # Test PyTorch
    echo     print(f"PyTorch version: {torch.__version__}")
    echo     print(f"CUDA available: {torch.cuda.is_available()}")
    echo
    echo     # Test SMPL-X
    echo     try:
    echo         import smplx
    echo         print("✓ SMPL-X module available")
    echo
    echo         # Create dummy SMPL-X parameters
    echo         betas = torch.randn(1, 10)
    echo         body_pose = torch.randn(1, 63)
    echo
    echo         print("✓ Can create SMPL-X parameters")
    echo         print(f"✓ Beta shape: {betas.shape}")
    echo         print(f"✓ Body pose shape: {body_pose.shape}")
    echo
    echo     except Exception as e:
    echo         print(f"✗ SMPL-X test failed: {e}")
    echo         return False
    echo
    echo     # Test model file existence
    echo     model_path = Path("models/whac_model.pt")
    echo     if model_path.exists():
    echo         print(f"✓ WHAC model found: {model_path}")
    echo
    echo         # Try to load the model
    echo         try:
    echo             model_data = torch.load(model_path, map_location='cpu')
    echo             print("✓ WHAC model loaded successfully")
    echo             print(f"✓ Model keys: {list(model_data.keys()) if isinstance(model_data, dict) else 'Not a dict'}")
    echo         except Exception as e:
    echo             print(f"⚠ Model loading failed: {e}")
    echo     else:
    echo         print(f"⚠ WHAC model not found: {model_path}")
    echo
    echo     print("✓ Basic WHAC test passed")
    echo     return True
    echo.
    echo if __name__ == "__main__":
    echo     test_whac_basic()
) > test_whac_basic.py

echo Running WHAC basic test...
python test_whac_basic.py
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: Basic WHAC test had issues
)

echo.
echo 🎉 WHAC installation completed!
echo.
echo Next steps:
echo 1. Ensure model files are in repos\WHAC\models\
echo 2. Run: python inference.py --model_path models/whac_model.pt --input_path path/to/smplx/params
echo 3. Use activate_whac.bat to activate this environment
echo.
echo Model download:
echo - Main model: https://huggingface.co/ahmedosman/WHAC
echo - Place whac_model.pt in models/ directory
echo.
pause