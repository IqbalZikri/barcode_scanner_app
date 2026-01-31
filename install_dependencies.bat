@echo off
REM Barcode Scanner Pro - Dependency Installation Script (Windows)

title Barcode Scanner Pro - Installing Dependencies...

echo.
echo ================================
echo Installing Dependencies...
echo ================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed!
    echo Please install Python from https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo [1/5] Updating pip...
python -m pip install --upgrade pip
if %errorlevel% neq 0 (
    echo WARNING: Could not upgrade pip
)

echo.
echo [2/5] Installing PyQt5...
pip install PyQt5==5.15.9
if %errorlevel% neq 0 (
    echo ERROR: Failed to install PyQt5
    pause
    exit /b 1
)

echo.
echo [3/5] Installing MySQL and data libraries...
pip install PyMySQL==1.1.0 openpyxl==3.10.10
if %errorlevel% neq 0 (
    echo ERROR: Failed to install database libraries
    pause
    exit /b 1
)

echo.
echo [4/5] Installing barcode and image libraries...
pip install python-barcode==0.15.1 pillow==10.0.0 pyzbar==0.1.9
if %errorlevel% neq 0 (
    echo ERROR: Failed to install barcode libraries
    pause
    exit /b 1
)

echo.
echo [5/5] Installing OpenCV and security libraries...
pip install opencv-python==4.8.0.76 cryptography==41.0.3
if %errorlevel% neq 0 (
    echo WARNING: Could not install optional libraries
)

echo.
echo ================================
echo Installation Complete!
echo ================================
echo.
echo Next steps:
echo 1. Create database: CREATE DATABASE barcode_db;
echo 2. Update config.py with your MySQL credentials
echo 3. Run: python main.py
echo.
echo For detailed setup, see QUICKSTART.md or SETUP.md
echo.

pause
