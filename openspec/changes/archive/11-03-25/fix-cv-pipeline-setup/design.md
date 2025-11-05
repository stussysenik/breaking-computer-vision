## Context

The project needs a functional Windows CV pipeline with four main components (DROID-SLAM, PromptHMR, HybrIK, WHAC) to analyze dancing videos. Current setup fails due to incorrect repositories, missing dependencies, and inadequate validation. User has existing conda environments with CUDA working but cannot proceed to actual CV analysis.

## Goals / Non-Goals

- Goals:
  - Functional installation of all four CV components
  - Reliable validation that confirms each component works
  - Production-grade environment management
  - Clear path to advance to video analysis stage
- Non-Goals:
  - Complete rewrite of existing working environments
  - Changing the core CV pipeline architecture
  - Adding new CV components beyond the current four

## Decisions

- Decision: Use conda environment updates with production safeguards rather than recreating environments
  - Alternatives considered: Fresh environment creation, manual pip installations, Docker containers
  - Rationale: Preserves user's existing working CUDA setup, faster update process, maintains conda environment benefits

- Decision: Create YML-aware validation scripts instead of generic import tests
  - Alternatives considered: Keep current validation, use external testing frameworks
  - Rationale: Ensures specific dependencies and versions are actually installed and working

- Decision: Fix repository URLs to official sources
  - Alternatives considered: Keep fork URLs, use alternative repositories
  - Rationale: Official repos have latest updates, proper documentation, and expected functionality

## Risks / Trade-offs

- Risk: Dependency conflicts during conda updates
  - Mitigation: Use --dry-run, implement rollback mechanism, provide manual resolution guidance
- Risk: Windows-specific compilation issues for PyTorch3D and other packages
  - Mitigation: Use precompiled wheels, provide alternative installation methods
- Trade-off: Longer setup time for comprehensive validation
  - Benefit: Reliable installation that actually works for video analysis

## Migration Plan

1. Update environment YAML files with correct dependencies
2. Create production-ready update script with safeguards
3. Implement YML-aware validation scripts
4. Test complete workflow on existing environments
5. Provide clear documentation for manual resolution if needed

## PowerShell Execution Requirements

- All commands must be run in PowerShell (not bash/cmd)
- Each command includes explicit directory specification
- Use `.py/script/production/` as working directory for all setup operations
- Users manually run PowerShell commands to avoid environment conflicts

## Open Questions

- Should we include automatic model downloading for each component?
- Do we need version locking for long-term reproducibility?
- Should we create environment snapshots before updates?
