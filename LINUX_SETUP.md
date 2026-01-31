# Barcode Scanner Pro - Linux Setup Guide

## Overview

This guide helps you install and run Barcode Scanner Pro on Linux systems (Ubuntu, Debian, Fedora, Arch, etc.).

## Quick Start (5 minutes)

### Step 1: Automatic Setup (Recommended)

```bash
# Make the installer executable
chmod +x install_linux.sh

# Run the installer
./install_linux.sh
```

The installer will:
- Detect your Linux distribution
- Install all system dependencies (Qt5, zbar, opencv, etc.)
- Install Python packages from requirements.txt
- Verify MySQL installation
- Make run.sh executable

### Step 2: Configure MySQL

```bash
# Option 1: Create database with provided script
mysql -u root -p < setup_database.sql

# Option 2: Manual setup
mysql -u root -p
> CREATE DATABASE barcode_scanner_pro;
> CREATE USER 'barcode_user'@'localhost' IDENTIFIED BY 'your_password';
> GRANT ALL PRIVILEGES ON barcode_scanner_pro.* TO 'barcode_user'@'localhost';
> FLUSH PRIVILEGES;
> EXIT;
```

### Step 3: Update Configuration

Edit `config.py`:

```python
# Database Configuration
MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'barcode_user',      # Change this
    'password': 'your_password',  # Change this
    'database': 'barcode_scanner_pro',
    'port': 3306,
    'charset': 'utf8mb4'
}
```

### Step 4: Run Application

```bash
./run.sh
```

Default login credentials:
- Username: `admin`
- Password: `admin`

**⚠️ Change these credentials immediately!**

---

## Common Issues and Solutions

### Issue 1: "Could not load the Qt platform plugin"

#### Error Message:
```
qt.qpa.plugin: Could not load the Qt platform plugin "xcb"
This application failed to start because no Qt platform plugin could not be initialized.
```

#### Solutions:

**Solution A: Install Missing System Dependencies**

For Ubuntu/Debian:
```bash
sudo apt-get install libxkbcommon-x11-0 libdbus-1-3
```

For Fedora/RHEL:
```bash
sudo dnf install libxkbcommon-x11 dbus-libs
```

For Arch:
```bash
sudo pacman -S libxkbcommon dbus
```

**Solution B: Use Wayland Display Server**

If you're using Wayland (GNOME 3.24+):
```bash
export QT_QPA_PLATFORM=wayland
./run.sh
```

**Solution C: Force X11 Display Server**

```bash
export QT_QPA_PLATFORM=xcb
./run.sh
```

**Solution D: Reinstall PyQt5**

```bash
pip3 uninstall PyQt5 -y
pip3 install PyQt5==5.15.9
```

---

### Issue 2: "No module named 'PyQt5'"

#### Error:
```
ModuleNotFoundError: No module named 'PyQt5'
```

#### Solution:

```bash
# Install Python development headers
sudo apt-get install python3-dev libpython3-dev  # Ubuntu/Debian
# or
sudo dnf install python3-devel  # Fedora/RHEL
# or
sudo pacman -S python-dev  # Arch

# Reinstall PyQt5
pip3 install --upgrade PyQt5==5.15.9
```

---

### Issue 3: MySQL Connection Error

#### Error:
```
Cannot connect to MySQL server
Access denied for user 'barcode_user'@'localhost'
```

#### Solutions:

**Check if MySQL is running:**
```bash
# Ubuntu/Debian
sudo systemctl status mysql
sudo systemctl start mysql

# Fedora/RHEL
sudo systemctl status mysqld
sudo systemctl start mysqld

# Arch
sudo systemctl status mariadb
sudo systemctl start mariadb
```

**Verify credentials in config.py:**
```python
# Test connection manually
python3 -c "
import mysql.connector
try:
    conn = mysql.connector.connect(
        host='localhost',
        user='barcode_user',
        password='your_password',
        database='barcode_scanner_pro'
    )
    print('Connection successful!')
    conn.close()
except Exception as e:
    print(f'Connection failed: {e}')
"
```

**Reset MySQL password:**
```bash
# Ubuntu/Debian
sudo mysql -u root
> ALTER USER 'barcode_user'@'localhost' IDENTIFIED BY 'new_password';
> FLUSH PRIVILEGES;
> EXIT;
```

---

### Issue 4: Permission Denied Errors

#### Error:
```
bash: ./run.sh: Permission denied
```

#### Solution:

```bash
# Make scripts executable
chmod +x run.sh
chmod +x install_linux.sh

# Run with explicit bash
bash run.sh
```

---

### Issue 5: Missing OpenCV or Zbar Dependencies

#### Error:
```
ImportError: libGL.so.1: cannot open shared object file
libzbar.so.0: cannot open shared object file
```

#### Solutions:

**For Ubuntu/Debian:**
```bash
sudo apt-get install libgl1-mesa-glx libzbar0 libzbar-dev
```

**For Fedora/RHEL:**
```bash
sudo dnf install mesa-libGL zbar-devel
```

**For Arch:**
```bash
sudo pacman -S mesa zbar
```

---

### Issue 6: XDG_SESSION_TYPE Warning

#### Warning:
```
Warning: Ignoring XDG_SESSION_TYPE=wayland on Gnome
```

#### Solution:

This is usually just a warning and not a critical error. The run.sh script automatically handles this. If the application doesn't start:

```bash
# Try with explicit X11
export QT_QPA_PLATFORM=xcb
./run.sh

# Or try with Wayland
export QT_QPA_PLATFORM=wayland
./run.sh
```

---

### Issue 7: "ImportError: No module named 'barcode'"

#### Error:
```
ImportError: No module named 'barcode'
```

#### Solution:

```bash
# Make sure all requirements are installed
pip3 install -r requirements.txt

# Or reinstall specific packages
pip3 install python-barcode openpyxl pillow pyzbar opencv-python
```

---

## Installation by Distribution

### Ubuntu / Debian

```bash
# 1. Update system
sudo apt-get update && sudo apt-get upgrade

# 2. Run automatic installer
chmod +x install_linux.sh
./install_linux.sh

# 3. Create database
mysql -u root -p < setup_database.sql

# 4. Update config.py

# 5. Run application
./run.sh
```

### Fedora / RHEL / CentOS

```bash
# 1. Run automatic installer
chmod +x install_linux.sh
./install_linux.sh

# 2. Create database (if using MariaDB)
mysql -u root -p < setup_database.sql

# 3. Update config.py

# 4. Run application
./run.sh
```

### Arch Linux

```bash
# 1. Install dependencies manually
sudo pacman -S python python-pip qt5-base libxkbcommon zbar opencv mysql

# 2. Install Python packages
pip3 install -r requirements.txt

# 3. Create database
mysql -u root -p < setup_database.sql

# 4. Update config.py

# 5. Run application
./run.sh
```

---

## Advanced Configuration

### Custom Display Server Selection

Edit `run.sh` to force a specific display server:

```bash
# Force X11
export QT_QPA_PLATFORM=xcb
python3 main.py

# Force Wayland
export QT_QPA_PLATFORM=wayland
python3 main.py
```

### Screen Scaling

If the UI appears too small or too large:

```bash
# Disable auto scaling
export QT_AUTO_SCREEN_SCALE_FACTOR=0

# Set custom scale factor (0.5 = 50%, 2.0 = 200%)
export QT_SCALE_FACTOR=1.5

./run.sh
```

### Debugging Mode

To see detailed output:

```bash
# Run with debug output
QT_DEBUG_PLUGINS=1 python3 main.py
```

---

## Virtual Environment Setup (Optional)

For better isolation:

```bash
# 1. Create virtual environment
python3 -m venv venv

# 2. Activate it
source venv/bin/activate

# 3. Install requirements
pip3 install -r requirements.txt

# 4. Update run.sh to use venv Python
# Change: python3 main.py
# To: ./venv/bin/python main.py
```

---

## GPU Acceleration for OpenCV

To use GPU for faster barcode scanning:

```bash
# Install CUDA-enabled OpenCV
pip3 install opencv-python-headless opencv-contrib-python

# Verify GPU support
python3 -c "import cv2; print(cv2.getBuildInformation())"
```

---

## Support

If you still have issues:

1. Check `TROUBLESHOOT.md` for general troubleshooting
2. Review `config.py` MySQL credentials
3. Verify MySQL server is running: `mysql -u root -p -e "SELECT 1"`
4. Check system dependencies are installed
5. See detailed debug output: `QT_DEBUG_PLUGINS=1 ./run.sh`

---

## Next Steps

After successful installation:

1. Change default admin password (admin/admin)
2. Create user accounts with appropriate roles
3. Configure your barcode scanner device
4. Test barcode scanning functionality
5. Explore Reports and History features

Happy barcode scanning! 📱
