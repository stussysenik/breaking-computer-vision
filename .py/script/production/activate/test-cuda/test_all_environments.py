#!/usr/bin/env python3
"""
Automated CUDA Environment Testing Script
Tests all 4 CV environments for CUDA availability and PyTorch setup
"""
import subprocess
import sys
import time
import json
from datetime import datetime

def run_command(cmd, timeout=30, shell=True):
    """Run command with timeout and return result"""
    try:
        result = subprocess.run(
            cmd,
            shell=shell,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        return result.returncode == 0, result.stdout.strip(), result.stderr.strip()
    except subprocess.TimeoutExpired:
        return False, "", "TIMEOUT"
    except Exception as e:
        return False, "", str(e)

def test_environment(env_name, activate_script):
    """Test a single environment for CUDA availability"""
    print(f"\n{'='*60}")
    print(f"Testing {env_name.upper()} Environment")
    print(f"{'='*60}")

    # Test PyTorch import using conda run (avoids shell activation issues)
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Testing PyTorch import...")
    cmd = f'conda run -n {env_name} python -c "import torch; print(torch.__version__)"'
    success, pytorch_version, stderr = run_command(cmd, timeout=20)

    if not success:
        print(f"[ERROR] {env_name}: PyTorch import failed")
        print(f"   Error: {stderr}")
        return {"environment": env_name, "status": "pytorch_import_failed", "error": stderr}

    print(f"[OK] {env_name}: PyTorch {pytorch_version}")

    # Test CUDA availability with timeout using conda run
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Testing CUDA availability...")
    cmd = f'conda run -n {env_name} python -c "import torch; print(torch.cuda.is_available())"'
    success, cuda_available, stderr = run_command(cmd, timeout=30)

    if not success:
        if "TIMEOUT" in stderr:
            print(f"[TIMEOUT] {env_name}: CUDA test timed out (likely CPU-only PyTorch)")
            return {"environment": env_name, "status": "cuda_timeout", "pytorch_version": pytorch_version}
        else:
            print(f"[ERROR] {env_name}: CUDA test failed")
            print(f"   Error: {stderr}")
            return {"environment": env_name, "status": "cuda_test_failed", "error": stderr, "pytorch_version": pytorch_version}

    cuda_available = cuda_available.strip().lower() == "true"

    if cuda_available:
        print(f"[PASS] {env_name}: CUDA Available")

        # Get detailed CUDA info using conda run
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Getting CUDA details...")
        python_code = '''import torch;
print(f"CUDA_VERSION:{torch.version.cuda}");
print(f"DEVICE_COUNT:{torch.cuda.device_count()}");
print(f"GPU_NAME:{torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'N/A'}")'''
        cmd = f'conda run -n {env_name} python -c "{python_code}"'
        success, cuda_details, stderr = run_command(cmd, timeout=20)

        cuda_info = {}
        if success:
            for line in cuda_details.split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    cuda_info[key] = value.strip()

        return {
            "environment": env_name,
            "status": "cuda_available",
            "pytorch_version": pytorch_version,
            "cuda_info": cuda_info
        }
    else:
        print(f"[FAIL] {env_name}: CUDA Not Available (CPU-only PyTorch)")
        return {
            "environment": env_name,
            "status": "cuda_not_available",
            "pytorch_version": pytorch_version
        }

def main():
    """Test all environments"""
    print("Computer Vision Environment CUDA Test Suite")
    print("=" * 60)
    print("Testing all 4 environments for PyTorch CUDA support...")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Define environments to test
    environments = [
        {
            "name": "droid-slam",
            "script": "activate_droid-slam.bat",
            "description": "DROID-SLAM SLAM system"
        },
        {
            "name": "prompthmr",
            "script": "activate_prompthmr.bat",
            "description": "PromptHMR human mesh recovery"
        },
        {
            "name": "whac",
            "script": "activate_whac.bat",
            "description": "WHAC motion capture"
        },
        {
            "name": "hybrik",
            "script": "activate_hybrik.bat",
            "description": "HybrIK 3D human pose"
        }
    ]

    # Test each environment
    results = []
    start_time = time.time()

    for env in environments:
        result = test_environment(env["name"], env["script"])
        result["description"] = env["description"]
        results.append(result)

        # Small delay between environments
        time.sleep(2)

    total_time = time.time() - start_time

    # Summary Report
    print(f"\n{'='*60}")
    print("ENVIRONMENT TEST SUMMARY")
    print(f"{'='*60}")
    print(f"Total test time: {total_time:.1f} seconds")
    print(f"Completed at: {datetime.now().strftime('%H:%M:%S')}")

    passed = 0
    failed = 0

    for result in results:
        env_name = result["environment"].upper()
        status = result["status"]
        pytorch_version = result.get("pytorch_version", "N/A")

        if status == "cuda_available":
            print(f"[PASS] {env_name:<12} | PyTorch {pytorch_version:<10} | CUDA OK | {result.get('cuda_info', {}).get('GPU_NAME', 'N/A')}")
            passed += 1
        else:
            status_map = {
                "activation_failed": "Activation Failed",
                "pytorch_import_failed": "Import Failed",
                "cuda_timeout": "CUDA Timeout",
                "cuda_test_failed": "CUDA Error",
                "cuda_not_available": "CPU Only"
            }
            print(f"[FAIL] {env_name:<12} | PyTorch {pytorch_version:<10} | {status_map.get(status, status)}")
            failed += 1

    print(f"\nResults: {passed} passed, {failed} failed")

    # Save detailed report
    report_file = f"environment_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, 'w') as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "total_time_seconds": total_time,
            "summary": {"passed": passed, "failed": failed, "total": len(results)},
            "results": results
        }, f, indent=2)

    print(f"Detailed report saved to: {report_file}")

    # Recommendations
    print(f"\nRECOMMENDATIONS:")
    if failed == 0:
        print("All environments ready! Run: setup_all.bat")
    else:
        print("Some environments need attention before running setup_all.bat")
        print("   - Check CPU-only PyTorch installations")
        print("   - Verify CUDA driver installation")
        print("   - Review environment YAML files")

    return 0 if failed == 0 else 1

if __name__ == "__main__":
    sys.exit(main())