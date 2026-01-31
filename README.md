# 📊 Barcode Scanner Pro

Aplikasi Desktop Pemindai Barcode Profesional dengan Interface yang User-Friendly

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![PyQt5](https://img.shields.io/badge/PyQt5-5.15+-green.svg)
![MySQL](https://img.shields.io/badge/MySQL-5.7+-orange.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🎯 Fitur Utama

✅ **Login System dengan Role-Based Access**
- Support untuk multiple user dengan role berbeda (Admin, Operator, Viewer)
- Keamanan password dengan hashing SHA256

✅ **Barcode Scanner**
- Scan barcode secara real-time
- Support input manual atau dari scanner device
- Input nama produk dan jumlah scan

✅ **Barcode Generator**
- Generate barcode CODE128 dengan mudah
- Preview barcode sebelum generate
- Export barcode sebagai gambar

✅ **Scan History Management**
- Lihat semua riwayat scan dalam tabel
- Filter dan search capability
- Hapus record yang tidak diperlukan

✅ **Export to Excel**
- Export scan history ke format Excel (.xlsx)
- Export statistik scan
- Export user report (admin only)
- Format profesional dengan styling

✅ **Reports & Analytics**
- Dashboard dengan statistik real-time
- Total scans, unique users, unique barcodes
- Export reports untuk dokumentasi

✅ **User Management**
- Tambah user baru dengan role tertentu
- Edit role dan delete user (admin only)
- View all users dengan filter capability

## 🛠 Teknologi yang Digunakan

- **GUI Framework**: PyQt5 (desktop interface yang profesional)
- **Database**: MySQL (penyimpanan data terstruktur)
- **Barcode Generation**: python-barcode (CODE128 format)
- **Excel Export**: openpyxl (formatted Excel output)
- **OCR/Scanner Support**: pyzbar, opencv-python
- **Data Processing**: pandas untuk analisis

## 📋 Requirements

```
Python 3.8+
MySQL 5.7+
2GB RAM (minimum)
```

Lihat `requirements.txt` untuk detail lengkap semua dependencies.

## 🚀 Quick Start

### 1. Clone/Download Repository

```bash
cd barcode_scanner_app
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Setup Database

```sql
CREATE DATABASE barcode_db CHARACTER SET utf8mb4;
```

### 4. Configure Database Connection

Edit `config.py`:
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'your_password',  # Ubah sesuai MySQL Anda
    'database': 'barcode_db',
}
```

### 5. Run Application

```bash
python main.py
```

**Default Login:**
- Username: `admin`
- Password: `admin`

Lihat `SETUP.md` untuk panduan instalasi detail.

## 📖 User Guide

### Untuk Operator (Pemindai)

1. **Login** dengan username & password
2. Buka tab **Scanner**
3. Letakkan barcode di scanner atau ketik manual
4. Masukkan nama produk (opsional)
5. Klik tombol **Scan**
6. Hasil akan tersimpan otomatis di database

### Untuk Admin (Pengelola)

1. **Manage Users** - Tab tersedia untuk menambah/hapus user
2. **Generate Barcode** - Buat barcode baru untuk produk
3. **View Reports** - Lihat statistik scan dan export data
4. **Export History** - Export semua data scan ke Excel

### Fitur Export

- Klik **Export to Excel** di tab Scanner History
- File Excel akan dibuat otomatis
- Lokasi file: `./reports/`
- Format profesional dengan header dan styling

## 🔐 Security

- Password disimpan dengan hash SHA256
- Role-based access control (RBAC)
- Database connection dengan validation
- Input validation pada setiap form

## 📊 Database Schema

### Users Table
```
id, username, password, email, role, created_at
```

### Barcode Scans Table
```
id, barcode_code, product_name, scanned_by, scan_count, scanned_at
```

### Generated Barcodes Table
```
id, barcode_code, product_name, generated_by, created_at
```

## 🎨 UI/UX Highlights

- **Clean Interface** - Design minimalis namun profesional
- **Color Coded** - Warna intuitif untuk actions (Green=Generate, Blue=Info, Red=Delete)
- **Responsive Layout** - Support berbagai ukuran window
- **Large Buttons** - Perfect untuk touchscreen atau orang tua
- **Clear Messages** - Setiap action memberikan feedback yang jelas

## 🔧 Customization

### Ubah Tema Warna

Edit `config.py`:
```python
APP_CONFIG = {
    'theme_color': '#2C3E50',      # Dark blue
    'accent_color': '#3498DB',      # Light blue
}
```

### Ubah Format Barcode

Edit `config.py`:
```python
BARCODE_CONFIG = {
    'format': 'CODE128',  # Ubah ke EAN13, QR_CODE, dll
    'output_dir': './barcodes',
}
```

### Tambah Role Baru

Edit `config.py` - tambahkan di ROLES dictionary:
```python
ROLES = {
    'custom_role': {
        'can_scan': True,
        'can_generate': False,
        'can_export': True,
        'can_manage_users': False,
        'can_view_reports': False,
    }
}
```

## 📁 Project Structure

```
barcode_scanner_app/
├── main.py                    # Entry point
├── config.py                  # Configuration
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── SETUP.md                   # Detailed setup guide
│
├── db/
│   └── database.py           # Database layer
│
├── ui/
│   ├── login_window.py       # Login screen
│   └── main_window.py        # Main application
│
├── utils/
│   ├── barcode_handler.py    # Barcode generation
│   └── excel_export.py       # Excel export
│
├── barcodes/                 # Generated barcodes (auto-created)
└── reports/                  # Exported reports (auto-created)
```

## 🐛 Troubleshooting

**Q: Aplikasi tidak bisa terhubung ke database**
A: Pastikan MySQL running dan konfigurasi `config.py` benar

**Q: Scanner device tidak terdeteksi**
A: Scanner device biasanya bekerja seperti keyboard. Pastikan fokus di input field

**Q: Excel export tidak bisa dibuka**
A: Pastikan tidak ada file Excel terbuka sebelumnya

**Q: Lupa password admin**
A: Direct edit database atau reset user di MySQL

Lihat `SETUP.md` untuk troubleshooting lebih lengkap.

## 👥 Role & Permissions

| Feature | Admin | Operator | Viewer |
|---------|-------|----------|--------|
| Scan Barcode | ✅ | ✅ | ❌ |
| Generate Barcode | ✅ | ✅ | ❌ |
| Export to Excel | ✅ | ✅ | ✅ |
| View Reports | ✅ | ❌ | ✅ |
| Manage Users | ✅ | ❌ | ❌ |

## 💡 Best Practices

1. **Backup Regular** - Export history setiap minggu
2. **User Management** - Buat user khusus untuk operator
3. **Data Clean** - Delete old/invalid records secara berkala
4. **Monitor Reports** - Check statistics untuk detect issues

## 📝 License

MIT License - Gunakan sesuai kebutuhan

## 🤝 Contributing

Contributions welcome! Silahkan buat pull request atau issue untuk improvements.

## 📧 Contact

Untuk pertanyaan atau feedback, hubungi support atau buat issue di repository.

---

**Barcode Scanner Pro v1.0.0** - Made with ❤️

Happy Scanning! 📊
