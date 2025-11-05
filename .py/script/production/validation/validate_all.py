#!/usr/bin/env python3
"""
YML-Aware Complete Pipeline Validation Script
Validates all CV pipeline components against their YAML requirements
"""

import sys
import subprocess
import os
import yaml
from pathlib import Path

def run_validation_script(script_name, env_name):
    """Run a validation script in specific conda environment"""
    print(f"\n{'='*50}")
    print(f"Validating {env_name}...")
    print(f"{'='*50}")

    script_path = f"validation/{script_name}"
    if not os.path.exists(script_path):
        print(f"✗ Validation script not found: {script_path}")
        return False

    try:
        # Run in conda environment
        cmd = f"conda run -n {env_name} python {script_path}"
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)

        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)

        return result.returncode == 0
    except Exception as e:
        print(f"✗ Failed to run validation for {env_name}: {e}")
        return False

def load_yaml_requirements():
    """Load and parse YAML requirements from environment files"""
    print("Loading YAML requirements...")

    yaml_files = {
        'droid-slam': 'environments/droid-slam.yml',
        'prompthmr': 'environments/prompthmr.yml',
        'whac': 'environments/whac.yml',
        'hybrik': 'environments/hybrik.yml'
    }

    requirements = {}

    for env_name, yaml_file in yaml_files.items():
        yaml_path = Path(yaml_file)
        if yaml_path.exists():
            try:
                with open(yaml_path, 'r') as f:
                    yaml_content = yaml.safe_load(f)

                # Extract dependencies
                deps = []
                if 'dependencies' in yaml_content:
                    for dep in yaml_content['dependencies']:
                        if isinstance(dep, str):
                            deps.append(dep)
                        elif isinstance(dep, dict) and 'pip' in dep:
                            deps.extend(dep['pip'])

                requirements[env_name] = deps
                print(f"✓ Loaded {len(deps)} requirements for {env_name}")

            except Exception as e:
                print(f"✗ Failed to load {yaml_file}: {e}")
                requirements[env_name] = []
        else:
            print(f"✗ YAML file not found: {yaml_file}")
            requirements[env_name] = []

    return requirements

def validate_yaml_dependencies(env_name, requirements):
    """Validate that YAML dependencies are installed in the environment"""
    print(f"\nValidating YAML dependencies for {env_name}...")

    if not requirements:
        print("⚠ No requirements found in YAML")
        return True

    try:
        # Get list of installed packages
        cmd = f"conda run -n {env_name} python -c \"import pkg_resources; installed = [d.project_name for d in pkg_resources.working_set]; print('\\n'.join(sorted(installed)))\""
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)

        if result.returncode != 0:
            print(f"✗ Failed to get installed packages for {env_name}")
            return False

        installed_packages = set(result.stdout.strip().split('\n'))

        # Check each requirement
        missing_deps = []
        for req in requirements:
            # Clean requirement name (remove version specs)
            dep_name = req.split('==')[0].split('>=')[0].split('<=')[0].split('~=')[0].split('>')[0].split('<')[0]
            dep_name = dep_name.replace('git+', '').replace('https://github.com/', '').split('/')[-1].replace('.git', '')

            # Handle special cases
            if 'detectron2-windows' in req:
                dep_name = 'detectron2'
            elif 'segment-anything' in req:
                dep_name = 'segment_anything'

            if dep_name.lower() not in [pkg.lower() for pkg in installed_packages]:
                missing_deps.append(req)

        if missing_deps:
            print(f"✗ Missing dependencies ({len(missing_deps)}):")
            for dep in missing_deps[:5]:  # Show first 5
                print(f"  - {dep}")
            if len(missing_deps) > 5:
                print(f"  ... and {len(missing_deps) - 5} more")
            return False
        else:
            print(f"✓ All {len(requirements)} YAML dependencies are installed")
            return True

    except Exception as e:
        print(f"✗ Failed to validate dependencies for {env_name}: {e}")
        return False

def check_environments():
    """Check if conda environments exist"""
    print("Checking conda environments...")

    environments = ['droid-slam', 'prompthmr', 'whac', 'hybrik']
    existing_envs = []

    try:
        result = subprocess.run("conda env list", shell=True, capture_output=True, text=True)
        env_output = result.stdout

        for env in environments:
            if env in env_output:
                print(f"✓ {env} environment found")
                existing_envs.append(env)
            else:
                print(f"✗ {env} environment not found")

        return existing_envs
    except Exception as e:
        print(f"✗ Failed to check environments: {e}")
        return []

def main():
    print("="*60)
    print("YML-Aware Complete CV Pipeline Validation")
    print("="*60)

    # Load YAML requirements
    yaml_requirements = load_yaml_requirements()

    # Check available environments
    available_envs = check_environments()

    if not available_envs:
        print("No valid environments found. Please run setup_environments.bat first.")
        sys.exit(1)

    # Validation scripts mapping
    validation_scripts = {
        'droid-slam': 'validate_droid_slam.py',
        'prompthmr': 'validate_prompthmr.py',
        'whac': 'validate_whac.py',
        'hybrik': 'validate_hybrik.py'
    }

    results = {}

    # Run YAML dependency validation first
    print(f"\n{'='*60}")
    print("YAML DEPENDENCY VALIDATION")
    print(f"{'='*60}")

    for env in available_envs:
        if env in yaml_requirements:
            yaml_passed = validate_yaml_dependencies(env, yaml_requirements[env])
            results[f"{env}_yaml"] = yaml_passed

    # Run functional validation scripts
    print(f"\n{'='*60}")
    print("FUNCTIONAL VALIDATION")
    print(f"{'='*60}")

    for env in available_envs:
        if env in validation_scripts:
            script = validation_scripts[env]
            if os.path.exists(f"validation/{script}"):
                results[env] = run_validation_script(script, env)
            else:
                print(f"\n✗ Validation script not found for {env}: {script}")
                results[env] = False

    # Summary
    print(f"\n{'='*60}")
    print("VALIDATION SUMMARY")
    print(f"{'='*60}")

    all_passed = True
    for env in available_envs:
        print(f"\n{env.upper()}:")

        # YAML validation
        yaml_key = f"{env}_yaml"
        yaml_status = "✓ PASSED" if yaml_key in results and results[yaml_key] else "✗ FAILED"
        print(f"  YAML Dependencies: {yaml_status}")

        # Functional validation
        func_status = "✓ PASSED" if env in results and results[env] else "✗ FAILED"
        print(f"  Functional Tests: {func_status}")

        # Overall status
        env_passed = (yaml_key in results and results[yaml_key] and
                     env in results and results[env])
        if not env_passed:
            all_passed = False

    print(f"\n{'='*60}")
    if all_passed:
        print("✓ ALL VALIDATIONS PASSED!")
        print("CV pipeline is ready for production use.")
    else:
        print("✗ SOME VALIDATIONS FAILED!")
        print("Please check failed components and re-run setup.")
        print("\nTroubleshooting:")
        print("- For YAML failures: Run setup_update_existing.bat")
        print("- For functional failures: Check component-specific logs")
        sys.exit(1)

if __name__ == "__main__":
    main()