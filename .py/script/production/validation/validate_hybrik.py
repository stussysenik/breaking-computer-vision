#!/usr/bin/env python3
"""
HybrIK Installation Validation Script
Tests PyTorch installation, PyTorch3D, and biomechanical constraint functionality
"""

import sys
import torch
import numpy as np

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

def validate_hybrik_dependencies():
    """Validate HybrIK specific dependencies"""
    print("\nValidating HybrIK dependencies...")

    try:
        import scipy
        print(f"✓ scipy: {scipy.__version__}")
    except ImportError:
        print("✗ scipy: NOT FOUND")
        return False

    try:
        import matplotlib.pyplot as plt
        print(f"✓ matplotlib: {getattr(plt, '__version__', 'unknown')}")
    except ImportError:
        print("✗ matplotlib: NOT FOUND")
        return False

    # Test PyTorch3D if available
    try:
        import pytorch3d
        print(f"✓ pytorch3d: {getattr(pytorch3d, '__version__', 'unknown')}")
        pytorch3d_available = True
    except ImportError:
        print("⚠ pytorch3d: NOT FOUND (using alternative visualization)")
        pytorch3d_available = False

    # Test alternative visualization
    try:
        import plotly
        print(f"✓ plotly: {getattr(plotly, '__version__', 'unknown')}")
    except ImportError:
        print("⚠ plotly: NOT FOUND")

    try:
        import open3d
        print(f"✓ open3d: {getattr(open3d, '__version__', 'unknown')}")
    except ImportError:
        print("⚠ open3d: NOT FOUND")

    # Test SMPL support
    try:
        import smplx
        print(f"✓ smplx: {getattr(smplx, '__version__', 'unknown')}")
    except ImportError:
        print("⚠ smplx: NOT FOUND (required for some HybrIK features)")

    return True

def test_biomechanical_constraints():
    """Test biomechanical constraint simulation"""
    print("\nTesting biomechanical constraints...")

    try:
        # Create test joint angles (21 joints * 3 DOF = 63 parameters)
        joint_angles = torch.randn(1, 63)
        print(f"✓ Can create joint angle parameters: {joint_angles.shape}")

        # Test basic biomechanical constraints
        min_angles = torch.full_like(joint_angles, -np.pi)
        max_angles = torch.full_like(joint_angles, np.pi)
        constrained_angles = torch.clamp(joint_angles, min_angles, max_angles)
        print("✓ Can apply basic biomechanical constraints")

        # Test joint-specific constraints (simplified)
        # In real HybrIK, these are more complex based on human anatomy
        hip_knee_constraints = torch.tensor([-2.0, 0.0, -2.0])  # Example constraints
        print("✓ Can define joint-specific constraints")

        return True
    except Exception as e:
        print(f"✗ Biomechanical constraint test failed: {e}")
        return False

def test_visualization_capabilities():
    """Test visualization capabilities"""
    print("\nTesting visualization capabilities...")

    viz_available = False

    # Test PyTorch3D
    try:
        import pytorch3d
        from pytorch3d.structures import Meshes
        from pytorch3d.renderer import MeshRenderer

        # Create a simple mesh
        verts = torch.randn(1, 10, 3)
        faces = torch.randint(0, 10, (1, 15, 3))
        mesh = Meshes(verts, faces)
        print("✓ Can create PyTorch3D meshes")
        viz_available = True
    except ImportError:
        print("⚠ PyTorch3D not available for advanced visualization")

    # Test alternative visualization
    try:
        import plotly.graph_objects as go
        import matplotlib.pyplot as plt

        # Create test 3D plot data
        x = np.random.randn(10)
        y = np.random.randn(10)
        z = np.random.randn(10)
        print("✓ Can create 3D visualization data")
        viz_available = True
    except ImportError:
        print("⚠ Alternative visualization limited")

    return viz_available

def test_scientific_computing():
    """Test scientific computing capabilities"""
    print("\nTesting scientific computing...")

    try:
        # Test numerical operations
        matrix = np.random.randn(100, 100)
        eigenvals = np.linalg.eigvals(matrix[:10, :10])  # Small subset for speed
        print("✓ Can perform eigenvalue decomposition")

        # Test integration (useful for biomechanics)
        from scipy import integrate
        result = integrate.quad(lambda x: x**2, 0, 1)
        print("✓ Can perform numerical integration")

        # Test optimization (useful for pose fitting)
        from scipy.optimize import minimize
        def test_func(x): return sum(x**2)
        result = minimize(test_func, [1, 1])
        print("✓ Can perform numerical optimization")

        return True
    except Exception as e:
        print(f"✗ Scientific computing test failed: {e}")
        return False

def main():
    print("=" * 50)
    print("HybrIK Installation Validation")
    print("=" * 50)

    results = []
    results.append(validate_pytorch())
    results.append(validate_hybrik_dependencies())
    results.append(test_biomechanical_constraints())
    results.append(test_visualization_capabilities())
    results.append(test_scientific_computing())

    print("\n" + "=" * 50)
    if all(results):
        print("✓ All HybrIK validation tests passed!")
        print("HybrIK environment is ready for human pose estimation.")
    else:
        print("✗ Some HybrIK validation tests failed.")
        print("Please check the installation and try again.")
        sys.exit(1)

if __name__ == "__main__":
    main()