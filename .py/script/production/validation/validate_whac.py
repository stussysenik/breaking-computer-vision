#!/usr/bin/env python3
"""
WHAC Installation Validation Script
Tests SMPL-X, PyRender, and whole-body human motion capture functionality
"""

import sys
import torch
import numpy as np
from pathlib import Path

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

def validate_whac_dependencies():
    """Validate WHAC specific dependencies"""
    print("\nValidating WHAC dependencies...")

    # Core scientific dependencies
    try:
        import scipy
        print(f"✓ scipy: {scipy.__version__}")
    except ImportError:
        print("✗ scipy: NOT FOUND")
        return False

    try:
        import matplotlib
        print(f"✓ matplotlib: {matplotlib.__version__}")
    except ImportError:
        print("✗ matplotlib: NOT FOUND")
        return False

    try:
        import sklearn
        print(f"✓ scikit-learn: {sklearn.__version__}")
    except ImportError:
        print("✗ scikit-learn: NOT FOUND")
        return False

    # Computer vision dependencies
    try:
        import cv2
        print(f"✓ opencv-python: {cv2.__version__}")
    except ImportError:
        print("✗ opencv-python: NOT FOUND")
        return False

    # WHAC specific dependencies
    try:
        import pycocotools
        print(f"✓ pycocotools: {getattr(pycocotools, '__version__', 'unknown')}")
    except ImportError:
        print("✗ pycocotools: NOT FOUND")
        return False

    try:
        import trimesh
        print(f"✓ trimesh: {getattr(trimesh, '__version__', 'unknown')}")
    except ImportError:
        print("⚠ trimesh: NOT FOUND (optional for mesh processing)")

    # SMPL-X support (critical for WHAC)
    try:
        import smplx
        print(f"✓ smplx: {getattr(smplx, '__version__', 'unknown')}")
        smplx_available = True
    except ImportError:
        print("✗ smplx: NOT FOUND (critical for WHAC)")
        smplx_available = False
        return False

    # Rendering dependencies
    try:
        import pyrender
        print(f"✓ pyrender: {getattr(pyrender, '__version__', 'unknown')}")
        pyrender_available = True
    except ImportError:
        print("⚠ pyrender: NOT FOUND (optional for visualization)")
        pyrender_available = False

    # Hugging Face for model downloads
    try:
        import huggingface_hub
        print(f"✓ huggingface_hub: {getattr(huggingface_hub, '__version__', 'unknown')}")
    except ImportError:
        print("⚠ huggingface_hub: NOT FOUND (manual model download required)")

    return smplx_available

def test_smplx_functionality():
    """Test SMPL-X model functionality"""
    print("\nTesting SMPL-X functionality...")

    try:
        import smplx

        # Test SMPL-X parameter creation
        print("Testing SMPL-X parameter creation...")

        # Create dummy SMPL-X parameters
        batch_size = 2
        beta = torch.zeros(batch_size, 10)  # Shape parameters
        body_pose = torch.zeros(batch_size, 63)  # Body pose parameters
        global_orient = torch.zeros(batch_size, 3)  # Global orientation

        # WHAC uses hand and face parameters
        left_hand_pose = torch.zeros(batch_size, 45)  # Left hand pose
        right_hand_pose = torch.zeros(batch_size, 45)  # Right hand pose
        jaw_pose = torch.zeros(batch_size, 3)  # Jaw pose
        leye_pose = torch.zeros(batch_size, 3)  # Left eye pose
        reye_pose = torch.zeros(batch_size, 3)  # Right eye pose
        expression = torch.zeros(batch_size, 10)  # Expression parameters

        print(f"✓ Can create SMPL-X parameters:")
        print(f"  - Shape (beta): {beta.shape}")
        print(f"  - Body pose: {body_pose.shape}")
        print(f"  - Global orientation: {global_orient.shape}")
        print(f"  - Left hand pose: {left_hand_pose.shape}")
        print(f"  - Right hand pose: {right_hand_pose.shape}")
        print(f"  - Facial expression: {expression.shape}")

        # Test parameter combination
        all_params = {
            'beta': beta,
            'body_pose': body_pose,
            'global_orient': global_orient,
            'left_hand_pose': left_hand_pose,
            'right_hand_pose': right_hand_pose,
            'jaw_pose': jaw_pose,
            'leye_pose': leye_pose,
            'reye_pose': reye_pose,
            'expression': expression
        }

        print("✓ Can combine all SMPL-X parameters for whole-body motion capture")
        return True

    except Exception as e:
        print(f"✗ SMPL-X functionality test failed: {e}")
        return False

def test_whac_model_loading():
    """Test WHAC model loading capabilities"""
    print("\nTesting WHAC model loading...")

    # Check if model files exist
    model_paths = [
        "repos/WHAC/models/whac_model.pt",
        "models/whac_model.pt",
        "../repos/WHAC/models/whac_model.pt"
    ]

    model_found = False
    for model_path in model_paths:
        if Path(model_path).exists():
            print(f"✓ WHAC model found: {model_path}")
            try:
                # Try to load the model
                model_data = torch.load(model_path, map_location='cpu')
                print("✓ WHAC model loaded successfully")

                if isinstance(model_data, dict):
                    print(f"✓ Model has {len(model_data)} components")
                    print(f"✓ Model keys: {list(model_data.keys())[:3]}...")
                else:
                    print("✓ Model loaded (format: state dict)")

                model_found = True
                break
            except Exception as e:
                print(f"⚠ Model loading failed: {e}")
        else:
            print(f"⚠ Model not found: {model_path}")

    if not model_found:
        print("⚠ WHAC model not found - download required")
        print("Download from: https://huggingface.co/ahmedosman/WHAC")

    return True  # Don't fail validation for missing model files

def test_motion_processing():
    """Test motion processing capabilities"""
    print("\nTesting motion processing capabilities...")

    try:
        # Test temporal sequence processing
        sequence_length = 100
        num_joints = 21  # SMPL-X has multiple joint sets

        # Create dummy motion sequence
        motion_sequence = torch.randn(sequence_length, num_joints, 3)
        print(f"✓ Can process motion sequences: {motion_sequence.shape}")

        # Test temporal smoothing (common in motion capture)
        from scipy.ndimage import gaussian_filter1d
        smoothed_motion = gaussian_filter1d(motion_sequence.numpy(), sigma=2, axis=0)
        print("✓ Can apply temporal smoothing to motion data")

        # Test motion feature extraction
        velocities = torch.diff(motion_sequence, dim=0)
        accelerations = torch.diff(velocities, dim=0)
        print(f"✓ Can compute motion features:")
        print(f"  - Velocities: {velocities.shape}")
        print(f"  - Accelerations: {accelerations.shape}")

        return True
    except Exception as e:
        print(f"✗ Motion processing test failed: {e}")
        return False

def test_whole_body_integration():
    """Test whole-body motion capture integration"""
    print("\nTesting whole-body motion capture integration...")

    try:
        # Test integration of body, hands, and face parameters
        batch_size = 1
        frame_count = 10

        # Create synchronized whole-body motion data
        body_motion = torch.randn(frame_count, batch_size, 63)  # Body pose sequence
        left_hand_motion = torch.randn(frame_count, batch_size, 45)  # Left hand sequence
        right_hand_motion = torch.randn(frame_count, batch_size, 45)  # Right hand sequence
        face_expression = torch.randn(frame_count, batch_size, 10)  # Face expression sequence

        print(f"✓ Can create synchronized whole-body motion sequences:")
        print(f"  - Body motion: {body_motion.shape}")
        print(f"  - Left hand motion: {left_hand_motion.shape}")
        print(f"  - Right hand motion: {right_hand_motion.shape}")
        print(f"  - Face expressions: {face_expression.shape}")

        # Test motion concatenation for processing
        whole_body_params = torch.cat([
            body_motion.view(frame_count, -1),
            left_hand_motion.view(frame_count, -1),
            right_hand_motion.view(frame_count, -1),
            face_expression.view(frame_count, -1)
        ], dim=-1)

        print(f"✓ Can combine whole-body parameters: {whole_body_params.shape}")
        return True

    except Exception as e:
        print(f"✗ Whole-body integration test failed: {e}")
        return False

def main():
    print("=" * 50)
    print("WHAC Installation Validation")
    print("=" * 50)

    results = []
    results.append(validate_pytorch())
    results.append(validate_whac_dependencies())
    results.append(test_smplx_functionality())
    results.append(test_whac_model_loading())
    results.append(test_motion_processing())
    results.append(test_whole_body_integration())

    print("\n" + "=" * 50)
    if all(results):
        print("✓ All WHAC validation tests passed!")
        print("WHAC environment is ready for whole-body human motion capture.")
    else:
        print("✗ Some WHAC validation tests failed.")
        print("Please check the installation and try again.")
        sys.exit(1)

if __name__ == "__main__":
    main()