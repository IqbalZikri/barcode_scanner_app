#!/bin/bash

# Barcode Scanner Pro - Unix/Linux/Mac Launcher

echo "================================"
echo "Barcode Scanner Pro v1.0.0"
echo "================================"
echo ""

# Detect OS
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux specific setup
    echo "Detected Linux system"
    
    # Try to detect display server
    if [ -n "$WAYLAND_DISPLAY" ]; then
        echo "Using Wayland display server"
        export QT_QPA_PLATFORM=wayland
    else
        echo "Using X11 display server"
        export QT_QPA_PLATFORM=xcb
    fi
    
    # Additional Qt environment variables for stability
    export QT_AUTO_SCREEN_SCALE_FACTOR=1
    export QT_SCALE_FACTOR=1
fi

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python from https://www.python.org/downloads/"
    exit 1
fi

# Check if requirements are installed
python3 -c "import PyQt5" 2>/dev/null
if [ $? -ne 0 ]; then
    echo ""
    echo "Installing required packages..."
    echo "This may take a few minutes on first run..."
    echo ""
    
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo ""
        echo "ERROR: Failed to install requirements"
        echo ""
        echo "For Linux users, you may need system packages:"
        echo "Ubuntu/Debian: sudo apt-get install libxkbcommon-x11-0 libdbus-1-3"
        echo "Fedora/RHEL: sudo dnf install libxkbcommon-x11 dbus-libs"
        echo "Arch: sudo pacman -S libxkbcommon dbus"
        echo ""
        exit 1
    fi
fi

# Run the application
echo ""
echo "Starting Barcode Scanner Pro..."
echo ""

# Run with error handling
python3 main.py
EXIT_CODE=$?

if [ $EXIT_CODE -ne 0 ]; then
    echo ""
    echo "ERROR: Application failed with exit code $EXIT_CODE"
    echo ""
    echo "Troubleshooting:"
    echo "1. Make sure MySQL server is running"
    echo "2. Check database credentials in config.py"
    echo "3. See TROUBLESHOOT.md for more help"
    echo ""
    read -p "Press Enter to exit..."
fi

exit $EXIT_CODE
