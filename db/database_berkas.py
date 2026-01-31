import sqlite3


def init_db():
    # Menghubungkan ke file database SQLite
    conn = sqlite3.connect("database_berkas.db")
    cursor = conn.cursor()

    # Mengaktifkan fitur Foreign Key (Wajib di SQLite)
    cursor.execute("PRAGMA foreign_keys = ON")

    # 1. Tabel Users
    # SQLite tidak mengenal ENUM, kita gunakan TEXT dengan CHECK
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
    # Perbaikan: 'IF NOT EXIST' kurang 'S', 'PRIMARY_KEY' pakai spasi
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

    # 4. Insert Admin Default
    # SQLite menggunakan 'INSERT OR IGNORE' bukan 'ON DUPLICATE KEY'
    admin_pass = "8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918"
    cursor.execute(
        """
        INSERT OR IGNORE INTO users (username, password, role) 
        VALUES ('admin', ?, 'admin')
    """,
        (admin_pass,),
    )

    conn.commit()
    conn.close()
    print("Database SQLite berhasil diinisialisasi!")


# Jalankan fungsi
if __name__ == "__main__":
    init_db()
