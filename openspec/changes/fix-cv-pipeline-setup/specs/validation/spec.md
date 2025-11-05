## ADDED Requirements

### Requirement: YML-Aware Dependency Validation

The system SHALL validate that each conda environment contains all dependencies specified in its corresponding `.py/script/production/environments/*.yml` file with correct versions.

#### Scenario: Environment validation

- **WHEN** user runs `.\validation\validate_all.bat` in PowerShell from `.py/script/production/`
- **THEN** each dependency from the corresponding YAML file is tested for import and functionality

#### Scenario: Version verification

- **WHEN** user runs `.\validation\validate_all.py` in PowerShell from `.py/script/production/`
- **THEN** installed package versions match or exceed YAML specifications

#### Scenario: Component-specific validation

- **WHEN** user runs `.\validation\validate_droid_slam.py` in PowerShell from `.py/script/production/`
- **THEN** moderngl, lietorch, and torch-scatter are tested for import and basic functionality

#### Scenario: CUDA validation

- **WHEN** user runs validation scripts in PowerShell from `.py/script/production/validation/`
- **THEN** CUDA availability and functionality are verified with tensor operations

### Requirement: Component Functionality Testing

The system SHALL provide specific functionality tests for each CV component beyond basic import validation.

#### Scenario: DROID-SLAM functionality test

- **WHEN** validating DROID-SLAM
- **THEN** the system tests basic SLAM operations with synthetic data

#### Scenario: PromptHMR functionality test

- **WHEN** validating PromptHMR
- **THEN** the system tests human mesh recovery with sample images

#### Scenario: HybrIK functionality test

- **WHEN** validating HybrIK
- **THEN** the system tests inverse kinematics with pose inputs

#### Scenario: WHAC functionality test

- **WHEN** validating WHAC
- **THEN** the system tests whole-body motion capture with sample data

### Requirement: Validation Reporting

The system SHALL generate comprehensive validation reports showing pass/fail status for each dependency and functionality test.

#### Scenario: Detailed validation report

- **WHEN** validation completes
- **THEN** a report shows which dependencies are installed, their versions, and test results

#### Scenario: Failure troubleshooting

- **WHEN** validation fails
- **THEN** the report provides specific error messages and resolution steps

#### Scenario: Progress tracking

- **WHEN** running validation
- **THEN** progress is shown for each component and dependency being tested
