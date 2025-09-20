#!/bin/bash
# Quick fix for virtual environment activation issues

echo "=== Fixing Virtual Environment Issues ==="

# Check if we're in the deploy directory
if [ ! -f "start_server.py" ]; then
    echo "Error: Please run this script from the deploy directory"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Error: Virtual environment not found. Please run install.sh first."
    exit 1
fi

echo "✓ Virtual environment found"

# Activate virtual environment and test
echo "Testing virtual environment activation..."
source venv/bin/activate

# Check if uvicorn is available
if python3 -c "import uvicorn" 2>/dev/null; then
    echo "✓ uvicorn is available in virtual environment"
else
    echo "❌ uvicorn not found in virtual environment"
    echo "Reinstalling dependencies..."
    pip install --no-index --find-links ./wheels -r requirements-frozen.txt
fi

# Test the application
echo "Testing application startup..."
if python3 -c "from app import app; print('✓ Application imports successfully')" 2>/dev/null; then
    echo "✓ Application is ready to run"
    echo ""
    echo "To start the application, run:"
    echo "  source venv/bin/activate"
    echo "  python3 start_server.py"
    echo ""
    echo "Or use the run script:"
    echo "  ./run.sh"
else
    echo "❌ Application import failed"
    echo "Please check the error messages above"
fi
