# Barcode Scanner Pro - Setup Guide

Panduan instalasi dan konfigurasi Barcode Scanner Pro Desktop Application

## Prasyarat

1. **Python 3.8+** - [Download](https://www.python.org/downloads/)
2. **MySQL Server** - [Download](https://www.mysql.com/downloads/)
3. **pip** - Package manager Python (biasanya sudah terinstall dengan Python)

## Langkah-Langkah Instalasi

### 1. Persiapan MySQL Database

Buka MySQL Command Line atau MySQL Workbench, jalankan perintah:

```sql
CREATE DATABASE barcode_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Atau jika ingin membuat user khusus:

```sql
CREATE DATABASE barcode_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'barcode_user'@'localhost' IDENTIFIED BY 'password123';
GRANT ALL PRIVILEGES ON barcode_db.* TO 'barcode_user'@'localhost';
FLUSH PRIVILEGES;
```

### 2. Konfigurasi Database

Edit file `config.py` dan sesuaikan dengan konfigurasi MySQL Anda:

```python
DB_CONFIG = {
    'host': 'localhost',      # Alamat host MySQL
    'user': 'root',           # Username MySQL (ubah jika menggunakan user khusus)
    'password': '',           # Password MySQL (jika ada)
    'database': 'barcode_db',
    'charset': 'utf8mb4',
    'cursorclass': 'DictCursor',
}
```

Contoh dengan user khusus:

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'barcode_user',
    'password': 'password123',
    'database': 'barcode_db',
    'charset': 'utf8mb4',
    'cursorclass': 'DictCursor',
}
```

### 3. Install Python Dependencies

Buka Command Prompt/Terminal, masuk ke folder aplikasi, lalu jalankan:

```bash
pip install -r requirements.txt
```

Atau jika ada masalah, install satu per satu:

```bash
pip install PyQt5==5.15.9
pip install PyMySQL==1.1.0
pip install python-barcode==0.15.1
pip install openpyxl==3.10.10
pip install pillow==10.0.0
pip install pyzbar==0.1.9
pip install opencv-python==4.8.0.76
pip install cryptography==41.0.3
```

### 4. Jalankan Aplikasi

```bash
python main.py
```

## Default Login Credentials

Ketika aplikasi pertama kali dijalankan, akan otomatis membuat user admin default:

- **Username**: `admin`
- **Password**: `admin`

## Struktur Folder

```
barcode_scanner_app/
├── main.py                    # File utama untuk menjalankan aplikasi
├── config.py                  # Konfigurasi aplikasi
├── requirements.txt           # Dependencies
├── SETUP.md                   # File ini
│
├── db/
│   └── database.py           # Database connection & queries
│
├── ui/
│   ├── login_window.py       # Login interface
│   └── main_window.py        # Main application interface
│
├── utils/
│   ├── barcode_handler.py    # Barcode generation logic
│   └── excel_export.py       # Excel export logic
│
├── barcodes/                 # Folder untuk menyimpan barcode image (auto created)
└── reports/                  # Folder untuk menyimpan Excel export (auto created)
```

## Fitur-Fitur

### 1. Scanner Tab
- Input barcode manual atau dari scanner device
- Input nama produk
- Input jumlah scan
- Lihat riwayat scan terbaru
- Hapus record scan

### 2. Generate Barcode Tab
- Generate barcode CODE128 dengan mudah
- Preview barcode sebelum generate
- Lihat list barcode yang sudah di-generate
- Hapus barcode yang sudah di-generate

### 3. Scan History Tab
- Lihat semua riwayat scan
- Export ke Excel (.xlsx)
- Hapus record scan

### 4. Reports Tab
- Lihat statistik scan (total, user, barcode unik)
- Export statistik ke Excel
- Refresh data real-time

### 5. Manage Users Tab (Admin Only)
- Tambah user baru
- Lihat list semua user
- Hapus user
- Atur role user (admin, operator, viewer)

## Role & Permissions

### Admin
- ✅ Scan barcode
- ✅ Generate barcode
- ✅ Export ke Excel
- ✅ Lihat reports
- ✅ Kelola user

### Operator
- ✅ Scan barcode
- ✅ Generate barcode
- ✅ Export ke Excel
- ❌ Lihat reports
- ❌ Kelola user

### Viewer
- ❌ Scan barcode
- ❌ Generate barcode
- ✅ Export ke Excel
- ✅ Lihat reports
- ❌ Kelola user

## Troubleshooting

### Error: Connection refused / Gagal terhubung ke database

**Solusi:**
1. Pastikan MySQL server sudah berjalan
   - Windows: Buka Services dan cari "MySQL" atau "MariaDB"
   - Mac: `brew services start mysql`
   - Linux: `sudo service mysql start`

2. Periksa konfigurasi di `config.py`
3. Pastikan database `barcode_db` sudah dibuat

### Error: No module named 'PyQt5'

**Solusi:**
```bash
pip install PyQt5==5.15.9
```

### Error: Permission denied when accessing barcodes folder

**Solusi:**
Pastikan folder aplikasi memiliki write permission. Buat folder secara manual jika perlu:
```bash
mkdir barcodes
mkdir reports
```

### Barcode tidak bisa di-scan dengan scanner device

**Tips:**
1. Pastikan scanner device sudah terkoneksi
2. Test scanner dengan aplikasi lain dulu
3. Scanner biasanya mengirim input seperti keyboard keystroke
4. Pastikan aplikasi sedang fokus pada input field barcode

### Excel export tidak berhasil

**Solusi:**
1. Pastikan tidak ada file Excel yang sedang dibuka dari report sebelumnya
2. Periksa folder `reports/` memiliki write permission
3. Restart aplikasi

## Tips Penggunaan

1. **Untuk Orang Tua/Non-Technical User**
   - Buat user dengan role "operator"
   - Interface sudah user-friendly dengan tombol besar dan warna jelas
   - Instruksi yang jelas di setiap tab

2. **Backup Data**
   - Export history secara berkala ke Excel
   - Data tersimpan di MySQL database
   - Untuk backup database, gunakan MySQL tools atau command line

3. **Performance**
   - Aplikasi akan lebih cepat jika MySQL server di-host lokal
   - Untuk dataset besar, lakukan export periodically untuk history

## Contact & Support

Jika ada masalah atau pertanyaan, silahkan cek:
- Database connection di `config.py`
- Pastikan semua dependencies terinstall dengan benar
- Cek console output untuk error messages detail

## Version

**Barcode Scanner Pro v1.0.0**

---

Happy Scanning! 📊
