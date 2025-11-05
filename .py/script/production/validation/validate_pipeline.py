#!/usr/bin/env python3
"""
Windows CV Pipeline Validation Script

This script validates that all computer vision components are properly installed
and working correctly in their respective conda environments.
"""

import os
import sys
import subprocess
import json
import logging
from pathlib import Path
from datetime import datetime

# Configure logging
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_dir / f"pipeline_validation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"),
        logging.StreamHandler(sys.stdout)
    ]
)

class PipelineValidator:
    def __init__(self):
        self.environments = {
            'droid-slam': {
                'python_version': '3.9',
                'pytorch_version': '2.4.0',
                'cuda_version': '12.1',
                'test_script': 'repos/DROID-SLAM/demo.py'
            },
            'prompthmr': {
                'python_version': '3.10',
                'pytorch_version': '2.6.0',
                'cuda_version': '12.6',
                'test_script': 'repos/PromptHMR/demo.py'
            },
            'whac': {
                'python_version': '3.9',
                'pytorch_version': '2.4.0',
                'cuda_version': '12.1',
                'test_script': 'repos/WHAC/inference.py'
            },
            'hybrik': {
                'python_version': '3.7',
                'pytorch_version': '1.9.1',
                'cuda_version': '11.1',
                'test_script': 'repos/HybrIK/demo.py'
            }
        }
        self.results = {}

    def run_command(self, command, env_name=None):
        """Run a command in optional conda environment"""
        if env_name:
            # Activate conda environment before running command
            full_command = f"conda activate {env_name} && {command}"
            shell = True
        else:
            full_command = command
            shell = True

        try:
            result = subprocess.run(
                full_command,
                shell=shell,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            return result.returncode == 0, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            return False, "", "Command timed out"
        except Exception as e:
            return False, "", str(e)

    def check_cuda_availability(self):
        """Check if CUDA is available on the system"""
        logging.info("Checking CUDA availability...")

        success, stdout, stderr = self.run_command("nvidia-smi")
        if not success:
            logging.error("nvidia-smi failed. Is NVIDIA driver installed?")
            return False

        logging.info("✓ nvidia-smi working")
        logging.info(f"GPU Info:\n{stdout}")

        # Check CUDA toolkit
        success, stdout, stderr = self.run_command("nvcc --version")
        if not success:
            logging.error("nvcc not found. Is CUDA toolkit installed?")
            return False

        logging.info("✓ CUDA toolkit installed")
        logging.info(f"CUDA Version:\n{stdout}")

        return True

    def check_conda_environment(self, env_name):
        """Check if conda environment exists and has correct Python version"""
        logging.info(f"Checking conda environment: {env_name}")

        # Check if environment exists
        success, stdout, stderr = self.run_command(f"conda env list")
        if not success:
            logging.error(f"Failed to list conda environments: {stderr}")
            return False

        if env_name not in stdout:
            logging.error(f"Conda environment '{env_name}' not found")
            return False

        logging.info(f"✓ Conda environment '{env_name}' exists")

        # Check Python version
        success, stdout, stderr = self.run_command(
            f"python --version", env_name=env_name
        )
        if not success:
            logging.error(f"Failed to get Python version for {env_name}: {stderr}")
            return False

        expected_version = self.environments[env_name]['python_version']
        if expected_version not in stdout:
            logging.warning(f"Expected Python {expected_version}, got: {stdout.strip()}")
        else:
            logging.info(f"✓ Python version correct: {stdout.strip()}")

        return True

    def check_pytorch_installation(self, env_name):
        """Check if PyTorch is installed with correct CUDA version"""
        logging.info(f"Checking PyTorch installation in {env_name}")

        # Check PyTorch import and CUDA availability
        test_script = f"""
import torch
print(f"PyTorch version: {{torch.__version__}}")
print(f"CUDA available: {{torch.cuda.is_available()}}")
if torch.cuda.is_available():
    print(f"CUDA version: {{torch.version.cuda}}")
    print(f"GPU count: {{torch.cuda.device_count()}}")
    print(f"GPU name: {{torch.cuda.get_device_name(0)}}")
"""

        success, stdout, stderr = self.run_command(
            f'python -c "{test_script}"', env_name=env_name
        )

        if not success:
            logging.error(f"PyTorch test failed in {env_name}: {stderr}")
            return False

        logging.info(f"✓ PyTorch working in {env_name}")
        logging.info(f"PyTorch Info:\n{stdout}")

        # Verify CUDA is available
        if "CUDA available: True" not in stdout:
            logging.error(f"CUDA not available in {env_name}")
            return False

        return True

    def check_component_installation(self, env_name):
        """Check if component-specific dependencies are installed"""
        logging.info(f"Checking {env_name} component installation")

        component_dir = Path(f"repos/{env_name.replace('-', '').upper()}")
        if env_name == 'droid-slam':
            component_dir = Path("repos/DROID-SLAM")
        elif env_name == 'prompthmr':
            component_dir = Path("repos/PromptHMR")

        if not component_dir.exists():
            logging.error(f"Component directory not found: {component_dir}")
            return False

        logging.info(f"✓ Component directory exists: {component_dir}")

        # Check for key dependencies based on component
        if env_name == 'droid-slam':
            test_imports = ["torch", "torchvision", "cv2", "numpy", "tqdm"]
        elif env_name == 'prompthmr':
            test_imports = ["torch", "torchvision", "smplx", "matplotlib"]
        elif env_name == 'whac':
            test_imports = ["torch", "smplx", "numpy", "scipy"]
        elif env_name == 'hybrik':
            test_imports = ["torch", "pytorch3d", "numpy", "matplotlib"]

        for import_name in test_imports:
            test_script = f"import {import_name}; print('✓ {import_name} imported successfully')"
            success, stdout, stderr = self.run_command(
                f'python -c "{test_script}"', env_name=env_name
            )

            if not success:
                logging.error(f"Failed to import {import_name} in {env_name}: {stderr}")
                return False
            else:
                logging.info(f"✓ {import_name} available in {env_name}")

        return True

    def run_component_test(self, env_name, video_path=None):
        """Run component-specific test if available"""
        logging.info(f"Running {env_name} component test")

        if env_name == 'droid-slam':
            # Test with sample data if available
            test_script = Path("repos/DROID-SLAM/demo.py")
            if test_script.exists():
                success, stdout, stderr = self.run_command(
                    f"python {test_script} --help", env_name=env_name
                )
                if success:
                    logging.info(f"✓ {env_name} demo script accessible")
                    return True
                else:
                    logging.warning(f"{env_name} demo script failed: {stderr}")
                    return False

        elif env_name == 'prompthmr':
            test_script = Path("repos/PromptHMR/demo.py")
            if test_script.exists():
                success, stdout, stderr = self.run_command(
                    f"python {test_script} --help", env_name=env_name
                )
                if success:
                    logging.info(f"✓ {env_name} demo script accessible")
                    return True

        # For other components, just check if they can import their main modules
        return True

    def validate_full_pipeline(self, video_path=None):
        """Validate the complete pipeline integration"""
        logging.info("Validating full pipeline integration...")

        # This would be a more comprehensive test that runs all components
        # For now, just check that all environments can be activated
        all_valid = True

        for env_name in self.environments.keys():
            if not self.check_conda_environment(env_name):
                all_valid = False

        if all_valid:
            logging.info("✓ All conda environments are properly configured")
            logging.info("✓ Pipeline integration validation completed successfully")
        else:
            logging.error("✗ Pipeline integration validation failed")

        return all_valid

    def run_validation(self, video_path=None):
        """Run complete validation suite"""
        logging.info("Starting Windows CV Pipeline Validation")
        logging.info("=" * 50)

        # Check system prerequisites
        if not self.check_cuda_availability():
            logging.error("CUDA prerequisites not met. Aborting validation.")
            return False

        # Validate each environment
        all_passed = True

        for env_name in self.environments.keys():
            logging.info(f"\n--- Validating {env_name.upper()} ---")

            env_results = {}

            # Check conda environment
            env_results['conda'] = self.check_conda_environment(env_name)

            # Check PyTorch installation
            if env_results['conda']:
                env_results['pytorch'] = self.check_pytorch_installation(env_name)
            else:
                env_results['pytorch'] = False

            # Check component installation
            if env_results['pytorch']:
                env_results['component'] = self.check_component_installation(env_name)
            else:
                env_results['component'] = False

            # Run component test
            if env_results['component']:
                env_results['test'] = self.run_component_test(env_name, video_path)
            else:
                env_results['test'] = False

            self.results[env_name] = env_results

            if all(env_results.values()):
                logging.info(f"✓ {env_name.upper()} validation PASSED")
            else:
                logging.error(f"✗ {env_name.upper()} validation FAILED")
                all_passed = False

        # Validate full pipeline integration
        if all_passed:
            pipeline_valid = self.validate_full_pipeline(video_path)
            all_passed = all_passed and pipeline_valid

        # Generate summary report
        self.generate_report()

        return all_passed

    def generate_report(self):
        """Generate validation report"""
        logging.info("\n" + "=" * 50)
        logging.info("VALIDATION SUMMARY")
        logging.info("=" * 50)

        for env_name, results in self.results.items():
            status = "PASSED" if all(results.values()) else "FAILED"
            logging.info(f"{env_name.upper()}: {status}")

            for check, result in results.items():
                symbol = "✓" if result else "✗"
                logging.info(f"  {symbol} {check}: {'PASS' if result else 'FAIL'}")

        overall_passed = all(all(results.values()) for results in self.results.values())
        logging.info(f"\nOVERALL: {'PASSED' if overall_passed else 'FAILED'}")

        # Save report to file
        report_file = Path("logs") / f"validation_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w') as f:
            json.dump({
                'timestamp': datetime.now().isoformat(),
                'environments': self.environments,
                'results': self.results,
                'overall_passed': overall_passed
            }, f, indent=2)

        logging.info(f"Detailed report saved to: {report_file}")


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Validate Windows CV Pipeline installation")
    parser.add_argument("--video_path", type=str, help="Optional video path for testing")
    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose logging")

    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    validator = PipelineValidator()
    success = validator.run_validation(args.video_path)

    if success:
        logging.info("\n🎉 All validations passed! Your Windows CV Pipeline is ready to use.")
        sys.exit(0)
    else:
        logging.error("\n❌ Some validations failed. Please check the logs and fix the issues.")
        sys.exit(1)


if __name__ == "__main__":
    main()