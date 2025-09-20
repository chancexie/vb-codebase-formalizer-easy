@echo off
REM Quick fix for virtual environment activation issues

echo === Fixing Virtual Environment Issues ===

REM Check if we're in the deploy directory
if not exist "start_server.py" (
    echo Error: Please run this script from the deploy directory
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv" (
    echo Error: Virtual environment not found. Please run install.bat first.
    pause
    exit /b 1
)

echo ✓ Virtual environment found

REM Activate virtual environment and test
echo Testing virtual environment activation...
call venv\Scripts\activate.bat

REM Check if uvicorn is available
python -c "import uvicorn" >nul 2>&1
if errorlevel 1 (
    echo ❌ uvicorn not found in virtual environment
    echo Reinstalling dependencies...
    pip install --no-index --find-links ./wheels -r requirements-frozen.txt
) else (
    echo ✓ uvicorn is available in virtual environment
)

REM Test the application
echo Testing application startup...
python -c "from app import app; print('✓ Application imports successfully')" 2>nul
if errorlevel 1 (
    echo ❌ Application import failed
    echo Please check the error messages above
) else (
    echo ✓ Application is ready to run
    echo.
    echo To start the application, run:
    echo   venv\Scripts\activate.bat
    echo   python start_server.py
    echo.
    echo Or use the run script:
    echo   run.bat
)

pause
