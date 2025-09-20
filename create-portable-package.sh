#!/bin/bash
# Quick script to create portable package for air-gapped deployment

echo "=== VB Codebase Formalizer - Creating Portable Package ==="

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✓ Python 3 found"

# Check if we're in the right directory
if [ ! -f "app.py" ] || [ ! -f "requirements.txt" ]; then
    echo "Error: Please run this script from the VB Codebase Formalizer root directory"
    echo "Expected files: app.py, requirements.txt"
    exit 1
fi

echo "✓ Project files found"

# Run the preparation script
echo "Running package preparation..."
python3 prepare-offline-package.py

if [ $? -eq 0 ]; then
    echo ""
    echo "=== SUCCESS! ==="
    echo ""
    echo "Portable package created in: deploy/"
    echo ""
    echo "Next steps:"
    echo "1. Copy the 'deploy' folder to your air-gapped machine"
    echo "2. On the air-gapped machine, run:"
    echo "   - Linux/macOS: ./deploy/install.sh"
    echo "   - Windows: deploy\\install.bat"
    echo "3. Start the application:"
    echo "   - Linux/macOS: ./deploy/run.sh"
    echo "   - Windows: deploy\\run.bat"
    echo "4. Access at: http://localhost:8000"
    echo ""
    echo "Package size: $(du -sh deploy/ | cut -f1)"
else
    echo "Error: Package creation failed"
    exit 1
fi
