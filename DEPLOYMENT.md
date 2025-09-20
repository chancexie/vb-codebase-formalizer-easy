# Air-Gapped Deployment Guide

## Quick Start

1. **On a machine with internet access:**
   ```bash
   python3 prepare-offline-package.py
   ```

2. **Copy the `deploy/` folder to your air-gapped machine**

3. **On the air-gapped machine:**
   - Linux/macOS: `./deploy/install.sh`
   - Windows: `deploy\install.bat`

4. **Start the application:**
   - Linux/macOS: `./deploy/run.sh`
   - Windows: `deploy\run.bat`

5. **Access at:** http://localhost:8000

## What's Included

- ✅ All Python dependencies (wheels)
- ✅ Application code
- ✅ Configuration files
- ✅ Installation scripts for all platforms
- ✅ Documentation

## Package Size

The complete package is typically 50-100MB, making it easy to transfer via USB drive.

## Security

- No external network calls after installation
- All dependencies are verified and included
- Runs entirely locally

## Detailed Instructions

### Step 1: Prepare the Package (On Internet-Connected Machine)

```bash
# Navigate to your project directory
cd /path/to/vb-codebase-formalizer-easy

# Run the preparation script
python3 prepare-offline-package.py
```

This will create a `deploy/` folder containing:
- All application files
- All Python dependencies as wheel files
- Installation scripts for Windows, Linux, and macOS
- Documentation

### Step 2: Transfer to Air-Gapped Machine

Copy the entire `deploy/` folder to your air-gapped machine via:
- USB drive
- Network transfer (if available)
- Any other secure transfer method

### Step 3: Install on Air-Gapped Machine

#### Linux/macOS:
```bash
cd deploy
chmod +x install.sh
./install.sh
```

#### Windows:
```cmd
cd deploy
install.bat
```

### Step 4: Run the Application

#### Linux/macOS:
```bash
./run.sh
```

#### Windows:
```cmd
run.bat
```

### Step 5: Access the Application

Open your web browser and navigate to:
http://localhost:8000

## Manual Installation (If Scripts Fail)

If the automated scripts don't work, you can install manually:

1. **Create virtual environment:**
   ```bash
   python3 -m venv venv
   ```

2. **Activate virtual environment:**
   - Linux/macOS: `source venv/bin/activate`
   - Windows: `venv\Scripts\activate.bat`

3. **Install dependencies:**
   ```bash
   pip install --no-index --find-links ./wheels -r requirements-frozen.txt
   ```

4. **Start the application:**
   ```bash
   python3 start_server.py
   ```

## Configuration

After installation, you can configure the application:

1. **Edit `config.json`** to set your Ollama server details:
   ```json
   {
     "ollama_url": "http://your-ollama-server:11434",
     "model": "qwen2.5-coder:3b",
     "temperature": 0.1,
     "num_ctx": 4096,
     "max_chars": 400000
   }
   ```

2. **Edit `prompt.txt`** to customize the formalization instructions

## Troubleshooting

### Common Issues:

1. **Python not found:**
   - Ensure Python 3.8+ is installed
   - Check that `python3` or `python` is in your PATH

2. **Permission denied (Linux/macOS):**
   ```bash
   chmod +x install.sh run.sh
   ```

3. **Virtual environment creation fails:**
   - Check Python installation
   - Ensure you have write permissions in the directory

4. **Dependencies won't install:**
   - Verify the `wheels/` directory contains all required packages
   - Check that `requirements-frozen.txt` exists

5. **Application won't start:**
   - Check that virtual environment is activated
   - Verify all files were copied correctly
   - Check the logs in the web interface

### Getting Help:

- Check the logs in the web interface for detailed error messages
- Verify all files are present in the deploy directory
- Ensure Python 3.8+ is installed and accessible

## Security Considerations

- The application runs entirely locally
- No external network connections are made after installation
- All dependencies are included and verified
- Results are stored locally in the `results/` directory

## File Structure After Installation

```
deploy/
├── venv/                    # Virtual environment (created during install)
├── wheels/                  # Python package wheels
├── app.py                   # Main application
├── start_server.py          # Server startup script
├── config.json              # Configuration file
├── prompt.txt               # Formalization prompt template
├── static/                  # Web interface files
├── results/                 # Output directory
├── requirements-frozen.txt  # Exact dependency versions
├── install.sh              # Linux/macOS installation script
├── install.bat             # Windows installation script
├── run.sh                  # Linux/macOS run script
├── run.bat                 # Windows run script
└── README.md               # Documentation
```
