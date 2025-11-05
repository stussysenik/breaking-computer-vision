## Why
The current Windows CV pipeline setup has critical issues that prevent successful installation and validation of the four main components (DROID-SLAM, PromptHMR, HybrIK, WHAC). The setup scripts use incorrect repository URLs, have broken dependency management, and lack proper validation mechanisms, making it impossible to advance to the actual CV analysis stage with dancing videos.

## What Changes
- Fix repository URLs to point to official GitHub repositories
- Add missing critical dependencies (moderngl, detectron2, pytorch3d, etc.) to environment YAML files
- Implement YML-aware validation scripts that test specific dependencies and versions
- Add production-grade safeguards to environment update process (--dry-run, --prune, error handling)
- Create proper activation and validation workflows
- Add rollback mechanism for failed updates

## Impact
- Affected specs: windows-cv-setup, validation, environment-management
- Affected code:
  - `.py/script/production/environments/*.yml` (single source of truth for dependencies)
  - `.py/script/production/setup/` (environment update scripts)
  - `.py/script/production/setup/install_components/` (component installers)
  - `.py/script/production/validation/` (YML-aware validation scripts)
  - `.py/script/production/activate/` (activation scripts)
- Enables progression to the main project goal: CV analysis on dancing videos