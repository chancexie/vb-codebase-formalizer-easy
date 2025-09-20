@echo off
REM Quick script to create portable package for air-gapped deployment

echo === VB Codebase Formalizer - Creating Portable Package ===

REM Check if Python 3 is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python 3 is not installed. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

echo ✓ Python 3 found

REM Check if we're in the right directory
if not exist "app.py" (
    echo Error: Please run this script from the VB Codebase Formalizer root directory
    echo Expected files: app.py, requirements.txt
    pause
    exit /b 1
)

if not exist "requirements.txt" (
    echo Error: Please run this script from the VB Codebase Formalizer root directory
    echo Expected files: app.py, requirements.txt
    pause
    exit /b 1
)

echo ✓ Project files found

REM Run the preparation script
echo Running package preparation...
python prepare-offline-package.py

if errorlevel 1 (
    echo Error: Package creation failed
    pause
    exit /b 1
)

echo.
echo === SUCCESS! ===
echo.
echo Portable package created in: deploy\
echo.
echo Next steps:
echo 1. Copy the 'deploy' folder to your air-gapped machine
echo 2. On the air-gapped machine, run:
echo    - Linux/macOS: ./deploy/install.sh
echo    - Windows: deploy\install.bat
echo 3. Start the application:
echo    - Linux/macOS: ./deploy/run.sh
echo    - Windows: deploy\run.bat
echo 4. Access at: http://localhost:8000
echo.
pause
