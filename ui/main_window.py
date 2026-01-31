from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, 
                             QMessageBox, QTabWidget, QTextEdit, QComboBox, QSpinBox,
                             QFileDialog, QStatusBar, QMenuBar, QMenu, QDialog, QScrollArea, QHeaderView, QFormLayout)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QIcon, QPixmap
from PyQt5.QtWidgets import QApplication
from config import APP_CONFIG, ROLES
from utils.barcode_handler import BarcodeHandler
from utils.excel_export import ExcelExporter
from db.database import Database
from datetime import datetime
import threading
import os
from PIL import Image, ImageQt
import subprocess
import platform

class MainWindow(QMainWindow):
    # Signal untuk logout
    logout_requested = pyqtSignal()
    
    def __init__(self, db, user):
        super().__init__()
        self.db = db
        self.user = user
        self.barcode_handler = BarcodeHandler()
        self.excel_exporter = ExcelExporter()
        self.permissions = ROLES.get(user['role'], {})
        self.current_barcode_id = None
        
        self.init_ui()
        self.load_data()

    def init_ui(self):
        """Initialize Main UI"""
        self.setWindowTitle(f"{APP_CONFIG['title']} - {self.user['username']} ({self.user['role']})")
        # self.setGeometry(0, 0, APP_CONFIG['window_width'], APP_CONFIG['window_height'])
        self.showMaximized()
        self.setStyleSheet(self.get_stylesheet())

        # Create menu bar
        self.create_menu_bar()

        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QVBoxLayout()
        
        # Header dengan user info
        header_layout = QHBoxLayout()
        user_label = QLabel(f"User: {self.user['username']} | Role: {self.user['role'].upper()}")
        user_label.setFont(QFont("Arial", 10, QFont.Bold))
        user_label.setStyleSheet("color: white;")
        header_layout.addWidget(user_label)
        header_layout.addStretch()
        
        # Logout button di header
        logout_btn = QPushButton("Logout")
        logout_btn.setMaximumWidth(100)
        logout_btn.setStyleSheet("""
            QPushButton {
                background-color: #E74C3C;
                color: white;
                border: none;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #C0392B;
            }
        """)
        logout_btn.clicked.connect(self.logout)
        header_layout.addWidget(logout_btn)
        
        header_widget = QWidget()
        header_widget.setLayout(header_layout)
        header_widget.setStyleSheet(f"background-color: {APP_CONFIG['theme_color']}; padding: 10px;")
        
        main_layout.addWidget(header_widget)

        # Create tabs
        self.tabs = QTabWidget()
        
        if self.permissions['can_scan']:
            self.tab_scanner = self.create_scanner_tab()
            self.tabs.addTab(self.tab_scanner, "Scanner")
        
        if self.permissions['can_generate']:
            self.tab_generator = self.create_generator_tab()
            self.tabs.addTab(self.tab_generator, "Generate Barcode")

        if self.permissions['can_export']:
            self.tab_history = self.create_history_tab()
            self.tabs.addTab(self.tab_history, "Scan History")

        if self.permissions['can_view_reports']:
            self.tab_reports = self.create_reports_tab()
            self.tabs.addTab(self.tab_reports, "Reports")

        if self.permissions['can_manage_users']:
            self.tab_users = self.create_users_tab()
            self.tabs.addTab(self.tab_users, "Manage Users")

        main_layout.addWidget(self.tabs)

        central_widget.setLayout(main_layout)

        # Status bar
        self.statusBar().showMessage("Ready")

    def create_scanner_tab(self):
        """Create Scanner Tab"""
        tab = QWidget()
        layout = QVBoxLayout()

        # Instructions
        instruction = QLabel("Masukkan barcode di bawah atau gunakan scanner device:")
        instruction.setFont(QFont("Arial", 11, QFont.Bold))
        layout.addWidget(instruction)

        # Barcode input
        input_layout = QHBoxLayout()
        input_layout.addWidget(QLabel("Barcode:"))
        self.barcode_input = QLineEdit()
        self.barcode_input.setPlaceholderText("Scan barcode di sini atau ketik manual")
        self.barcode_input.setMinimumHeight(35)
        self.barcode_input.returnPressed.connect(self.validate_and_load_barcode)
        input_layout.addWidget(self.barcode_input)
        layout.addLayout(input_layout)

        # Keterangan Berkas (Status)
        keterangan_layout = QHBoxLayout()
        keterangan_layout.addWidget(QLabel("Keterangan Berkas:"))
        self.keterangan_input = QComboBox()
        self.keterangan_input.addItems(['Masuk', 'K1', 'Pengukuran', 'K2', 'Loket'])
        self.keterangan_input.setMinimumHeight(35)
        self.keterangan_input.setMaximumWidth(200)
        keterangan_layout.addWidget(self.keterangan_input)
        keterangan_layout.addStretch()
        layout.addLayout(keterangan_layout)

        # Buttons
        button_layout = QHBoxLayout()
        
        clear_btn = QPushButton("Clear")
        clear_btn.setMinimumHeight(40)
        clear_btn.setMinimumWidth(150)
        clear_btn.setStyleSheet(self.get_button_stylesheet("#95A5A6"))
        clear_btn.clicked.connect(self.clear_scanner_form)
        button_layout.addWidget(clear_btn)
        button_layout.addStretch()

        layout.addLayout(button_layout)

        # Recent scans
        layout.addSpacing(20)
        layout.addWidget(QLabel("Recent Scans:"))

        self.recent_scans_table = QTableWidget()
        
        # Definisikan label dalam list agar mudah dikelola
        column_labels = [
            "Nomor", "Barcode", "Nomor Berkas", "Tahun Berkas", 
            "Nama Pemohon", "Keterangan", "Scan By", "Waktu Scan", "Action"
        ]
        
        self.recent_scans_table.setColumnCount(len(column_labels))
        self.recent_scans_table.setHorizontalHeaderLabels(column_labels)
        
        # Konfigurasi Dasar
        self.recent_scans_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.recent_scans_table.setMinimumHeight(300)
        self.recent_scans_table.setShowGrid(False)
        self.recent_scans_table.setAlternatingRowColors(True)
        self.recent_scans_table.setSelectionBehavior(QTableWidget.SelectRows) # Opsional: seleksi satu baris penuh

        # Konfigurasi Header
        header = self.recent_scans_table.horizontalHeader()                        
            
        # 2. Kolom yang isinya bisa panjang (Stretch untuk penuhi ruang)
        header.setSectionResizeMode(1, QHeaderView.Stretch) # Nomor
        header.setSectionResizeMode(2, QHeaderView.Stretch) # Barcode
        header.setSectionResizeMode(3, QHeaderView.Stretch) # Nomor Berkas
        header.setSectionResizeMode(4, QHeaderView.Stretch) # Nama Pemohon
        header.setSectionResizeMode(5, QHeaderView.Stretch) # Keterangan
        header.setSectionResizeMode(6, QHeaderView.Stretch) # Scan by
        header.setSectionResizeMode(7, QHeaderView.Stretch) # Waktu Scan
        
        # 3. Kolom tombol aksi (Fixed agar ukurannya konsisten)
        header.setSectionResizeMode(8, QHeaderView.Fixed)
        self.recent_scans_table.setColumnWidth(8, 100)

        # Konfigurasi Header Vertikal & Ukuran Baris
        self.recent_scans_table.verticalHeader().setVisible(False)
        self.recent_scans_table.verticalHeader().setDefaultSectionSize(36)
        header.setFixedHeight(40) # Sedikit dipertinggi agar lebih lega

        layout.addWidget(self.recent_scans_table)

        layout.addStretch()
        tab.setLayout(layout)
        return tab

        """Create Barcode Generator Tab"""
    def create_generator_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()

        instruction = QLabel("Generate barcode CODE128:")
        instruction.setFont(QFont("Arial", 11, QFont.Bold))
        layout.addWidget(instruction)

        # Ganti bagian layout input Anda dengan ini
        form_layout = QFormLayout()
        form_layout.setSpacing(15) # Jarak antar baris
        form_layout.setContentsMargins(20, 20, 20, 20)

        # Kode Barcode
        self.kode_barcode_input = QLineEdit()
        self.kode_barcode_input.setPlaceholderText("Masukkan kode barcode (angka/teks)")
        self.kode_barcode_input.setMinimumHeight(40)
        form_layout.addRow("Kode Barcode:", self.kode_barcode_input)

        # Nomor Berkas
        self.nomor_berkas_input = QLineEdit()
        self.nomor_berkas_input.setPlaceholderText("Nomor Berkas (opsional)")
        self.nomor_berkas_input.setMinimumHeight(40)
        form_layout.addRow("Nomor Berkas:", self.nomor_berkas_input)

        # Tahun Berkas
        self.tahun_berkas_input = QLineEdit()
        self.tahun_berkas_input.setPlaceholderText("Tahun Berkas (opsional)")
        self.tahun_berkas_input.setMinimumHeight(40)
        form_layout.addRow("Tahun Berkas:", self.tahun_berkas_input)

        # Nama Pemohon
        self.nama_pemohon_input = QLineEdit()
        self.nama_pemohon_input.setPlaceholderText("Nama Pemohon (opsional)")
        self.nama_pemohon_input.setMinimumHeight(40)
        form_layout.addRow("Nama Pemohon:", self.nama_pemohon_input)

        # Tambahkan form_layout ke layout utama Anda
        layout.addLayout(form_layout)

        # Buttons
        button_layout = QHBoxLayout()

        gen_btn = QPushButton("Generate")
        gen_btn.setMinimumHeight(40)
        gen_btn.setStyleSheet(self.get_button_stylesheet("#27AE60"))
        gen_btn.clicked.connect(self.generate_barcode)
        button_layout.addWidget(gen_btn)

        preview_btn = QPushButton("Preview")
        preview_btn.setMinimumHeight(40)
        preview_btn.setStyleSheet(self.get_button_stylesheet("#3498DB"))
        preview_btn.clicked.connect(self.preview_barcode)
        button_layout.addWidget(preview_btn)

        layout.addLayout(button_layout)

        # Preview area
        layout.addSpacing(20)
        layout.addWidget(QLabel("Preview:"))
        
        self.preview_label = QLabel()
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setMinimumHeight(200)
        self.preview_label.setStyleSheet("border: 1px solid #BDC3C7; background-color: white;")
        layout.addWidget(self.preview_label)

        # Generated barcodes list
        layout.addSpacing(20)
        layout.addWidget(QLabel("Generated Barcodes:"))

        self.generated_list_table = QTableWidget()
        column_labels = [
            "Nomor", "Barcode", "Nomor Berkas", "Tahun Berkas", 
            "Nama Pemohon", "Pembuat Barcode", "Barcode Dibuat", "Action"
        ]
        
        self.generated_list_table.setColumnCount(len(column_labels))
        self.generated_list_table.setHorizontalHeaderLabels(column_labels)
        
        # Konfigurasi Dasar
        self.generated_list_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.generated_list_table.setMinimumHeight(300)
        self.generated_list_table.setShowGrid(False)
        self.generated_list_table.setAlternatingRowColors(True)
        self.generated_list_table.setSelectionBehavior(QTableWidget.SelectRows) # Opsional: seleksi satu baris penuh

        # Konfigurasi Header
        header = self.generated_list_table.horizontalHeader()                        
            
        # 2. Kolom yang isinya bisa panjang (Stretch untuk penuhi ruang)
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents) # Nomor
        header.setSectionResizeMode(1, QHeaderView.Stretch) # Barcode
        header.setSectionResizeMode(2, QHeaderView.Stretch) # Nomor Berkas
        header.setSectionResizeMode(3, QHeaderView.Stretch) # Nama Pemohon
        header.setSectionResizeMode(4, QHeaderView.Stretch) # Scan by
        header.setSectionResizeMode(5, QHeaderView.Stretch) # Scan by
        header.setSectionResizeMode(6, QHeaderView.Stretch) # Scan by


        # 3. Kolom tombol aksi (Fixed agar ukurannya konsisten)
        header.setSectionResizeMode(7, QHeaderView.Fixed)
        self.generated_list_table.setColumnWidth(8, 100)

        # Konfigurasi Header Vertikal & Ukuran Baris
        self.generated_list_table.verticalHeader().setVisible(False)
        self.generated_list_table.verticalHeader().setDefaultSectionSize(36)
        header.setFixedHeight(40) # Sedikit dipertinggi agar lebih lega

        layout.addWidget(self.generated_list_table)

        layout.addStretch()
        tab.setLayout(layout)
        return tab

    def create_history_tab(self):
        """Create Scan History Tab"""
        tab = QWidget()
        layout = QVBoxLayout()

        # Filter options
        filter_layout = QHBoxLayout()
        
        filter_layout.addWidget(QLabel("Filter:"))
        
        export_btn = QPushButton("Export to Excel")
        export_btn.setStyleSheet(self.get_button_stylesheet("#27AE60"))
        export_btn.setMinimumWidth(140)
        export_btn.setMinimumHeight(40)
        export_btn.clicked.connect(self.export_history_excel)
        filter_layout.addWidget(export_btn)
        
        refresh_btn = QPushButton("Refresh")
        refresh_btn.setStyleSheet(self.get_button_stylesheet("#3498DB"))
        refresh_btn.setMinimumWidth(80)
        refresh_btn.setMinimumHeight(40)
        refresh_btn.clicked.connect(self.refresh_history)
        filter_layout.addWidget(refresh_btn)

        filter_layout.addStretch()
        layout.addLayout(filter_layout)

        # Table
        self.history_table = QTableWidget()
        
        column_labels = [
            "Nomor", "Barcode", "Nomor Berkas", "Tahun Berkas", 
            "Nama Pemohon", "Keterangan", "Scan By", "Waktu Scan"
        ]
        
        self.history_table.setColumnCount(len(column_labels))
        self.history_table.setHorizontalHeaderLabels(column_labels)
        
        # Konfigurasi Dasar
        self.history_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.history_table.setMinimumHeight(300)
        self.history_table.setShowGrid(False)
        self.history_table.setAlternatingRowColors(True)
        self.history_table.setSelectionBehavior(QTableWidget.SelectRows) # Opsional: seleksi satu baris penuh

        # Konfigurasi Header
        header = self.history_table.horizontalHeader()                        
            
        # 2. Kolom yang isinya bisa panjang (Stretch untuk penuhi ruang)
        header.setSectionResizeMode(1, QHeaderView.Stretch) # Nomor
        header.setSectionResizeMode(2, QHeaderView.Stretch) # Barcode
        header.setSectionResizeMode(3, QHeaderView.Stretch) # Nomor Berkas
        header.setSectionResizeMode(4, QHeaderView.Stretch) # Nama Pemohon
        header.setSectionResizeMode(5, QHeaderView.Stretch) # Keterangan
        header.setSectionResizeMode(6, QHeaderView.Stretch) # Scan by
        header.setSectionResizeMode(7, QHeaderView.Stretch) # Waktu Scan 

        # Konfigurasi Header Vertikal & Ukuran Baris
        self.history_table.verticalHeader().setVisible(False)
        self.history_table.verticalHeader().setDefaultSectionSize(36)
        header.setFixedHeight(40) # Sedikit dipertinggi agar lebih lega
        layout.addWidget(self.history_table)

        tab.setLayout(layout)
        return tab

    def create_reports_tab(self):
        """Create Reports Tab"""
        tab = QWidget()
        layout = QVBoxLayout()

        title = QLabel("Scan Reports")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        layout.addWidget(title)

        # Statistics display
        stats_layout = QHBoxLayout()

        self.stat_total_scans = self.create_stat_card("Total Scans", "0")
        stats_layout.addWidget(self.stat_total_scans)

        self.stat_total_users = self.create_stat_card("Total Users", "0")
        stats_layout.addWidget(self.stat_total_users)

        self.stat_unique_barcodes = self.create_stat_card("Unique Barcodes", "0")
        stats_layout.addWidget(self.stat_unique_barcodes)

        layout.addLayout(stats_layout)

        # Export options
        layout.addSpacing(20)
        export_layout = QHBoxLayout()

        export_stats_btn = QPushButton("Export Statistics")
        export_stats_btn.setStyleSheet(self.get_button_stylesheet("#27AE60"))
        export_stats_btn.setMinimumWidth(110)
        export_stats_btn.setMinimumHeight(40)
        export_stats_btn.clicked.connect(self.export_statistics_excel)
        export_layout.addWidget(export_stats_btn)

        refresh_stats_btn = QPushButton("Refresh")
        refresh_stats_btn.setStyleSheet(self.get_button_stylesheet("#3498DB"))
        refresh_stats_btn.setMinimumWidth(80)
        refresh_stats_btn.setMinimumHeight(40)
        refresh_stats_btn.clicked.connect(self.refresh_reports)
        export_layout.addWidget(refresh_stats_btn)

        export_layout.addStretch()
        layout.addLayout(export_layout)

        layout.addStretch()
        tab.setLayout(layout)
        return tab

    def create_users_tab(self):
        """Create Users Management Tab"""
        tab = QWidget()
        layout = QVBoxLayout()

        title = QLabel("Manage Users")
        title.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addWidget(title)

        # Add user section
        add_user_layout = QHBoxLayout()
        
        add_user_layout.addWidget(QLabel("Username:"))
        self.new_username = QLineEdit()
        self.new_username.setMaximumWidth(150)
        add_user_layout.addWidget(self.new_username)
        
        add_user_layout.addWidget(QLabel("Role:"))
        self.new_role = QComboBox()
        self.new_role.addItems(['admin', 'operator'])
        add_user_layout.addWidget(self.new_role)

        add_user_layout.addWidget(QLabel("Password:"))
        self.new_password = QLineEdit()
        self.new_password.setEchoMode(QLineEdit.Password)
        self.new_password.setMaximumWidth(150)
        add_user_layout.addWidget(self.new_password)

        add_btn = QPushButton("Add User")
        add_btn.setStyleSheet(self.get_button_stylesheet("#27AE60"))
        add_btn.setMinimumWidth(70)
        add_btn.setMinimumHeight(40)
        add_btn.clicked.connect(self.add_new_user)
        add_user_layout.addWidget(add_btn)

        add_user_layout.addStretch()
        layout.addLayout(add_user_layout)

        # Users table
        layout.addSpacing(15)
        layout.addWidget(QLabel("Users List:"))

        self.users_table = QTableWidget()
        self.users_table.setColumnCount(4)
        self.users_table.setHorizontalHeaderLabels(["No", "Username", "Role", "Action"])
        self.users_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.users_table.setMinimumHeight(400)
        layout.addWidget(self.users_table)

        layout.addStretch()
        tab.setLayout(layout)
        return tab

    # ==================== METHODS ====================

    def validate_and_load_barcode(self):
        """Validate barcode dan load nama berkas otomatis"""
        barcode_code = self.barcode_input.text().strip()
        
        if not barcode_code:
            QMessageBox.warning(self, "Validation", "Kode Barcode harus diisi!")
            return
        
        # Check apakah barcode sudah terdaftar
        exists, barcode_data, error = self.db.check_barcode_exists(barcode_code)
        
        if error:
            QMessageBox.critical(self, "Error", f"Database error: {error}")
            return
        
        if not exists:
            QMessageBox.critical(self, "Error", f"Barcode tidak ditemukan!\n\nBarcode '{barcode_code}' belum terdaftar di sistem.")
            self.barcode_input.setFocus()
            self.barcode_input.selectAll()
            return
        
        # Barcode ditemukan - auto-populate file name dan simpan barcode ID
        self.id_barcode = barcode_data['id']
        
        # Langsung save setelah barcode validated
        self.save_scan()
    
    def save_scan(self):
        """Save barcode scan"""
        barcode_code = self.barcode_input.text().strip()
        keterangan = self.keterangan_input.currentText().lower()
        id_barcode = getattr(self, 'id_barcode', None)

        if not barcode_code:
            QMessageBox.warning(self, "Validation", "Barcode code harus diisi!")
            return
        
        if not id_barcode:
            QMessageBox.warning(self, "Validation", "Silakan scan atau validasi barcode terlebih dahulu!")
            return
        success, error = self.db.record_scan(id_barcode, keterangan, self.user['id'])


        if success:
            QMessageBox.information(self, "Success", "Barcode berhasil di-scan!")
            self.clear_scanner_form()
            self.refresh_recent_scans()
            self.statusBar().showMessage(f"Barcode {barcode_code} scanned successfully")
        else:
            QMessageBox.critical(self, "Error", f"Error: {error}")

    def clear_scanner_form(self):
        """Clear scanner form"""
        self.barcode_input.clear()
        self.keterangan_input.setCurrentIndex(0)
        self.barcode_input.setFocus()
        self.current_barcode_id = None

    def generate_barcode(self):
        """Generate barcode"""
        kode_barcode = self.kode_barcode_input.text().strip()
        nomor_berkas = self.nomor_berkas_input.text().strip()
        tahun_berkas = self.tahun_berkas_input.text().strip()
        nama_pemohon = self.nama_pemohon_input.text().strip()

        if not kode_barcode:
            QMessageBox.warning(self, "Validation", "Barcode code harus diisi!")
            return

        # Generate barcode
        success, result = self.barcode_handler.generate_barcode(kode_barcode)

        if success:
            # Save ke database
            db_success, db_error = self.db.save_generated_barcode(kode_barcode, nomor_berkas, tahun_berkas, nama_pemohon, self.user['id'])

            if db_success:
                QMessageBox.information(self, "Success", f"Barcode berhasil di-generate!\nPath: {result}")
                self.kode_barcode_input.clear()
                self.nomor_berkas_input.clear()
                self.preview_label.clear()
                self.load_generated_barcodes()
                self.statusBar().showMessage(f"Barcode {kode_barcode} generated successfully")
            else:
                QMessageBox.warning(self, "Warning", f"Barcode generated tapi gagal save ke DB: {db_error}")
        else:
            QMessageBox.critical(self, "Error", f"Error: {result}")

    def preview_barcode(self):
        """Preview barcode"""
        kode_barcode = self.kode_barcode_input.text().strip()

        if not kode_barcode:
            QMessageBox.warning(self, "Validation", "Barcode code harus diisi!")
            return

        success, image = self.barcode_handler.get_barcode_image(kode_barcode)

        if success:
            # Convert PIL Image to QPixmap
            pixmap = self.pil_to_pixmap(image)
            scaled_pixmap = pixmap.scaledToWidth(400, Qt.SmoothTransformation)
            self.preview_label.setPixmap(scaled_pixmap)
        else:
            QMessageBox.critical(self, "Error", f"Error: {image}")

    def export_history_excel(self):
        """Export scan history to Excel"""
        scans, error = self.db.get_scan_history()

        if error:
            QMessageBox.critical(self, "Error", f"Error: {error}")
            return

        if not scans:
            QMessageBox.warning(self, "Empty", "Tidak ada data scan!")
            return

        success, filepath = self.excel_exporter.export_scan_history(scans)

        if success:
            QMessageBox.information(self, "Success", f"File berhasil di-export!\nPath: {filepath}")
            self.statusBar().showMessage("History exported successfully")
            # Open file
            self.open_file(filepath)
        else:
            QMessageBox.critical(self, "Error", f"Error: {filepath}")

    def export_statistics_excel(self):
        """Export statistics to Excel"""
        stats, error = self.db.get_statistics()

        if error:
            QMessageBox.critical(self, "Error", f"Error: {error}")
            return

        if not stats:
            stats = {'total_scans': 0, 'total_users': 0, 'total_unique_barcodes': 0, 'last_scan_date': 'N/A'}

        success, filepath = self.excel_exporter.export_statistics(stats)

        if success:
            QMessageBox.information(self, "Success", f"File berhasil di-export!\nPath: {filepath}")
            self.statusBar().showMessage("Statistics exported successfully")
            self.open_file(filepath)
        else:
            QMessageBox.critical(self, "Error", f"Error: {filepath}")

    def refresh_recent_scans(self):
        """Refresh recent scans table"""
        scans, error = self.db.get_scan_history(self.user['id'])

        if error:
            QMessageBox.critical(self, "Error", f"Error: {error}")
            return

        self.recent_scans_table.setRowCount(0)

        for row, scan in enumerate(scans[:10]):  # Show last 10
            self.recent_scans_table.insertRow(row)

            data_list = [
                str(row + 1),                           
                str(scan['kode_barcode']),                
                str(scan.get('nomor_berkas', '')),        
                str(scan.get('tahun_berkas', '')),        
                str(scan.get('nama_pemohon', '')),        
                str(scan.get('keterangan', '')).capitalize(),   
                str(scan.get('username', '')),   
                str(scan.get('scanned_at'))
            ]

            for col, value in enumerate(data_list):
                item = QTableWidgetItem(value)
                item.setTextAlignment(Qt.AlignCenter) 
                self.recent_scans_table.setItem(row, col, item)
            
            btn_container = QWidget()
            btn_layout = QHBoxLayout(btn_container)
            
            delete_btn = QPushButton("Delete")
            delete_btn.setStyleSheet(self.get_button_stylesheet("#E74C3C"))
            delete_btn.clicked.connect(lambda checked, scan_id=scan['id']: self.delete_scan(scan_id))
            self.recent_scans_table.setCellWidget(row, 8, delete_btn)

    def refresh_history(self):
        """Refresh scan history"""
        scans, error = self.db.get_scan_history()

        if error:
            QMessageBox.critical(self, "Error", f"Error: {error}")
            return

        self.history_table.setRowCount(0)

        for row, scan in enumerate(scans):
            self.history_table.insertRow(row)

            data_list = [
                str(row + 1),                           
                str(scan['kode_barcode']),                
                str(scan.get('nomor_berkas', '')),        
                str(scan.get('tahun_berkas', '')),        
                str(scan.get('nama_pemohon', '')),        
                str(scan.get('keterangan', '')).capitalize(),   
                str(scan.get('username', '')),   
                str(scan.get('scanned_at'))
            ]

            for col, value in enumerate(data_list):
                item = QTableWidgetItem(value)
                item.setTextAlignment(Qt.AlignCenter) 
                self.history_table.setItem(row, col, item)
            
            btn_container = QWidget()
            btn_layout = QHBoxLayout(btn_container)
            
            delete_btn = QPushButton("Delete")
            delete_btn.setMinimumHeight(30) # Sesuaikan tinggi
            delete_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding) # Agar fleksibel
            delete_btn.setStyleSheet(self.get_button_stylesheet("#E74C3C"))
            delete_btn.clicked.connect(lambda checked, scan_id=scan['id']: self.delete_scan(scan_id))
            self.history_table.setCellWidget(row, 7, delete_btn)

    def refresh_reports(self):
        """Refresh reports"""
        stats, error = self.db.get_scan_statistics()

        if error:
            QMessageBox.critical(self, "Error", f"Error: {error}")
            return

        if stats:
            self.stat_total_scans.findChild(QLabel, "value").setText(str(stats.get('total_scans', 0)))
            self.stat_total_users.findChild(QLabel, "value").setText(str(stats.get('total_users', 0)))
            self.stat_unique_barcodes.findChild(QLabel, "value").setText(str(stats.get('total_unique_barcodes', 0)))

    def load_generated_barcodes(self):
        """Load generated barcodes to table"""
        barcodes, error = self.db.get_all_barcodes()

        if error:
            QMessageBox.critical(self, "Error", f"Error: {error}")
            return

        self.generated_list_table.setRowCount(0)

        for row, bc in enumerate(barcodes):
            # 1. Masukkan baris (Hanya satu kali)
            self.generated_list_table.insertRow(row)
            
            # 2. Siapkan semua data teks (termasuk waktu) dalam satu list
            data_list = [
                str(row + 1),                           # Kol 0: Nomor
                str(bc['kode_barcode']),                # Kol 1
                str(bc.get('nomor_berkas', '')),        # Kol 2
                str(bc.get('tahun_berkas', '')),        # Kol 3
                str(bc.get('nama_pemohon', '')),        # Kol 4
                str(bc.get('pembuat', '')),     # Kol 5
                str(bc.get('created_at', ''))           # Kol 6: Waktu
            ]

            # 3. Masukkan semua teks dengan rata tengah
            for col, value in enumerate(data_list):
                item = QTableWidgetItem(value)
                item.setTextAlignment(Qt.AlignCenter) 
                self.generated_list_table.setItem(row, col, item)
            
            # 4. Kolom 7: Tombol Delete (Gunakan container agar rapi di tengah)
            btn_container = QWidget()
            btn_layout = QHBoxLayout(btn_container)
            
            delete_btn = QPushButton("Delete")
            delete_btn.setFixedWidth(80)
            # delete_btn.setFixedHeight(30)
            delete_btn.setStyleSheet(self.get_button_stylesheet("#E74C3C"))
            
            bc_id = bc['id']
            delete_btn.clicked.connect(lambda chk, id=bc_id: self.delete_generated_barcode(id))
            
            btn_layout.addWidget(delete_btn)
            btn_layout.setAlignment(Qt.AlignCenter)
            btn_layout.setContentsMargins(0, 0, 0, 0)
            
            # Letakkan di kolom indeks 7 (Kolom Action)
            self.generated_list_table.setCellWidget(row, 7, btn_container)

    def add_new_user(self):
        """Add new user"""
        username = self.new_username.text().strip()
        password = self.new_password.text().strip()
        role = self.new_role.currentText()
        
        if not username or not password:
            QMessageBox.warning(self, "Validation", "Username dan password harus diisi!")
            return
        
        success, error = self.db.create_user(username, password, role)
        
        if success:
            QMessageBox.information(self, "Success", f"User {username} berhasil ditambahkan!")
            self.new_username.clear()
            self.new_password.clear()
            self.load_users_table()
        else:
            QMessageBox.critical(self, "Error", f"Error: {error}")

    def load_users_table(self):
        """Load users to table"""
        users, error = self.db.get_all_users()

        if error:
            QMessageBox.critical(self, "Error", f"Error: {error}")
            return

        self.users_table.setRowCount(0)

        for row, user in enumerate(users):
            self.users_table.insertRow(row)
            
            self.users_table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
            self.users_table.setItem(row, 1, QTableWidgetItem(user['username']))
            self.users_table.setItem(row, 2, QTableWidgetItem(user['role']))
            
            delete_btn = QPushButton("Delete")
            delete_btn.setStyleSheet(self.get_button_stylesheet("#E74C3C"))
            delete_btn.clicked.connect(lambda checked, user_id=user['id']: self.delete_user(user_id))
            self.users_table.setCellWidget(row, 3, delete_btn)

    def load_data(self):
        """Load all data on startup"""
        if self.permissions['can_scan']:
            self.refresh_recent_scans()
        
        if self.permissions['can_generate']:
            self.load_generated_barcodes()
        
        if self.permissions['can_export']:
            self.refresh_history()
        
        if self.permissions['can_view_reports']:
            self.refresh_reports()
        
        if self.permissions['can_manage_users']:
            self.load_users_table()

    def delete_scan(self, scan_id):
        """Delete a scan record"""
        reply = QMessageBox.question(self, "Confirm", "Apakah Anda yakin ingin menghapus record ini?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            success, error = self.db.delete_scan(scan_id)
            if success:
                QMessageBox.information(self, "Success", "Record berhasil dihapus!")
                self.refresh_recent_scans()
                self.refresh_history()
            else:
                QMessageBox.critical(self, "Error", f"Error: {error}")

    def delete_generated_barcode(self, barcode_id):
        """Delete generated barcode"""
        reply = QMessageBox.question(self, "Confirm", "Apakah Anda yakin ingin menghapus barcode ini?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            success, error = self.db.delete_generated_barcode(barcode_id)
            if success:
                QMessageBox.information(self, "Success", "Barcode berhasil dihapus!")
                self.load_generated_barcodes()
            else:
                QMessageBox.critical(self, "Error", f"Error: {error}")

    def delete_user(self, user_id):
        """Delete user"""
        if user_id == self.user['id']:
            QMessageBox.warning(self, "Error", "Anda tidak bisa menghapus user sendiri!")
            return

        reply = QMessageBox.question(self, "Confirm", "Apakah Anda yakin ingin menghapus user ini?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            success, error = self.db.delete_user(user_id)
            if success:
                QMessageBox.information(self, "Success", "User berhasil dihapus!")
                self.load_users_table()
            else:
                QMessageBox.critical(self, "Error", f"Error: {error}")

    def logout(self):
        """Logout"""
        reply = QMessageBox.question(self, "Logout", "Apakah Anda yakin ingin logout?",
                                    QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.logout_requested.emit()
            self.close()

    def create_menu_bar(self):
        """Create menu bar"""
        menubar = self.menuBar()

        # File menu
        file_menu = menubar.addMenu("File")
        exit_action = file_menu.addAction("Exit")
        exit_action.triggered.connect(self.close)

        # Help menu
        help_menu = menubar.addMenu("Help")
        about_action = help_menu.addAction("About")
        about_action.triggered.connect(self.show_about)

    def show_about(self):
        """Show about dialog"""
        QMessageBox.information(self, "About",
            f"{APP_CONFIG['title']} v{APP_CONFIG['version']}\n\n"
            "Sistem Pemindai Barcode Profesional\n"
            "Mudah digunakan untuk semua kalangan")

    # ==================== UTILITIES ====================

    def create_stat_card(self, title, value):
        """Create statistic card"""
        card = QWidget()
        card.setStyleSheet("""
            QWidget {
                background-color: white;
                border: 2px solid #3498DB;
                border-radius: 8px;
                padding: 15px;
            }
        """)

        layout = QVBoxLayout()
        layout.setSpacing(10)

        title_label = QLabel(title)
        title_label.setFont(QFont("Arial", 10))
        title_label.setStyleSheet("color: #7F8C8D;")
        layout.addWidget(title_label)

        value_label = QLabel(value)
        value_label.setFont(QFont("Arial", 20, QFont.Bold))
        value_label.setStyleSheet("color: #3498DB;")
        value_label.setObjectName("value")
        layout.addWidget(value_label)

        card.setLayout(layout)
        return card

    def get_stylesheet(self):
        """Get main stylesheet"""
        return """
            QWidget {
                background-color: #ECF0F1;
            }
            QTabWidget::pane {
                border: 1px solid #BDC3C7;
            }
            QTabBar::tab {
                background-color: #95A5A6;
                color: white;
                /* Perkecil padding atas-bawah, beri ruang di kiri-kanan */
                padding: 10px 20px; 
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                margin-right: 2px;
                /* Pastikan ada lebar minimum agar teks tidak tercekik */
                min-width: 120px;
                font-size: 13px;
                font-weight: bold;
            }

            QTabBar::tab:selected {
                background-color: #3498DB;
                /* Memberi efek sedikit lebih tinggi untuk tab yang aktif */
                margin-bottom: -1px; 
            }

            QTabBar::tab:hover {
                background-color: #7f8c8d;
            }
            QLineEdit {
                border: 1px solid #BDC3C7;
                border-radius: 4px;
                padding: 10px 20px;
                background-color: white;
                font-size: 18px; 
                font-family: "Segoe UI", Arial; 
            }
            QLineEdit:focus {
                border: 2px solid #3498DB;
            }
            QLabel {
                color: #2C3E50;
                font-size: 18px;
            }
            QTableWidget::item {
                border: 3px solid #D5DBDB; /* Garis horizontal */
                padding: 5px;
                font-size: 18px;
            }
            QTableWidget::item:last-child {
                border-right: none;
            }            
            QTableWidget {
                gridline-color: #D5DBDB;
                border: 1px solid #BDC3C7;
                font-size: 18px;
            }
            QTableWidget::item:selected {
                background-color: #3498DB; /* Warna biru saat diklik */
                color: white;              /* Warna teks menjadi putih agar kontras */
            }
            QHeaderView::section {
                background-color: #2c3e50;
                color: white;
                padding: 6px;
                font-weight: bold;
                font-size: 18px;
            }
            QComboBox {
                border: 1px solid #BDC3C7;
                border-radius: 4px;
                padding: 10px 20px;
                background-color: white;
                font-size: 18px; 
                font-family: "Segoe UI", Arial; 
            }
            QSpinBox {
                border: 1px solid #BDC3C7;
                border-radius: 4px;
                padding: 5px;
                background-color: white;
            }
        """

    def get_button_stylesheet(self, color):
        """Get button stylesheet"""
        if color == "#3498DB":
            hover_color = "#2980B9"
            pressed_color = "#1F618D"
        elif color == "#27AE60":
            hover_color = "#229954"
            pressed_color = "#1E8449"
        elif color == "#E74C3C":
            hover_color = "#C0392B"
            pressed_color = "#A93226"
        else:  # Gray
            hover_color = "#7F8C8D"
            pressed_color = "#566573"

        return f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 16px;
                font-weight: bold;
                width: 20px;
                height: 20px;
            }}
            QPushButton:hover {{
                background-color: {hover_color};
            }}
            QPushButton:pressed {{
                background-color: {pressed_color};
            }}
        """

    def pil_to_pixmap(self, pil_image):
        """Convert PIL Image to QPixmap"""
        if pil_image.mode == 'RGB':
            h, w, ch = pil_image.size[1], pil_image.size[0], 3
            bytes_per_line = 3 * w
            convert_to_format = pil_image.tobytes("raw", "RGB")
        elif pil_image.mode == '1':
            pil_image = pil_image.convert('RGB')
            h, w, ch = pil_image.size[1], pil_image.size[0], 3
            bytes_per_line = 3 * w
            convert_to_format = pil_image.tobytes("raw", "RGB")
        else:
            pil_image = pil_image.convert('RGB')
            h, w, ch = pil_image.size[1], pil_image.size[0], 3
            bytes_per_line = 3 * w
            convert_to_format = pil_image.tobytes("raw", "RGB")

        from PyQt5.QtGui import QImage
        img = QImage(convert_to_format, w, h, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(img)
        return pixmap

    def open_file(self, filepath):
        """Open file with default application"""
        if platform.system() == 'Windows':
            os.startfile(filepath)
        elif platform.system() == 'Darwin':
            subprocess.Popen(['open', filepath])
        else:
            subprocess.Popen(['xdg-open', filepath])
