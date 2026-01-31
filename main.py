import sys
from PyQt5.QtWidgets import QApplication, QMessageBox
from PyQt5 import uic
from db.database import Database
from ui.login_window import LoginWindow
from ui.main_window import MainWindow
import traceback
import os
import hupper

os.environ["QT_QPA_PLATFORM"] = "wayland"

class BarcodeScannerApp:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.db = None
        self.login_window = None
        self.main_window = None

    def init_database(self):
        """Initialize database connection"""
        try:
            self.db = Database()
            
            # Check if connected
            if not self.db.connection:
                raise Exception("Gagal terhubung ke database")
            
            # Initialize tables
            if not self.db.init_database():
                raise Exception("Gagal menginisialisasi database")
            
            # Create default admin user if not exists
            users, _ = self.db.get_all_users()
            if not users:
                success, error = self.db.create_user('admin', 'admin', 'admin')
                if success:
                    print("[APP] Default admin user created: admin/admin")
                else:
                    print(f"[APP] Error creating default admin: {error}")
            
            return True
        except Exception as e:
            print(f"[APP] Database initialization error: {str(e)}")
            traceback.print_exc()
            return False

    def show_login(self):
        """Show login window"""
        self.login_window = LoginWindow(self.db)
        self.login_window.login_success.connect(self.on_login_success)
        self.login_window.show()

    def on_login_success(self, user):
        """Handle successful login"""
        self.login_window.close()
        self.show_main_window(user)

    def show_main_window(self, user):
        """Show main application window"""
        self.main_window = MainWindow(self.db, user)
        self.main_window.logout_requested.connect(self.on_logout)
        self.main_window.destroyed.connect(self.on_main_window_closed)
        self.main_window.show()

    def on_logout(self):
        """Handle logout - kembali ke login window"""
        if self.main_window:
            self.main_window.close()
        self.show_login()

    def on_main_window_closed(self):
        """Handle main window close (jika langsung ditutup tanpa logout)"""
        self.show_login()

    def run(self):
        """Run application"""
        # Initialize database
        if not self.init_database():
            QMessageBox.critical(None, "Database Error",
                "Gagal terhubung ke database MySQL.\n\n"
                "Pastikan:\n"
                "1. MySQL server sudah running\n"
                "2. Database 'barcode_db' sudah dibuat\n"
                "3. Konfigurasi di config.py sudah benar")
            sys.exit(1)

        # Show login window
        self.show_login()

        # Run application
        sys.exit(self.app.exec_())

def start_app():
            try:
                scanner_app = BarcodeScannerApp()
                scanner_app.run()
            except Exception as e:
                print(f"[APP] Fatal error: {str(e)}")
                traceback.print_exc()
                sys.exit(1)


if __name__ == '__main__':
    # 1. Mulai reloader terlebih dahulu
    # Pastikan string ini merujuk ke 'nama_file.nama_fungsi'
    reloader = hupper.start_reloader('main.start_app')
    
    # 2. Pantau folder tambahan (opsional)
    # Secara default hupper memantau file .py, tapi jika Anda ingin 
    # memantau file .ui di folder 'ui', tambahkan ini:
    reloader.watch_files(['ui/login_window.ui', 'ui/main_window.ui'])
    
    # 3. Jalankan fungsi utama
    start_app()
