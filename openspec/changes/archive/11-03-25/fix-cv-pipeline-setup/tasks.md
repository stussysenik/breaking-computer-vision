## 1. Update Environment YAML Files (Single Source of Truth)

- [x] 1.1 Update `.py/script/production/environments/droid-slam.yml` with moderngl, moderngl-window, lietorch, torch-scatter
- [x] 1.2 Update `.py/script/production/environments/prompthmr.yml` with detectron2, SAM2 dependencies
- [x] 1.3 Update `.py/script/production/environments/hybrik.yml` with pytorch3d (source install), pycocotools-windows
- [x] 1.4 Update `.py/script/production/environments/whac.yml` with pycocotools-windows, smplx, pyrender
- [x] 1.5 Verify all YAML syntax and dependency versions

## 2. Add Windows Build Tools and Dependencies

- [x] 2.1 Add Visual Studio Build Tools check to setup scripts
- [x] 2.2 Add Cython installation requirement for pycocotools-windows
- [x] 2.3 Add CUDA driver version validation (527.41+ for CUDA 12.1)
- [x] 2.4 Add Windows-specific dependency installation order
- [x] 2.5 Update environment YAML files with Windows-specific package versions

## 3. Fix Component Installation Scripts

- [x] 3.1 Update `.py/script/production/setup/install_components/install_droid-slam.bat` to use official princeton-vl/DROID-SLAM repository
- [x] 3.2 Update `.py/script/production/setup/install_components/install_prompthmr.bat` with DGMaxime/detectron2-windows fork
- [x] 3.3 Update `.py/script/production/setup/install_components/install_hybrik.bat` with PyTorch3D source compilation
- [x] 3.4 Update `.py/script/production/setup/install_components/install_whac.bat` with recursive submodule initialization
- [x] 3.5 Add error handling and rollback mechanisms to all installers

## 4. Update Environment Management Scripts

- [x] 4.1 Update `.py/script/production/setup_update_existing.bat` with --dry-run and --prune flags
- [x] 4.2 Add environment backup mechanism to `.py/script/production/setup_update_existing.bat`
- [x] 4.3 Add conflict detection and resolution guidance to setup scripts
- [x] 4.4 Add progress tracking and detailed logging to setup scripts
- [x] 4.5 Test update script on existing environments

## 5. Implement YML-Aware Validation Scripts (in /validation folder)

- [x] 5.1 Update `.py/script/production/validation/validate_all.py` to read and parse YAML requirements
- [x] 5.2 Update `.py/script/production/validation/validate_droid_slam.py` with moderngl, lietorch testing
- [x] 5.3 Create `.py/script/production/validation/validate_hybrik.py` with pytorch3d, pycocotools-windows testing
- [x] 5.4 Create `.py/script/production/validation/validate_whac.py` with pycocotools-windows, smplx testing
- [x] 5.5 Update `.py/script/production/validation/validate_prompthmr.py` with detectron2, SAM2 testing

## 6. Update Activation Scripts (in /activate folder)

- [x] 6.1 Update `.py/script/production/activate/activate_droid-slam.bat` with proper error handling
- [x] 6.2 Update `.py/script/production/activate/activate_prompthmr.bat` with environment validation
- [x] 6.3 Update `.py/script/production/activate/activate_hybrik.bat` with dependency checks
- [x] 6.4 Update `.py/script/production/activate/activate_whac.bat` with component verification
- [x] 6.5 Update `.py/script/production/activate/test-cuda/` scripts for comprehensive CUDA testing

## 7. Update Documentation and Final Testing

- [x] 7.1 Update `.py/script/production/README.md` with PowerShell-specific workflow instructions
- [x] 7.2 Document troubleshooting steps for common issues with explicit PowerShell commands
- [x] 7.3 Create validation usage guide with directory specifications in README.md
- [x] 7.4 Run complete setup and validation on all environments using PowerShell
- [x] 7.5 Verify each component can process test data and user can proceed to video analysis

## 8. PowerShell Execution Documentation

- [x] 8.1 Document all PowerShell commands with explicit directory paths
- [x] 8.2 Add "Run from directory: `.py/script/production/`" specifications for each command
- [x] 8.3 Create PowerShell troubleshooting guide for common shell conflicts
- [x] 8.4 Add conda activation commands in PowerShell format
- [x] 8.5 Document manual intervention steps with PowerShell syntax
