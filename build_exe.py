#!/usr/bin/env python3
"""
Build Barcode Scanner Pro into .exe standalone executable
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

class ExeBuilder:
    def __init__(self):
        self.project_dir = Path(__file__).parent
        self.dist_dir = self.project_dir / "dist"
        self.build_dir = self.project_dir / "build"
        
    def print_header(self):
        print("\n" + "="*60)
        print("Barcode Scanner Pro - EXE Builder")
        print("="*60 + "\n")
    
    def check_pyinstaller(self):
        """Check if PyInstaller is installed"""
        print("[*] Checking PyInstaller installation...")
        try:
            import PyInstaller
            print(f"[✓] PyInstaller found: {PyInstaller.__version__}")
            return True
        except ImportError:
            print("[!] PyInstaller not found. Installing...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
            print("[✓] PyInstaller installed successfully")
            return True
    
    def clean_previous_builds(self):
        """Remove previous build artifacts"""
        print("\n[*] Cleaning previous builds...")
        if self.build_dir.exists():
            shutil.rmtree(self.build_dir)
            print("[✓] Removed build directory")
        
        if self.dist_dir.exists() and (self.dist_dir / "BarcodeScanner").exists():
            shutil.rmtree(self.dist_dir / "BarcodeScanner")
            print("[✓] Removed previous dist directory")
    
    def build_exe(self):
        """Build executable using PyInstaller"""
        print("\n[*] Building executable... (this may take a few minutes)")
        print("[*] This will create a standalone .exe file\n")
        
        cmd = [
            sys.executable,
            "-m", "PyInstaller",
            "--name=BarcodeScanner",
            "--onedir",
            "--windowed",
            "--icon=assets/barcode_icon.ico"
                if (self.project_dir / "assets" / "barcode_icon.ico").exists()
                else None,

            "--add-data=config.py:.",
            "--add-data=db:db",
            "--add-data=ui:ui",
            "--add-data=utils:utils",

            "--hidden-import=cv2",
            "--hidden-import=pyzbar",
            "--hidden-import=barcode",
            "--hidden-import=openpyxl",
            "--hidden-import=PIL",
            "--hidden-import=PyQt5",
            "--hidden-import=PyQt5.sip",

            "--collect-all=PyQt5",

            "--exclude-module=tkinter",
            "--exclude-module=matplotlib",
            "--exclude-module=scipy",
            "--exclude-module=pandas",
            "--exclude-module=tests",
            "--exclude-module=lib2to3",
            "--exclude-module=unittest",
            "--exclude-module=turtle",
            "--exclude-module=tcl",
            "--exclude-module=tk",

            "main.py"
        ]
        
        # Remove None values from command
        cmd = [c for c in cmd if c is not None]
        
        try:
            subprocess.check_call(cmd, cwd=self.project_dir)
            print("\n[✓] Executable built successfully!")
            return True
        except subprocess.CalledProcessError as e:
            print(f"\n[!] Build failed with error: {e}")
            print(f"\n[!] Note: Warnings tentang missing libraries biasanya dapat diabaikan")
            print(f"[!] jika aplikasi tetap berjalan normal.\n")
            return False
    
    def create_batch_launcher(self):
        """Create batch file launcher for .exe"""
        exe_path = self.dist_dir / "BarcodeScanner" / "BarcodeScanner.exe"
        
        if not exe_path.exists():
            print(f"[!] Exe not found at {exe_path}")
            return False
        
        launcher_path = self.dist_dir / "BarcodeScanner" / "RUN_BARCODE_SCANNER.bat"
        
        batch_content = """@echo off
setlocal enabledelayedexpansion

REM Barcode Scanner Pro - Launcher

title Barcode Scanner Pro
cd /d "%~dp0"

REM Check if executable exists
if not exist "BarcodeScanner.exe" (
    echo ERROR: BarcodeScanner.exe not found!
    pause
    exit /b 1
)

REM Run the application
start "" "BarcodeScanner.exe"

REM Keep window open in case of errors
if errorlevel 1 (
    echo An error occurred while starting the application.
    pause
)
"""
        
        with open(launcher_path, 'w') as f:
            f.write(batch_content)
        
        print(f"[✓] Created launcher: {launcher_path}")
        return True
    
    def copy_database_template(self):
        """Copy setup_database.sql to dist for reference"""
        src = self.project_dir / "setup_database.sql"
        dest = self.dist_dir / "BarcodeScanner" / "setup_database.sql"
        
        if src.exists():
            shutil.copy(src, dest)
            print(f"[✓] Copied database setup script")
        
        # Copy config.py template
        src = self.project_dir / "config.py"
        dest = self.dist_dir / "BarcodeScanner" / "config.py"
        if src.exists():
            shutil.copy(src, dest)
            print(f"[✓] Copied configuration file")
    
    def create_readme(self):
        """Create README for the exe distribution"""
        readme_path = self.dist_dir / "BarcodeScanner" / "README_EXE.txt"
        
        readme_content = """================================================================================
Barcode Scanner Pro - Standalone Executable
================================================================================

WELCOME!
--------
Terima kasih telah menggunakan Barcode Scanner Pro.
Aplikasi ini adalah versi standalone (.exe) yang sudah dikompilasi dan siap pakai.

REQUIREMENTS
------------
✓ Windows 7 atau lebih baru
✓ MySQL Server 5.7 atau lebih baru (berjalan di server terpisah)
✓ Minimal 100MB disk space

INSTALASI & SETUP
-----------------
1. Extract folder ini ke lokasi yang diinginkan
2. Edit file "config.py" dengan konfigurasi MySQL Anda:
   - DB_HOST: alamat IP atau localhost
   - DB_USER: username MySQL
   - DB_PASSWORD: password MySQL
   - DB_NAME: barcode_db

3. Buka command prompt atau PowerShell
4. Navigate ke folder ini
5. Jalankan: mysql -u root -p < setup_database.sql
6. Masukkan password MySQL saat diminta
7. Double-click "RUN_BARCODE_SCANNER.bat" untuk menjalankan aplikasi

ATAU (Lebih mudah - menggunakan Python):
--------
1. Install Python 3.8+ dari python.org
2. Buka command prompt di folder ini
3. Jalankan: pip install -r requirements.txt
4. Jalankan: python main.py

DEFAULT CREDENTIALS
-------------------
Username: admin
Password: admin

PENTING: Ubah password admin setelah login pertama kali!

TROUBLESHOOTING
---------------
Q: Error "MySQL server is not running"
A: Pastikan MySQL server sudah berjalan (lihat Windows Services)

Q: Error "Access Denied for user"
A: Periksa username dan password di config.py

Q: Aplikasi tidak bisa membuka
A: Coba jalankan dengan double-click "main.py" jika Python sudah terinstall

DATABASE SETUP
--------------
File "setup_database.sql" berisi skema database.
Jalankan di MySQL untuk membuat tabel yang diperlukan.

FILE STRUCTURE
--------------
BarcodeScanner.exe     - Aplikasi utama
config.py             - Konfigurasi MySQL
setup_database.sql    - Database schema
requirements.txt      - Python dependencies
main.py               - Source code (untuk development)

SUPPORT & DOCUMENTATION
------------------------
Lihat folder "docs" untuk dokumentasi lengkap atau hubungi developer.

Version: 1.0.0
Last Updated: 2024
================================================================================
"""
        
        with open(readme_path, 'w') as f:
            f.write(readme_content)
        
        print(f"[✓] Created README: {readme_path}")
    
    def print_summary(self):
        """Print build summary"""
        exe_path = self.dist_dir / "BarcodeScanner" / "BarcodeScanner.exe"
        
        print("\n" + "="*60)
        print("BUILD SUMMARY")
        print("="*60)
        
        if exe_path.exists():
            file_size = exe_path.stat().st_size / (1024*1024)
            print(f"\n[✓] Build SUCCESSFUL!")
            print(f"\nExecutable Location:")
            print(f"  {exe_path}")
            print(f"\nFile Size: {file_size:.2f} MB")
            print(f"\nFolder Location:")
            print(f"  {self.dist_dir / 'BarcodeScanner'}")
            
            print("\n[NEXT STEPS]")
            print("1. Edit config.py dengan MySQL credentials")
            print("2. Buat database: mysql -u root -p < setup_database.sql")
            print("3. Double-click BarcodeScanner.exe atau RUN_BARCODE_SCANNER.bat")
            print("\n[DISTRIBUTION]")
            print("Folder 'dist/BarcodeScanner' siap untuk didistribusikan!")
            print("Tidak perlu Python install di komputer tujuan.")
        else:
            print("\n[!] Build FAILED!")
            print("Exe file tidak ditemukan. Periksa output di atas.")
        
        print("\n" + "="*60 + "\n")
    
    def run(self):
        """Run the build process"""
        self.print_header()
        
        if not self.check_pyinstaller():
            return False
        
        self.clean_previous_builds()
        
        if not self.build_exe():
            return False
        
        self.create_batch_launcher()
        self.copy_database_template()
        self.create_readme()
        
        self.print_summary()
        
        return True


if __name__ == "__main__":
    builder = ExeBuilder()
    success = builder.run()
    sys.exit(0 if success else 1)
