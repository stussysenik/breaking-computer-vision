# PowerShell Execution Guide for Windows CV Pipeline

This guide provides comprehensive instructions for running the CV pipeline setup scripts using PowerShell on Windows.

## 🔧 PowerShell Setup

### **1. Check PowerShell Version**
```powershell
# Check PowerShell version (should be 5.1+ or PowerShell 7+)
$PSVersionTable.PSVersion
```

### **2. Set Execution Policy**
```powershell
# Set execution policy to allow scripts to run (run once)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Verify execution policy
Get-ExecutionPolicy
```

### **3. Verify Working Directory**
```powershell
# Navigate to the correct directory
cd "C:\Users\Shadow\Desktop\dev playground\breaking-computer-vision\.py\script\production"

# Verify location
pwd
```

## 🚀 PowerShell Commands Directory Specification

### **IMPORTANT: All commands must be run from specific directory**

**Working Directory:**
```
C:\Users\Shadow\Desktop\dev playground\breaking-computer-vision\.py\script\production\
```

### **Navigate to Working Directory**
```powershell
# Method 1: Direct path
cd "C:\Users\Shadow\Desktop\dev playground\breaking-computer-vision\.py\script\production"

# Method 2: From project root
cd ".py\script\production"
```

## 📋 Complete PowerShell Command List

### **Setup Commands**

#### **Update Existing Environments (Recommended)**
```powershell
# From .py\script\production\ directory
.\setup_update_existing.bat
```

#### **Create Fresh Environments**
```powershell
# From .py\script\production\ directory
.\setup\setup_environments.bat
```

### **Activation Commands**

#### **DROID-SLAM Environment**
```powershell
# From .py\script\production\ directory
.\activate\activate_droid-slam.bat
```

#### **PromptHMR Environment**
```powershell
# From .py\script\production\ directory
.\activate\activate_prompthmr.bat
```

#### **HybrIK Environment**
```powershell
# From .py\script\production\ directory
.\activate\activate_hybrik.bat
```

#### **WHAC Environment**
```powershell
# From .py\script\production\ directory
.\activate\activate_whac.bat
```

### **Validation Commands**

#### **Complete Pipeline Validation**
```powershell
# From .py\script\production\ directory
python validation\validate_all.py
```

#### **Individual Component Validation**
```powershell
# From .py\script\production\ directory
python validation\validate_droid_slam.py
python validation\validate_prompthmr.py
python validation\validate_hybrik.py
python validation\validate_whac.py
```

### **Troubleshooting Commands**

#### **Check CUDA Status**
```powershell
# Check NVIDIA drivers and CUDA
nvidia-smi

# Check PyTorch CUDA availability (in any activated environment)
python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}, Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"CPU\"}')"
```

#### **Environment Management**
```powershell
# List all conda environments
conda env list

# Check environment details
conda info --envs

# Remove environment (if needed)
conda env remove -n environment-name
```

#### **Build Troubleshooting**
```powershell
# Clean conda cache
conda clean --all

# Upgrade pip and setuptools
pip install --upgrade pip setuptools wheel

# Check Visual Studio Build Tools
where cl
```

## 🔍 PowerShell Script Features

### **Error Handling**
All scripts include comprehensive error handling:
- Automatic conda availability checks
- Environment activation validation
- Dependency verification
- Graceful failure with informative messages

### **Progress Tracking**
Setup scripts provide:
- Real-time progress updates
- Automatic backup creation
- Detailed logging to `backups\` directory
- Step-by-step confirmation prompts

### **Safety Features**
- **Dry-run support** for environment updates
- **Automatic backups** before changes
- **Rollback capabilities** from backup files
- **User confirmation** for destructive operations

## 🚨 Common PowerShell Issues

### **Issue 1: Execution Policy**
```powershell
# Error: Scripts are disabled on this system
# Solution:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### **Issue 2: Command Not Found**
```powershell
# Error: The term 'conda' is not recognized
# Solution: Restart PowerShell after installing Anaconda/Miniconda
# Or add conda to PATH manually
```

### **Issue 3: Path Spaces**
```powershell
# Error: Path contains spaces
# Solution: Always quote paths with spaces
cd "C:\Users\Shadow\Desktop\dev playground\breaking-computer-vision\.py\script\production"
```

### **Issue 4: PowerShell vs Command Prompt**
```powershell
# Always use PowerShell, not cmd.exe
# Verify you're in PowerShell:
# - Command Prompt: C:\>
# - PowerShell: PS C:\>
```

## 📝 PowerShell Script Examples

### **Custom Setup Script**
```powershell
# Create a custom setup script: setup_my_pipeline.ps1

Write-Host "Starting Custom CV Pipeline Setup..." -ForegroundColor Green

# Check prerequisites
Write-Host "Checking prerequisites..." -ForegroundColor Yellow
if (!(Get-Command conda -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: Conda not found" -ForegroundColor Red
    exit 1
}

if (!(Get-Command nvidia-smi -ErrorAction SilentlyContinue)) {
    Write-Host "WARNING: NVIDIA driver not found" -ForegroundColor Yellow
}

# Run setup
Write-Host "Running pipeline setup..." -ForegroundColor Yellow
.\setup_update_existing.bat

# Validate setup
Write-Host "Validating installation..." -ForegroundColor Yellow
python validation\validate_all.py

Write-Host "Setup complete!" -ForegroundColor Green
```

### **Environment Testing Script**
```powershell
# Create environment test script: test_environments.ps1

$environments = @("droid-slam", "prompthmr", "hybrik", "whac")

foreach ($env in $environments) {
    Write-Host "Testing $env environment..." -ForegroundColor Cyan

    # Activate environment
    conda activate $env

    # Run validation
    python validation\validate_$env.py

    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ $env validation passed" -ForegroundColor Green
    } else {
        Write-Host "✗ $env validation failed" -ForegroundColor Red
    }

    # Deactivate
    conda deactivate
}

Write-Host "Environment testing complete!" -ForegroundColor Green
```

## 🔄 PowerShell Workflow Automation

### **Complete Setup and Validation**
```powershell
# One-command setup and validation pipeline
function Install-CVPipeline {
    param(
        [switch]$Fresh,
        [switch]$Validate
    )

    Write-Host "Starting CV Pipeline Installation..." -ForegroundColor Green

    # Setup environments
    if ($Fresh) {
        .\setup\setup_environments.bat
    } else {
        .\setup_update_existing.bat
    }

    # Validate if requested
    if ($Validate) {
        Write-Host "Running validation..." -ForegroundColor Yellow
        python validation\validate_all.py
    }

    Write-Host "Installation complete!" -ForegroundColor Green
}

# Usage:
# Install-CVPipeline -Fresh -Validate
# Install-CVPipeline -Validate
```

### **Quick Environment Switching**
```powershell
# Quick switch function
function Switch-CVEnvironment {
    param(
        [Parameter(Mandatory=$true)]
        [ValidateSet("droid-slam", "prompthmr", "hybrik", "whac")]
        [string]$Environment
    )

    Write-Host "Activating $Environment environment..." -ForegroundColor Cyan
    .\activate\activate_$Environment.bat
}

# Usage:
# Switch-CVEnvironment droid-slam
# Switch-CVEnvironment prompthmr
```

## 📊 PowerShell Output Formatting

### **Colored Output**
All scripts use color coding:
- **Green**: Success messages
- **Yellow**: Progress/warnings
- **Red**: Errors
- **Cyan**: Information
- **White**: Standard output

### **Progress Indicators**
Setup scripts show:
- Step counters (e.g., "Step 1/4")
- Progress percentages
- Time estimates
- Completion status

## 🔧 PowerShell Profile Setup

### **Create PowerShell Profile**
```powershell
# Create profile if it doesn't exist
if (!(Test-Path $PROFILE)) {
    New-Item -Path $PROFILE -ItemType File -Force
}

# Add useful aliases to profile
Add-Content $PROFILE @"
# CV Pipeline Aliases
function cv { Set-Location "C:\Users\Shadow\Desktop\dev playground\breaking-computer-vision\.py\script\production" }
function cv-update { .\setup_update_existing.bat }
function cv-validate { python validation\validate_all.py }
function droid { .\activate\activate_droid-slam.bat }
function prompthmr { .\activate\activate_prompthmr.bat }
function hybrik { .\activate\activate_hybrik.bat }
function whac { .\activate\activate_whac.bat }
"@

# Reload profile
. $PROFILE
```

### **Use Profile Aliases**
```powershell
# Navigate to production directory
cv

# Update existing environments
cv-update

# Validate pipeline
cv-validate

# Activate environments
droid
prompthmr
hybrik
whac
```

## 🎯 Best Practices

### **1. Always Use PowerShell**
- Never use cmd.exe or bash for Windows scripts
- PowerShell provides better error handling and object manipulation

### **2. Verify Working Directory**
- Always ensure you're in the correct directory before running commands
- Use `pwd` to verify location

### **3. Check Execution Policy**
- Set execution policy once: `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser`
- Verify with: `Get-ExecutionPolicy`

### **4. Read Error Messages**
- PowerShell provides detailed error information
- Check `$LASTEXITCODE` for script exit codes

### **5. Use Quoted Paths**
- Always quote paths with spaces: `"C:\path with spaces\script"`
- Avoid ambiguous parsing issues

### **6. Validate After Setup**
- Always run validation after setup: `python validation\validate_all.py`
- Check individual component validation if needed

---

**🎉 PowerShell Ready!** You now have comprehensive PowerShell documentation for running the CV pipeline setup on Windows.