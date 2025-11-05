#!/usr/bin/env python3
"""
DROID-SLAM Installation Validation Script
Tests PyTorch installation, CUDA availability, and basic functionality
"""

import sys
import torch
import numpy as np
import cv2

def validate_pytorch():
    """Validate PyTorch installation and CUDA availability"""
    print("Validating PyTorch installation...")
    print(f"PyTorch version: {torch.__version__}")

    if torch.cuda.is_available():
        print(f"CUDA is available: {torch.cuda.is_available()}")
        print(f"CUDA version: {torch.version.cuda}")
        print(f"GPU count: {torch.cuda.device_count()}")
        print(f"Current device: {torch.cuda.current_device()}")
        print(f"Device name: {torch.cuda.get_device_name()}")
        return True
    else:
        print("WARNING: CUDA is not available!")
        return False

def validate_dependencies():
    """Validate required dependencies including DROID-SLAM specific ones"""
    print("\nValidating dependencies...")

    # Core dependencies
    deps = {
        'numpy': np,
        'cv2': cv2
    }

    all_good = True
    for name, module in deps.items():
        try:
            version = getattr(module, '__version__', 'unknown')
            print(f"✓ {name}: {version}")
        except ImportError:
            print(f"✗ {name}: NOT FOUND")
            all_good = False

    # DROID-SLAM specific dependencies
    print("\nValidating DROID-SLAM specific dependencies...")

    try:
        import moderngl
        print(f"✓ moderngl: {getattr(moderngl, '__version__', 'unknown')}")
    except ImportError:
        print("✗ moderngl: NOT FOUND")
        all_good = False

    try:
        import moderngl_window
        print(f"✓ moderngl_window: {getattr(moderngl_window, '__version__', 'unknown')}")
    except ImportError:
        print("✗ moderngl_window: NOT FOUND")
        all_good = False

    try:
        import lietorch
        print(f"✓ lietorch: {getattr(lietorch, '__version__', 'unknown')}")
    except ImportError:
        print("✗ lietorch: NOT FOUND")
        all_good = False

    try:
        import torch_scatter
        print(f"✓ torch_scatter: {getattr(torch_scatter, '__version__', 'unknown')}")
    except ImportError:
        print("✗ torch_scatter: NOT FOUND")
        all_good = False

    return all_good

def test_basic_functionality():
    """Test basic tensor operations"""
    print("\nTesting basic functionality...")

    try:
        # Test tensor creation
        x = torch.randn(3, 224, 224)
        print(f"✓ Tensor creation: {x.shape}")

        # Test CUDA tensor operations if available
        if torch.cuda.is_available():
            x_cuda = x.cuda()
            print(f"✓ CUDA tensor operations: {x_cuda.device}")

        # Test OpenCV operations
        img = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
        resized = cv2.resize(img, (112, 112))
        print(f"✓ OpenCV operations: {resized.shape}")

        return True
    except Exception as e:
        print(f"✗ Basic functionality test failed: {e}")
        return False

def main():
    print("=" * 50)
    print("DROID-SLAM Installation Validation")
    print("=" * 50)

    results = []
    results.append(validate_pytorch())
    results.append(validate_dependencies())
    results.append(test_basic_functionality())

    print("\n" + "=" * 50)
    if all(results):
        print("✓ All validation tests passed!")
        print("DROID-SLAM environment is ready for use.")
    else:
        print("✗ Some validation tests failed.")
        print("Please check the installation and try again.")
        sys.exit(1)

if __name__ == "__main__":
    main()