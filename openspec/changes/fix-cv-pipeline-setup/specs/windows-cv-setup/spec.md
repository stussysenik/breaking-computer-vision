## MODIFIED Requirements

### Requirement: CV Pipeline Environment Setup

The system SHALL provide automated setup scripts in `.py/script/production/setup/` that create and configure conda environments for DROID-SLAM, PromptHMR, HybrIK, and WHAC components with all required dependencies defined in `.py/script/production/environments/*.yml` files.

#### Scenario: Environment creation with correct dependencies

- **WHEN** user runs `.\setup_update_existing.bat` in PowerShell from `.py/script/production/`
- **THEN** each environment is updated with official repositories, correct dependency versions, and CUDA support

#### Scenario: Production-grade update process

- **WHEN** user runs scripts in `.py/script/production/setup/` using PowerShell
- **THEN** the system uses --dry-run previews, --prune cleanup, error handling, and rollback mechanisms

#### Scenario: Component installation

- **WHEN** user runs scripts in `.py/script/production/setup/install_components/` using PowerShell
- **THEN** each component is installed from official repositories with correct dependencies

#### Scenario: PowerShell command execution

- **WHEN** user needs to run any manual command
- **THEN** the system provides explicit PowerShell commands with directory specification

## ADDED Requirements

### Requirement: Official Repository Integration

The system SHALL use official GitHub repositories for all CV components to ensure compatibility and access to latest updates.

#### Scenario: DROID-SLAM installation

- **WHEN** installing DROID-SLAM
- **THEN** the system clones from <https://github.com/princeton-vl/DROID-SLAM.git>

#### Scenario: Component version verification

- **WHEN** installing any component
- **THEN** the system verifies repository integrity and tag versions

### Requirement: Critical Dependency Management

The system SHALL ensure all critical dependencies for each CV component are properly installed and configured.

#### Scenario: DROID-SLAM dependencies

- **WHEN** setting up DROID-SLAM environment
- **THEN** moderngl, moderngl-window, lietorch, and torch-scatter are installed

#### Scenario: PromptHMR dependencies

- **WHEN** setting up PromptHMR environment
- **THEN** detectron2, SAM2, and other ML dependencies are installed in correct order

#### Scenario: HybrIK dependencies

- **WHEN** setting up HybrIK environment
- **THEN** pytorch3d and pycocotools are installed with Windows-compatible configurations

#### Scenario: PyTorch3D Windows installation

- **WHEN** installing pytorch3d on Windows
- **THEN** the system installs from source with Visual Studio Build Tools and correct PyTorch version matching

#### Scenario: Detectron2 Windows installation

- **WHEN** installing detectron2 on Windows
- **THEN** the system uses DGMaxime/detectron2-windows fork and pycocotools-windows

#### Scenario: pycocotools Windows installation

- **WHEN** installing pycocotools on Windows
- **THEN** the system uses pycocotools-windows package with Cython pre-installed

#### Scenario: WHAC dependencies

- **WHEN** setting up WHAC environment
- **THEN** pycocotools, smplx, pyrender, and trimesh are installed

### Requirement: Environment Backup and Recovery

The system SHALL provide backup and recovery mechanisms for conda environments during updates.

#### Scenario: Pre-update backup

- **WHEN** updating environments
- **THEN** current working environments are backed up before any changes

#### Scenario: Rollback on failure

- **WHEN** environment update fails
- **THEN** the system can restore from backup with user confirmation
