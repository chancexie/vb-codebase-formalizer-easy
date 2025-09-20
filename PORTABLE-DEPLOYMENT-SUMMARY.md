# VB Codebase Formalizer - Portable Deployment Summary

## 🚀 Quick Start (3 Steps)

### Step 1: Create Portable Package (On Internet Machine)
```bash
# Option A: Use the quick script
./create-portable-package.sh    # Linux/macOS
# or
create-portable-package.bat     # Windows

# Option B: Run directly
python3 prepare-offline-package.py
```

### Step 2: Transfer to Air-Gapped Machine
Copy the entire `deploy/` folder via USB drive or secure transfer.

### Step 3: Install & Run (On Air-Gapped Machine)
```bash
# Install
./deploy/install.sh    # Linux/macOS
# or
deploy\install.bat     # Windows

# Run
./deploy/run.sh        # Linux/macOS
# or
deploy\run.bat         # Windows
```

## 📦 What Gets Created

The `deploy/` folder contains:
- ✅ **All Python dependencies** (as wheel files)
- ✅ **Complete application** (app.py, static files, etc.)
- ✅ **Configuration files** (config.json, prompt.txt)
- ✅ **Installation scripts** (for Windows, Linux, macOS)
- ✅ **Run scripts** (for easy startup)
- ✅ **Documentation** (README.md)

## 📊 Package Details

- **Size**: ~50-100MB (fits on any USB drive)
- **Dependencies**: All included offline
- **Platforms**: Windows, Linux, macOS
- **Python**: Requires 3.8+ (but no internet needed after install)

## 🔧 Configuration

After installation, configure your Ollama settings in `deploy/config.json`:

```json
{
  "ollama_url": "http://your-ollama-server:11434",
  "model": "qwen2.5-coder:3b",
  "temperature": 0.1,
  "num_ctx": 4096,
  "max_chars": 400000
}
```

## 🌐 Access

Once running, open your browser to:
**http://localhost:8000**

## 🛠️ Troubleshooting

### Common Issues:

1. **"Python not found"**
   - Install Python 3.8+ on the air-gapped machine
   - Ensure `python3` or `python` is in PATH

2. **"Permission denied" (Linux/macOS)**
   ```bash
   chmod +x deploy/install.sh deploy/run.sh
   ```

3. **"Virtual environment creation failed"**
   - Check Python installation
   - Ensure write permissions in the directory

4. **"Dependencies won't install"**
   - Verify `deploy/wheels/` directory exists
   - Check `deploy/requirements-frozen.txt` exists

### Manual Installation (If Scripts Fail):

```bash
# 1. Create virtual environment
python3 -m venv venv

# 2. Activate it
source venv/bin/activate    # Linux/macOS
# or
venv\Scripts\activate.bat   # Windows

# 3. Install dependencies
pip install --no-index --find-links ./wheels -r requirements-frozen.txt

# 4. Start application
python3 start_server.py
```

## 🔒 Security Features

- ✅ **No internet required** after installation
- ✅ **All dependencies included** and verified
- ✅ **Runs entirely locally**
- ✅ **No external network calls**
- ✅ **Results stored locally**

## 📁 File Structure

```
deploy/
├── venv/                    # Virtual environment (created during install)
├── wheels/                  # Python package wheels (offline dependencies)
├── app.py                   # Main application
├── start_server.py          # Server startup script
├── config.json              # Configuration file
├── prompt.txt               # Formalization prompt template
├── static/                  # Web interface files
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── results/                 # Output directory
├── requirements-frozen.txt  # Exact dependency versions
├── install.sh              # Linux/macOS installation script
├── install.bat             # Windows installation script
├── run.sh                  # Linux/macOS run script
├── run.bat                 # Windows run script
└── README.md               # Documentation
```

## 🎯 Use Cases

Perfect for:
- **Air-gapped development environments**
- **Secure/classified networks**
- **Offline development teams**
- **USB-based deployment**
- **Temporary installations**

## 📞 Support

- Check the web interface logs for detailed error messages
- Verify all files are present in the deploy directory
- Ensure Python 3.8+ is installed and accessible
- Review the README.md in the deploy folder for additional help

---

**Ready to deploy!** 🚀

The VB Codebase Formalizer is now completely portable and ready for air-gapped environments.
