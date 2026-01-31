import sqlite3
import hashlib
from datetime import datetime
import pytz  # Install dengan: pip install pytz


class Database:
    def __init__(self, db_name="database_berkas.db"):
        self.db_name = db_name
        self.connection = None
        self.connect()

    def connect(self):
        """Membuat koneksi ke SQLite"""
        try:
            self.connection = sqlite3.connect(self.db_name)
            self.connection.execute("PRAGMA foreign_keys = ON")
            self.connection.row_factory = sqlite3.Row
            print(f"[DB] Koneksi ke {self.db_name} berhasil!")
            return True
        except sqlite3.Error as e:
            print(f"[DB] Error koneksi: {e}")
            return False

    def disconnect(self):
        """Menutup koneksi database"""
        if self.connection:
            self.connection.close()
            print("[DB] Koneksi ditutup")

    def execute_query(self, query, params=None):
        """Menjalankan query (INSERT, UPDATE, DELETE)"""
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            self.connection.commit()
            return True, None
        except sqlite3.Error as e:
            return False, str(e)

    def fetch_query(self, query, params=None):
        """Mengambil banyak data (SELECT)"""
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            result = [dict(row) for row in cursor.fetchall()]
            return result, None
        except sqlite3.Error as e:
            return None, str(e)

    def fetch_one(self, query, params=None):
        """Mengambil satu row data"""
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            row = cursor.fetchone()
            return dict(row) if row else None, None
        except sqlite3.Error as e:
            return None, str(e)

    # ==================== USER FUNCTIONS ====================
    def get_indonesia_time(self):
        # Menentukan timezone Asia/Jakarta (WIB)
        tz = pytz.timezone("Asia/Jakarta")
        # Mengambil waktu saat ini di Jakarta
        now = datetime.now(tz)
        # Format sesuai yang Anda inginkan (YYYY-MM-DD HH:MM:SS)
        return now.strftime("%Y-%m-%d %H:%M:%S")

    def create_user(self, username, password, role="operator"):
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        query = "INSERT INTO users (username, password, role) VALUES (?, ?, ?)"
        return self.execute_query(query, (username, hashed_password, role))

    def authenticate_user(self, username, password):
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        query = "SELECT * FROM users WHERE username = ? AND password = ?"
        return self.fetch_one(query, (username, hashed_password))

    def get_all_users(self):
        query = "SELECT id, username, role, created_at FROM users"
        return self.fetch_query(query)

    # ==================== DATABASE INITIALIZATION ====================

    def init_database(self):
        """Menginisialisasi tabel-tabel yang diperlukan"""
        try:
            # Gunakan self.connection yang sudah ada, jangan buat conn baru
            cursor = self.connection.cursor()

            # 1. Tabel Users
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    role TEXT CHECK(role IN ('admin', 'operator')) DEFAULT 'operator',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """
            )

            # 2. Tabel Master (generate_barcode)
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS generate_barcode (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    kode_barcode TEXT UNIQUE NOT NULL,
                    nomor_berkas TEXT,
                    tahun_berkas TEXT,
                    nama_pemohon TEXT,
                    id_user_pembuat INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (id_user_pembuat) REFERENCES users(id) ON DELETE SET NULL
                )
            """
            )

            # 3. Tabel Transaksi (scan_barcode)
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS scan_barcode (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_barcode INTEGER,
                    keterangan TEXT,
                    id_user_scan INTEGER,
                    scanned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (id_barcode) REFERENCES generate_barcode(id) ON DELETE CASCADE,
                    FOREIGN KEY (id_user_scan) REFERENCES users(id) ON DELETE SET NULL
                )
            """
            )

            self.connection.commit()
            print("[DB] Semua tabel berhasil diperiksa/dibuat.")
            return True
        except sqlite3.Error as e:
            print(f"[DB] Gagal inisialisasi tabel: {e}")
            return False

    # ==================== BARCODE & SCAN FUNCTIONS ====================

    def save_generated_barcode(
        self, kode_barcode, nomor_berkas, tahun_berkas, nama_pemohon, id_user
    ):
        waktu_sekarang = self.get_indonesia_time()
        query = """
            INSERT INTO generate_barcode (kode_barcode, nomor_berkas, tahun_berkas, nama_pemohon, id_user_pembuat, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        return self.execute_query(
            query,
            (
                kode_barcode,
                nomor_berkas,
                tahun_berkas,
                nama_pemohon,
                id_user,
                waktu_sekarang,
            ),
        )

    def delete_generated_barcode(self, barcode_id):
        query = """
            DELETE FROM generate_barcode WHERE id = ?;
        """
        return self.execute_query(query, (barcode_id,))

    def get_all_barcodes(self):
        query = """
            SELECT g.*, u.username as pembuat 
            FROM generate_barcode g
            LEFT JOIN users u ON g.id_user_pembuat = u.id
        """
        return self.fetch_query(query)

    def check_barcode_exists(self, barcode_code):
        query = "SELECT * FROM generate_barcode WHERE kode_barcode = ?"
        results, error = self.fetch_query(query, (barcode_code,))

        if error:
            return False, None, error

        if results and len(results) > 0:
            return True, results[0], None

        return False, None, None

    def record_scan(self, id_barcode, keterangan, id_user_scan):
        query = "INSERT INTO scan_barcode (id_barcode, keterangan, id_user_scan) VALUES (?, ?, ?)"
        return self.execute_query(query, (id_barcode, keterangan, id_user_scan))

    def delete_scan(self, scan_id):
        query = "DELETE FROM scan_barcode WHERE id = ?"
        return self.execute_query(query, (scan_id,))

    def get_scan_history(self, user_id=None):
        if user_id:
            query = """
                SELECT s.id, s.scanned_at, s.keterangan, g.kode_barcode, g.nama_pemohon, u.username, g.nomor_berkas, g.tahun_berkas
                FROM scan_barcode s
                JOIN generate_barcode g ON s.id_barcode = g.id
                JOIN users u ON s.id_user_scan = u.id
                WHERE s.id_user_scan = ?
                ORDER BY s.scanned_at DESC
            """
            data, error = self.fetch_query(query, (user_id,))
        else:
            query = """
            SELECT s.id, s.scanned_at, s.keterangan, g.kode_barcode, g.nama_pemohon, u.username, g.nomor_berkas, g.tahun_berkas
            FROM scan_barcode s
            JOIN generate_barcode g ON s.id_barcode = g.id
            JOIN users u ON s.id_user_scan = u.id
            ORDER BY s.scanned_at DESC
            """
            data, error = self.fetch_query(query)
        return data, error

    def get_scan_statistics(self):
        """Mendapatkan statistik scan"""
        query = """
            SELECT 
                COUNT(*) as total_scans,
                COUNT(DISTINCT id_user_scan) as total_users,
                COUNT(DISTINCT id_barcode) as total_unique_barcodes,
                DATE(MAX(scanned_at)) as last_scan_date
            FROM scan_barcode
        """
        stats, error = self.fetch_one(query)
        return stats, error
