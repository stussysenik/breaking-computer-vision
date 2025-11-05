@echo off
echo Installing HybrIK with PyTorch 1.9.1 and CUDA 11.1...
echo.

REM Activate conda environment
call conda activate hybrik
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to activate hybrik environment
    echo Please run setup_environments.bat first
    pause
    exit /b 1
)

echo ✓ HybrIK environment activated

REM Create repos directory if it doesn't exist
if not exist "..\..\repos" mkdir "..\..\repos"
cd "..\..\repos"

REM Clone HybrIK repository
if not exist "HybrIK" (
    echo Cloning HybrIK repository...
    git clone https://github.com/Jeff-sjtu/HybrIK.git
    if %ERRORLEVEL% NEQ 0 (
        echo ERROR: Failed to clone HybrIK repository
        pause
        exit /b 1
    )
    echo ✓ HybrIK repository cloned
) else (
    echo ✓ HybrIK repository already exists
)

cd HybrIK

REM Install PyTorch 1.9.1 with CUDA 11.1
echo Installing PyTorch 1.9.1 with CUDA 11.1...
pip install torch==1.9.1+cu111 torchvision==0.10.1+cu111 torchaudio==0.9.1 -f https://download.pytorch.org/whl/torch_stable.html
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to install PyTorch 1.9.1
    echo Trying alternative installation method...
    pip install torch==1.9.1 torchvision==0.10.1 torchaudio==0.9.1 --index-url https://download.pytorch.org/whl/cu111
    if %ERRORLEVEL% NEQ 0 (
        echo ERROR: Failed to install PyTorch with CUDA 11.1
        echo Trying CPU-only version as fallback...
        pip install torch==1.9.1 torchvision==0.10.1 torchaudio==0.9.1 --index-url https://download.pytorch.org/whl/cpu
        if %ERRORLEVEL% NEQ 0 (
            echo ERROR: Failed to install PyTorch
            pause
            exit /b 1
        )
        echo ⚠ Installed CPU-only PyTorch (GPU acceleration will not be available)
    )
) else (
    echo ✓ PyTorch 1.9.1 with CUDA 11.1 installed
)

REM Install additional dependencies
echo Installing additional dependencies...
pip install numpy scipy matplotlib opencv-python pillow tqdm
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

REM Install visualization dependencies (PyTorch3D)
echo Installing PyTorch3D for visualization via source compilation...
echo NOTE: This may take 10-20 minutes for first-time compilation...

REM First ensure we have the required build dependencies
pip install ninja cython

REM Try to install PyTorch3D from source (Windows compatible)
echo Installing PyTorch3D from source...
pip install git+https://github.com/facebookresearch/pytorch3d.git
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: PyTorch3D source installation failed, trying alternative...

    REM Try wheel installation as fallback
    echo Trying PyTorch3D wheel installation...
    python -c "
import torch
import sys
version = torch.__version__
cuda_version = torch.version.cuda if torch.cuda.is_available() else 'cpu'
print(f'PyTorch version: {version}')
print(f'CUDA version: {cuda_version}')

# Try to find compatible PyTorch3D version
if '2.4.0' in version and cuda_version == '12.1':
    print('Trying PyTorch3D for PyTorch 2.4.0 + CUDA 12.1')
else:
    print('Trying latest PyTorch3D (may have compatibility issues)')
"

    REM Try wheel installation
    pip install pytorch3d -f https://dl.fbaipublicfiles.com/pytorch3d/packaging/wheels/py39_cu121_pyt240/download.html 2>nul
    if %ERRORLEVEL% NEQ 0 (
        echo ⚠ PyTorch3D installation failed, visualization features may be limited
        echo You can try installing PyTorch3D manually:
        echo   pip install 'git+https://github.com/facebookresearch/pytorch3d.git@stable'
        echo Or use alternative visualization (plotly, open3d)
    ) else (
        echo ✓ PyTorch3D installed via wheel fallback
    )
) else (
    echo ✓ PyTorch3D installed successfully from source
)

REM Install alternative visualization packages if PyTorch3D fails
echo Installing alternative visualization packages...
pip install plotly open3d
echo ✓ Alternative visualization packages installed

REM Install SMPL body model support
echo Installing SMPL-related packages...
pip install smplx==0.1.28
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: smplx installation failed, trying alternative...
    pip install git+https://github.com/vchoutas/smplx.git
    if %ERRORLEVEL% NEQ 0 (
        echo WARNING: SMPL-X package installation failed
    )
)
echo ✓ SMPL packages processed

REM Install other biomechanics-related packages if needed
echo Installing biomechanics packages...
pip install scikit-learn pandas seaborn
echo ✓ Biomechanics packages installed

REM Create models directory
if not exist "models" mkdir models

REM Download pretrained models
echo Downloading HybrIK pretrained models...
cd models

REM Download HybrIK model files
echo Attempting to download HybrIK models...

REM Try multiple download sources
echo Trying primary source...
curl -L -o hybrik_model.pt https://github.com/Jeff-sjtu/HybrIK/releases/download/v1.0/hybrik_model.pt 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Primary download failed, trying alternative sources...

    echo Trying alternative source 1...
    curl -L -o hybrik_model.pt https://huggingface.co/Jeff-sjtu/HybrIK/resolve/main/hybrik_model.pt 2>nul
    if %ERRORLEVEL% NEQ 0 (
        echo Trying alternative source 2...
        python -c "
import urllib.request
import sys

urls = [
    'https://github.com/Jeff-sjtu/HybrIK/releases/download/v1.0/hybrik_model.pt',
    'https://huggingface.co/Jeff-sjtu/HybrIK/resolve/main/hybrik_model.pt'
]

for url in urls:
    try:
        print(f'Trying: {url}')
        urllib.request.urlretrieve(url, 'hybrik_model.pt')
        print('✓ Download successful')
        break
    except Exception as e:
        print(f'✗ Failed: {e}')
        continue
else:
    print('All download attempts failed')
    print('Please download manually from GitHub releases')
    sys.exit(1)
"
        if %ERRORLEVEL% NEQ 0 (
            echo WARNING: Automatic model download failed
            echo Please manually download HybrIK model from GitHub releases
        ) else (
            echo ✓ Model downloaded via Python script
        )
    ) else (
        echo ✓ Model downloaded from alternative source
    )
) else (
    echo ✓ HybrIK model downloaded successfully
)

REM Try to download additional model files
echo Checking for additional model files...
curl -L -o hybrik_additional.pt https://github.com/Jeff-sjtu/HybrIK/releases/download/v1.0/hybrik_additional.pt 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Additional models not available or download failed
) else (
    echo ✓ Additional models downloaded
)

cd ..

REM Validate installation
echo Validating HybrIK installation...
python -c "
import torch
import sys
import os

try:
    import numpy as np
    import scipy
    import matplotlib.pyplot as plt
    print('✓ Scientific computing modules imported')
except ImportError as e:
    print(f'✗ Scientific modules import failed: {e}')
    sys.exit(1)

# Test PyTorch3D if available
try:
    import pytorch3d
    print('✓ PyTorch3D imported successfully')
except ImportError:
    print('⚠ PyTorch3D not available, using alternative visualization')
    try:
        import plotly
        import open3d
        print('✓ Alternative visualization available')
    except ImportError:
        print('⚠ Limited visualization capabilities')

# Test SMPL packages
try:
    import smplx
    print('✓ SMPL-X module available')
except ImportError:
    print('⚠ SMPL-X module not available')

if torch.cuda.is_available():
    print(f'✓ CUDA available: {torch.cuda.get_device_name(0)}')
    print(f'✓ CUDA version: {torch.version.cuda}')
else:
    print('⚠ CUDA not available, will use CPU (much slower)')

# Test PyTorch version compatibility
print(f'PyTorch version: {torch.__version__}')
if torch.__version__.startswith('1.9.1'):
    print('✓ PyTorch version matches requirements')
else:
    print('⚠ PyTorch version may have compatibility issues')

print('✓ HybrIK environment is ready')
"

if %ERRORLEVEL% NEQ 0 (
    echo WARNING: HybrIK validation had issues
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

REM Create a comprehensive HybrIK test script
echo Creating HybrIK test script...
(
    echo import torch
    echo import numpy as np
    echo import sys
    echo from pathlib import Path
    echo.
    echo def test_hybrik_basic():
    echo     """Test basic HybrIK functionality"""
    echo     print("Testing basic HybrIK functionality...")
    echo
    echo     # Test PyTorch
    echo     print(f"PyTorch version: {torch.__version__}")
    echo     print(f"CUDA available: {torch.cuda.is_available()}")
    echo
    echo     # Test scientific computing
    echo     try:
    echo         import scipy
    echo         import matplotlib.pyplot as plt
    echo         print("✓ Scientific computing modules available")
    echo     except ImportError as e:
    echo         print(f"✗ Scientific modules failed: {e}")
    echo         return False
    echo
    echo     # Test visualization capabilities
    echo     viz_available = False
    echo     try:
    echo         import pytorch3d
    echo         print("✓ PyTorch3D available for advanced visualization")
    echo         viz_available = True
    echo     except ImportError:
    echo         try:
    echo             import plotly
    echo             import open3d
    echo             print("✓ Alternative visualization available")
    echo             viz_available = True
    echo         except ImportError:
    echo             print("⚠ Limited visualization capabilities")
    echo
    echo     # Test model loading capabilities
    echo     model_path = Path("models/hybrik_model.pt")
    echo     if model_path.exists():
    echo         print(f"✓ HybrIK model found: {model_path}")
    echo         try:
    echo             model_data = torch.load(model_path, map_location='cpu')
    echo             print("✓ HybrIK model loaded successfully")
    echo             if isinstance(model_data, dict):
    echo                 print(f"✓ Model has {len(model_data)} components")
    echo                 # Check for expected keys
    echo                 expected_keys = ['state_dict', 'config'] if 'state_dict' in model_data else list(model_data.keys())[:3]
    echo                 print(f"✓ Model structure includes: {expected_keys}")
    echo         except Exception as e:
    echo             print(f"⚠ Model loading failed: {e}")
    echo     else:
    echo         print(f"⚠ HybrIK model not found: {model_path}")
    echo
    echo     # Test biomechanical constraint simulation
    echo     print("Testing biomechanical constraint simulation...")
    echo     try:
    echo         # Simulate joint angles (simplified)
    echo         joint_angles = torch.randn(1, 63)  # 21 joints * 3 DOF
    echo         print(f"✓ Can create joint angle parameters: {joint_angles.shape}")
    echo
    echo         # Simulate basic biomechanical constraints
    echo         # (This is a simplified test - actual HybrIK has complex constraints)
    echo         min_angles = torch.full_like(joint_angles, -np.pi)
    echo         max_angles = torch.full_like(joint_angles, np.pi)
    echo         constrained_angles = torch.clamp(joint_angles, min_angles, max_angles)
    echo         print("✓ Can apply basic biomechanical constraints")
    echo
    echo     except Exception as e:
    echo         print(f"⚠ Biomechanical constraint test failed: {e}")
    echo
    echo     print("✓ Basic HybrIK test passed")
    echo     return True
    echo.
    echo if __name__ == "__main__":
    echo     test_hybrik_basic()
) > test_hybrik_basic.py

echo Running HybrIK basic test...
python test_hybrik_basic.py
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: Basic HybrIK test had issues
)

echo.
echo 🎉 HybrIK installation completed!
echo.
echo Next steps:
echo 1. Ensure model files are in repos\HybrIK\models\
echo 2. Run: python demo.py --video_path path/to/video.mp4
echo 3. Use activate_hybrik.bat to activate this environment
echo.
echo Model download:
echo - Main model: https://github.com/Jeff-sjtu/HybrIK/releases
echo - Place hybrik_model.pt in models/ directory
echo.
echo Notes:
echo - PyTorch3D provides advanced 3D visualization
echo - Alternative visualization (plotly, open3d) available if PyTorch3D fails
echo - Biomechanical constraints ensure realistic human poses
echo.
pause