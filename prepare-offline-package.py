#!/usr/bin/env python3
"""
Prepare offline package for air-gapped deployment
Run this script on a machine with internet access to create the portable package
"""

import os
import subprocess
import sys
import shutil
from pathlib import Path

def run_command(cmd, cwd=None):
    """Run a command and return the result"""
    try:
        result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"Error running command: {cmd}")
            print(f"Error: {result.stderr}")
            return False
        return True
    except Exception as e:
        print(f"Exception running command {cmd}: {e}")
        return False

def main():
    print("=== Preparing VB Codebase Formalizer for Air-gapped Deployment ===")
    
    # Create deploy directory
    deploy_dir = Path("deploy")
    deploy_dir.mkdir(exist_ok=True)
    
    # Create wheels directory
    wheels_dir = deploy_dir / "wheels"
    wheels_dir.mkdir(exist_ok=True)
    
    print("1. Creating virtual environment for package preparation...")
    if not run_command("python3 -m venv temp_env"):
        print("Failed to create temporary environment")
        return False
    
    # Determine activation script based on OS
    if os.name == 'nt':  # Windows
        activate_cmd = "temp_env\\Scripts\\activate.bat && "
    else:  # Linux/macOS
        activate_cmd = "source temp_env/bin/activate && "
    
    print("2. Installing dependencies and downloading wheels...")
    download_cmd = f"{activate_cmd}pip download -r requirements.txt -d {wheels_dir}"
    if not run_command(download_cmd):
        print("Failed to download packages")
        return False
    
    print("3. Creating frozen requirements...")
    freeze_cmd = f"{activate_cmd}pip freeze > {deploy_dir}/requirements-frozen.txt"
    if not run_command(freeze_cmd):
        print("Failed to create frozen requirements")
        return False
    
    print("4. Copying application files...")
    files_to_copy = [
        "app.py",
        "start_server.py", 
        "config.json",
        "prompt.txt",
        "static/",
        "results/"
    ]
    
    for file_path in files_to_copy:
        src = Path(file_path)
        dst = deploy_dir / file_path
        
        if src.is_file():
            shutil.copy2(src, dst)
            print(f"  Copied {file_path}")
        elif src.is_dir():
            if dst.exists():
                shutil.rmtree(dst)
            shutil.copytree(src, dst)
            print(f"  Copied {file_path}/")
    
    print("5. Creating installation scripts...")
    
    # Create install.sh
    install_sh = """#!/bin/bash
# VB Codebase Formalizer - Air-gapped Installation Script
# For Linux/macOS systems

set -e

echo "=== VB Codebase Formalizer - Air-gapped Installation ==="

# Check if Python 3.8+ is available
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "Found Python $PYTHON_VERSION"

# Check Python version (3.8+)
if python3 -c "import sys; exit(0 if sys.version_info >= (3, 8) else 1)"; then
    echo "✓ Python version is compatible"
else
    echo "Error: Python 3.8 or higher is required. Found: $PYTHON_VERSION"
    exit 1
fi

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies from wheel files
echo "Installing dependencies from offline packages..."
pip install --no-index --find-links ./wheels -r requirements-frozen.txt

# Make scripts executable
chmod +x run.sh

echo ""
echo "=== Installation Complete! ==="
echo ""
echo "To start the application:"
echo "  ./run.sh"
echo ""
echo "Or manually:"
echo "  source venv/bin/activate"
echo "  python3 start_server.py"
echo ""
echo "The application will be available at: http://localhost:8000"
"""
    
    with open(deploy_dir / "install.sh", "w") as f:
        f.write(install_sh)
    
    # Create install.bat
    install_bat = """@echo off
REM VB Codebase Formalizer - Air-gapped Installation Script
REM For Windows systems

echo === VB Codebase Formalizer - Air-gapped Installation ===

REM Check if Python 3.8+ is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python 3 is not installed. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

echo Found Python:
python --version

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\\Scripts\\activate.bat

REM Install dependencies from wheel files
echo Installing dependencies from offline packages...
pip install --no-index --find-links ./wheels -r requirements-frozen.txt

echo.
echo === Installation Complete! ===
echo.
echo To start the application:
echo   run.bat
echo.
echo Or manually:
echo   venv\\Scripts\\activate.bat
echo   python start_server.py
echo.
echo The application will be available at: http://localhost:8000
pause
"""
    
    with open(deploy_dir / "install.bat", "w") as f:
        f.write(install_bat)
    
    # Create run.sh
    run_sh = """#!/bin/bash
# Start VB Codebase Formalizer

echo "Starting VB Codebase Formalizer..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Please run install.sh first."
    exit 1
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Verify uvicorn is available
if ! python3 -c "import uvicorn" 2>/dev/null; then
    echo "Error: uvicorn not found in virtual environment"
    echo "Please run install.sh to install dependencies"
    exit 1
fi

# Start the application
echo "Application starting at http://localhost:8000"
echo "Press Ctrl+C to stop the server"
python3 start_server.py
"""
    
    with open(deploy_dir / "run.sh", "w") as f:
        f.write(run_sh)
    
    # Create run.bat
    run_bat = """@echo off
REM Start VB Codebase Formalizer

echo Starting VB Codebase Formalizer...

REM Check if virtual environment exists
if not exist "venv" (
    echo Virtual environment not found. Please run install.bat first.
    pause
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\\Scripts\\activate.bat

REM Verify uvicorn is available
python -c "import uvicorn" >nul 2>&1
if errorlevel 1 (
    echo Error: uvicorn not found in virtual environment
    echo Please run install.bat to install dependencies
    pause
    exit /b 1
)

REM Start the application
echo Application starting at http://localhost:8000
echo Press Ctrl+C to stop the server
python start_server.py
"""
    
    with open(deploy_dir / "run.bat", "w") as f:
        f.write(run_bat)
    
    # Make scripts executable on Unix systems
    if os.name != 'nt':
        os.chmod(deploy_dir / "install.sh", 0o755)
        os.chmod(deploy_dir / "run.sh", 0o755)
    
    print("6. Creating README for deployment...")
    
    readme_content = """# VB Codebase Formalizer - Air-gapped Deployment

This package contains everything needed to run the VB Codebase Formalizer in an air-gapped environment.

## Prerequisites

- Python 3.8 or higher
- No internet connection required after installation

## Installation

### Linux/macOS:
```bash
./install.sh
```

### Windows:
```batch
install.bat
```

## Running the Application

### Linux/macOS:
```bash
./run.sh
```

### Windows:
```batch
run.bat
```

## Manual Installation (if scripts don't work)

1. Create virtual environment:
   ```bash
   python3 -m venv venv
   ```

2. Activate virtual environment:
   - Linux/macOS: `source venv/bin/activate`
   - Windows: `venv\\Scripts\\activate.bat`

3. Install dependencies:
   ```bash
   pip install --no-index --find-links ./wheels -r requirements-frozen.txt
   ```

4. Start the application:
   ```bash
   python3 start_server.py
   ```

## Accessing the Application

Once started, open your web browser and navigate to:
http://localhost:8000

## Configuration

- Edit `config.json` to configure Ollama settings
- Edit `prompt.txt` to customize the formalization prompt
- Results are saved in the `results/` directory

## Troubleshooting

- Ensure Python 3.8+ is installed
- Check that all files were copied correctly
- Verify virtual environment was created successfully
- Check logs in the web interface for detailed error messages

## Support

This is a self-contained package designed for air-gapped environments.
All dependencies are included in the `wheels/` directory.
"""
    
    with open(deploy_dir / "README.md", "w") as f:
        f.write(readme_content)
    
    print("7. Cleaning up temporary environment...")
    shutil.rmtree("temp_env")
    
    print("\n=== Package Preparation Complete! ===")
    print(f"\nPortable package created in: {deploy_dir}")
    print("\nTo deploy to air-gapped environment:")
    print("1. Copy the entire 'deploy' folder to the target machine")
    print("2. Run install.sh (Linux/macOS) or install.bat (Windows)")
    print("3. Run run.sh (Linux/macOS) or run.bat (Windows)")
    
    # Calculate package size
    total_size = sum(f.stat().st_size for f in deploy_dir.rglob('*') if f.is_file())
    print(f"\nPackage size: {total_size / 1024 / 1024:.1f} MB")

if __name__ == "__main__":
    main()
