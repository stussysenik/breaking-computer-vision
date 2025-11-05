# Windows CV Pipeline Troubleshooting Guide

## CUDA and GPU Issues

### Problem: "CUDA not available" error
**Symptoms:**
- PyTorch reports CUDA as unavailable
- `torch.cuda.is_available()` returns False

**Solutions:**
1. Verify NVIDIA driver installation:
   ```cmd
   nvidia-smi
   ```

2. Check CUDA Toolkit installation:
   ```cmd
   nvcc --version
   ```

3. Reinstall PyTorch with CUDA support:
   ```cmd
   conda install pytorch torchvision torchaudio pytorch-cuda=12.1 -c pytorch -c nvidia
   ```

4. Ensure matching CUDA versions between driver and toolkit

### Problem: Out of Memory (OOM) errors
**Symptoms:**
- RuntimeError: CUDA out of memory
- Process terminates unexpectedly

**Solutions:**
1. Reduce batch size in model configuration
2. Clear GPU cache:
   ```python
   torch.cuda.empty_cache()
   ```
3. Close other GPU applications
4. Use smaller input images

## Environment Issues

### Problem: Conda environment creation fails
**Symptoms:**
- `conda env create` command fails
- Package conflicts during installation

**Solutions:**
1. Update conda:
   ```cmd
   conda update conda
   ```

2. Clean conda cache:
   ```cmd
   conda clean --all
   ```

3. Create environment with specific solver:
   ```cmd
   conda env create -f environment.yml --solver=libmamba
   ```

### Problem: Package import errors
**Symptoms:**
- ModuleNotFoundError for specific packages
- ImportError for dependencies

**Solutions:**
1. Verify correct environment is activated:
   ```cmd
   conda list
   ```

2. Reinstall problematic package:
   ```cmd
   conda install package-name
   # or
   pip install package-name
   ```

3. Check package compatibility with Python version

## Build and Compilation Issues

### Problem: C++ compilation errors
**Symptoms:**
- Microsoft Visual C++ errors
- Build failures during package installation

**Solutions:**
1. Install Visual Studio Build Tools 2019/2022
2. Ensure C++ build tools workload is selected
3. Verify Windows SDK is installed
4. Restart computer after VS Build Tools installation

### Problem: Git submodule issues
**Symptoms:**
- Failed to clone repositories with submodules
- Missing dependency modules

**Solutions:**
1. Initialize submodules manually:
   ```cmd
   git submodule update --init --recursive
   ```

2. Check git configuration:
   ```cmd
   git config --list
   ```

3. Use alternative git client if needed

## Model Loading Issues

### Problem: Model download failures
**Symptoms:**
- Timeout errors during model downloads
- HuggingFace download failures

**Solutions:**
1. Check internet connection
2. Configure proxy settings if required:
   ```cmd
   set HTTP_PROXY=http://proxy.example.com:8080
   set HTTPS_PROXY=http://proxy.example.com:8080
   ```

3. Download models manually and place in `models/` directory

### Problem: SMPL-X model issues
**Symptoms:**
- Missing SMPL-X model files
- License/registration errors

**Solutions:**
1. Register at [smpl-x.is.tue.mpg.de](https://smpl-x.is.tue.mpg.de)
2. Download models manually
3. Place in correct directory structure:
   ```
   models/smplx/
   ├── SMPLX_FEMALE.npz
   ├── SMPLX_MALE.npz
   └── SMPLX_NEUTRAL.npz
   ```

## Performance Issues

### Problem: Slow inference speed
**Symptoms:**
- Processing takes longer than expected
- High CPU but low GPU utilization

**Solutions:**
1. Verify GPU is being used:
   ```python
   device = torch.cuda.current_device()
   print(f"Using device: {device}")
   ```

2. Enable mixed precision if supported:
   ```python
   with torch.cuda.amp.autocast():
       output = model(input)
   ```

3. Optimize input size and batch processing

### Problem: High memory usage
**Symptoms:**
- System becomes unresponsive
- Memory leaks during processing

**Solutions:**
1. Monitor memory usage:
   ```cmd
   nvidia-smi -l 1
   ```

2. Implement garbage collection:
   ```python
   import gc
   gc.collect()
   torch.cuda.empty_cache()
   ```

3. Use smaller models or quantization

## Windows-Specific Issues

### Problem: Path length limitations
**Symptoms:**
- "Path too long" errors
- File operations fail

**Solutions:**
1. Enable long path support in Windows
2. Use shorter directory names
3. Move project closer to root directory

### Problem: Permission errors
**Symptoms:**
- Access denied errors
- Unable to create files/directories

**Solutions:**
1. Run Command Prompt as Administrator
2. Check file/folder permissions
3. Disable antivirus temporarily during installation

## Getting Help

### Log Files
Check these locations for detailed error logs:
- Component-specific logs in repository directories
- Conda environment logs: `conda info --envs`
- GPU logs: `nvidia-smi -q`

### Support Resources
1. Component documentation and GitHub issues
2. PyTorch forums and documentation
3. NVIDIA developer forums
4. Stack Overflow with specific error messages

### Reporting Issues
When reporting issues, include:
- Windows version and build
- NVIDIA driver version
- CUDA Toolkit version
- Python and package versions
- Complete error messages
- Steps to reproduce