#!/usr/bin/env python3
"""
PromptHMR Installation Validation Script
Tests PyTorch installation, CUDA availability, and HuggingFace components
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

def validate_huggingface():
    """Validate HuggingFace components"""
    print("\nValidating HuggingFace components...")

    try:
        import transformers
        import diffusers
        import huggingface_hub
        print(f"✓ transformers: {transformers.__version__}")
        print(f"✓ diffusers: {diffusers.__version__}")
        print(f"✓ huggingface_hub: {huggingface_hub.__version__}")
        return True
    except ImportError as e:
        print(f"✗ HuggingFace component missing: {e}")
        return False

def validate_dependencies():
    """Validate required dependencies"""
    print("\nValidating dependencies...")

    deps = {
        'numpy': np,
        'cv2': cv2,
        'torch': torch
    }

    all_good = True
    for name, module in deps.items():
        try:
            version = getattr(module, '__version__', 'unknown')
            print(f"✓ {name}: {version}")
        except ImportError:
            print(f"✗ {name}: NOT FOUND")
            all_good = False

    return all_good

def test_basic_functionality():
    """Test basic functionality for PromptHMR"""
    print("\nTesting basic functionality...")

    try:
        # Test tensor operations
        x = torch.randn(1, 3, 224, 224)
        if torch.cuda.is_available():
            x = x.cuda()
        print(f"✓ Tensor operations: {x.shape}")

        # Test image processing
        img = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
        resized = cv2.resize(img, (256, 256))
        print(f"✓ Image processing: {resized.shape}")

        return True
    except Exception as e:
        print(f"✗ Basic functionality test failed: {e}")
        return False

def main():
    print("=" * 50)
    print("PromptHMR Installation Validation")
    print("=" * 50)

    results = []
    results.append(validate_pytorch())
    results.append(validate_huggingface())
    results.append(validate_dependencies())
    results.append(test_basic_functionality())

    print("\n" + "=" * 50)
    if all(results):
        print("✓ All validation tests passed!")
        print("PromptHMR environment is ready for use.")
    else:
        print("✗ Some validation tests failed.")
        print("Please check the installation and try again.")
        sys.exit(1)

if __name__ == "__main__":
    main()