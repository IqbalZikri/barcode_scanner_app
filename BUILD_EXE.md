# Barcode Scanner Pro - Build .EXE Standalone

Panduan lengkap untuk membuat aplikasi menjadi .exe standalone executable.

## Overview

Dengan mengikuti panduan ini, Anda dapat membuat aplikasi Python menjadi file .exe yang tidak memerlukan Python di komputer tujuan.

## Requirements

### Untuk Build di Windows:
- Windows 7 atau lebih baru
- Python 3.8 atau lebih baru
- ~500MB disk space untuk build process
- ~150MB untuk .exe final

### Untuk Build di Linux/Mac:
- Python 3.8 atau lebih baru
- pip dan build tools
- ~500MB disk space untuk build process

## Quick Start

### Windows Users:

```bash
# Step 1: Navigate ke folder aplikasi
cd path/to/barcode_scanner_app

# Step 2: Double-click file ini
build_exe.bat

# ATAU: Jalankan di Command Prompt
python build_exe.py
```

### Linux/Mac Users:

```bash
# Step 1: Navigate ke folder aplikasi
cd path/to/barcode_scanner_app

# Step 2: Buat script executable
chmod +x build_exe.sh

# Step 3: Jalankan build
./build_exe.sh

# ATAU: Direct build
python3 build_exe.py
```

## Detailed Build Process

### Step 1: Prepare Environment

```bash
# Install PyInstaller
pip install pyinstaller

# Verify installation
pyinstaller --version
```

### Step 2: Run Build

```bash
# Method 1: Using Python script (recommended)
python build_exe.py

# Method 2: Using batch file (Windows)
build_exe.bat

# Method 3: Using shell script (Linux/Mac)
./build_exe.sh
```

### Step 3: Monitor Build Progress

Build process akan:
1. Analyse Python dependencies
2. Bundle semua modules
3. Create executable file
4. Optimize file size
5. Generate launcher scripts

Durasi: 5-15 menit tergantung kecepatan komputer

### Step 4: Verify Build

Setelah selesai, periksa folder `dist/BarcodeScanner`:

```
dist/
└── BarcodeScanner/
    ├── BarcodeScanner.exe         (Main executable)
    ├── RUN_BARCODE_SCANNER.bat    (Launcher)
    ├── config.py                  (Configuration)
    ├── setup_database.sql         (Database schema)
    ├── requirements.txt           (Dependencies info)
    ├── README_EXE.txt             (Readme)
    └── _internal/                 (Libraries)
```

## Distribution

### Untuk Mengirim ke User:

1. **Zip folder `dist/BarcodeScanner`**
   ```bash
   # Windows: Right-click → Compress
   # Linux/Mac: tar -czf BarcodeScanner.tar.gz dist/BarcodeScanner
   ```

2. **User tinggal extract dan:**
   - Edit `config.py` dengan MySQL credentials
   - Run `setup_database.sql`
   - Double-click `BarcodeScanner.exe` atau `RUN_BARCODE_SCANNER.bat`

3. **No Python installation needed!**

## Troubleshooting

### Build Failed - Module Not Found

**Error:** `ModuleNotFoundError: No module named 'xxx'`

**Solution:**
```bash
pip install [module_name]
python build_exe.py
```

### Build Failed - Path Issues

**Error:** `FileNotFoundError` or path issues

**Solution:**
```bash
# Make sure you're in the right directory
cd path/to/barcode_scanner_app

# Verify files exist
dir main.py
dir config.py

# Try again
python build_exe.py
```

### EXE is Very Large

**Size:** 200-300MB is normal

**Reason:** Includes Python runtime + all dependencies

**Optimization:**
- Use `--onefile` in build_exe.py for single file (slower startup)
- Current `--onedir` is faster but folder-based

### MySQL Connection Error

**When running .exe:**
- Verify MySQL server is running
- Check config.py credentials
- Check firewall settings

**Solution:**
```bash
# Verify MySQL is running
mysql -u root -p

# Check if barcode_db exists
mysql -u root -p -e "SHOW DATABASES;"
```

### Windows Defender/Antivirus Warning

**Why:** PyInstaller-created executables sometimes trigger warnings

**Solution:**
1. Click "More info"
2. Click "Run anyway"
3. Or whitelist the .exe in antivirus settings

## Advanced Build Options

### Edit build_exe.py untuk customize:

```python
# Change executable name
--name=MyApp

# Create single file (slower startup)
--onefile

# Add custom icon
--icon=path/to/icon.ico

# Change window title
# (Already handled in main.py)
```

## File Structure After Build

```
barcode_scanner_app/
├── build_exe.py              ← Build script
├── build_exe.bat             ← Windows launcher
├── build_exe.sh              ← Linux/Mac launcher
├── BUILD_EXE.md              ← This file
├── dist/
│   └── BarcodeScanner/       ← Distributable folder
│       ├── BarcodeScanner.exe
│       ├── config.py
│       ├── setup_database.sql
│       ├── README_EXE.txt
│       └── _internal/        ← Auto-generated libraries
└── build/                    ← Temporary files (can delete)
```

## One-Click Distribution Package

Jika ingin membuat installer (.msi), gunakan:

```bash
pip install pyinstaller pyinstaller-hooks-contrib
# Kemudian setup dengan NSIS atau WiX
```

Tapi untuk saat ini, folder `dist/BarcodeScanner` cukup untuk distribusi.

## Performance Notes

- First run: Slower (unpacking libraries)
- Subsequent runs: Fast
- File size: 200-300MB (includes Python runtime)
- Installation: Just copy folder

## Security Notes

- .exe adalah executable yang legitimate (bukan virus)
- Scan dengan antivirus jika perlu
- User dapat verify di taskbar → Process
- Config.py berisi MySQL credentials, keep secure!

## Next Steps

1. **Run build script** (5-15 menit)
2. **Test dengan config.py Anda**
3. **Zip dist/BarcodeScanner folder**
4. **Distribute ke users**

## Support

Jika ada error saat build:

1. Check Python version: `python --version`
2. Check PyInstaller: `pip show pyinstaller`
3. Check dependencies: `pip install -r requirements.txt`
4. Try again: `python build_exe.py`

Enjoy! 🚀
