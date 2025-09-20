# VB Codebase Formalizer - Troubleshooting Guide

## Common Issues and Solutions

### 1. "ModuleNotFoundError: No module named 'uvicorn'"

**Problem:** The application can't find the `uvicorn` module.

**Causes:**
- Virtual environment not activated
- Dependencies not installed properly
- Running with system Python instead of virtual environment Python

**Solutions:**

#### Option A: Use the Run Scripts (Recommended)
```bash
# Make sure you're in the deploy directory
cd deploy

# Use the run script (this activates the virtual environment automatically)
./run.sh    # Linux/macOS
# or
run.bat     # Windows
```

#### Option B: Manual Virtual Environment Activation
```bash
# Navigate to deploy directory
cd deploy

# Activate virtual environment
source venv/bin/activate    # Linux/macOS
# or
venv\Scripts\activate.bat   # Windows

# Verify uvicorn is available
python3 -c "import uvicorn"    # Linux/macOS
# or
python -c "import uvicorn"     # Windows

# Start the application
python3 start_server.py    # Linux/macOS
# or
python start_server.py     # Windows
```

#### Option C: Reinstall Dependencies
```bash
# Navigate to deploy directory
cd deploy

# Activate virtual environment
source venv/bin/activate    # Linux/macOS
# or
venv\Scripts\activate.bat   # Windows

# Reinstall dependencies
pip install --no-index --find-links ./wheels -r requirements-frozen.txt
```

#### Option D: Use the Fix Script
```bash
# Copy fix script to deploy directory and run
./fix-virtual-env.sh    # Linux/macOS
# or
fix-virtual-env.bat     # Windows
```

### 2. "Virtual environment not found"

**Problem:** The `venv` directory doesn't exist.

**Solution:**
```bash
# Run the installation script
./install.sh    # Linux/macOS
# or
install.bat     # Windows
```

### 3. "Permission denied" (Linux/macOS)

**Problem:** Scripts don't have execute permissions.

**Solution:**
```bash
chmod +x install.sh run.sh fix-virtual-env.sh
```

### 4. "Python not found"

**Problem:** Python 3.8+ is not installed or not in PATH.

**Solution:**
- Install Python 3.8 or higher
- Ensure `python3` (Linux/macOS) or `python` (Windows) is in your PATH
- Test with: `python3 --version` or `python --version`

### 5. "IndentationError" in start_server.py

**Problem:** The start_server.py file has incorrect indentation.

**Solution:**
```bash
# Use the fix script
python3 fix-start-server.py

# Or manually edit the file to fix indentation
```

### 6. Application starts but can't access web interface

**Problem:** Browser shows "This site can't be reached" or connection refused.

**Solutions:**
- Check that the application is running (look for "Application startup complete" message)
- Try accessing: http://127.0.0.1:8000 instead of http://localhost:8000
- Check if port 8000 is already in use
- Try a different port by editing start_server.py

### 7. "Connection refused" to Ollama

**Problem:** Can't connect to Ollama server.

**Solutions:**
- Verify Ollama server is running
- Check the URL in config.json
- Test connection in the web interface
- Ensure firewall allows connections to Ollama port (usually 11434)

## Step-by-Step Recovery Process

If nothing seems to work, follow this complete recovery process:

### 1. Clean Slate Approach
```bash
# Remove existing virtual environment
rm -rf venv    # Linux/macOS
# or
rmdir /s venv  # Windows

# Reinstall everything
./install.sh    # Linux/macOS
# or
install.bat     # Windows
```

### 2. Manual Installation
```bash
# Create virtual environment
python3 -m venv venv    # Linux/macOS
# or
python -m venv venv     # Windows

# Activate it
source venv/bin/activate    # Linux/macOS
# or
venv\Scripts\activate.bat   # Windows

# Install dependencies
pip install --no-index --find-links ./wheels -r requirements-frozen.txt

# Test installation
python3 -c "import uvicorn, fastapi; print('✓ Dependencies installed')"

# Start application
python3 start_server.py
```

### 3. Verify Everything Works
```bash
# Test imports
python3 -c "from app import app; print('✓ App imports successfully')"

# Test server startup (will run until you stop it)
python3 start_server.py
```

## Getting Help

### Check Logs
- Look at the terminal output for error messages
- Check the web interface logs section
- Look for specific error messages and search for solutions

### Verify File Structure
Ensure your deploy directory contains:
```
deploy/
├── venv/                    # Virtual environment
├── wheels/                  # Python packages
├── app.py                   # Main application
├── start_server.py          # Server script
├── config.json              # Configuration
├── prompt.txt               # Prompt template
├── static/                  # Web interface
├── requirements-frozen.txt  # Dependencies
├── install.sh              # Installation script
├── run.sh                  # Run script
└── README.md               # Documentation
```

### Test Individual Components
```bash
# Test Python
python3 --version

# Test virtual environment
source venv/bin/activate
python3 -c "import sys; print(sys.executable)"

# Test dependencies
python3 -c "import uvicorn, fastapi, httpx; print('✓ All dependencies available')"

# Test application
python3 -c "from app import app; print('✓ Application loads')"
```

## Prevention

To avoid these issues in the future:
1. Always use the run scripts (`./run.sh` or `run.bat`)
2. Don't run Python scripts directly without activating the virtual environment
3. Keep the deploy directory structure intact
4. Don't modify files in the virtual environment manually
