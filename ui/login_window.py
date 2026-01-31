from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QMessageBox, QCheckBox, QFrame, QSpacerItem, QSizePolicy, QDesktopWidget)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QIcon
from config import APP_CONFIG
import os

class LoginWindow(QWidget):
    login_success = pyqtSignal(dict)
    
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()

    def center_on_screen(self):
        """Fungsi untuk menempatkan jendela tepat di tengah layar"""
        # Mendapatkan geometri jendela saat ini
        qr = self.frameGeometry()
        # Mendapatkan titik tengah dari resolusi layar pengguna
        cp = QDesktopWidget().availableGeometry().center()
        # Memindahkan pusat geometri jendela ke pusat layar
        qr.moveCenter(cp)
        # Memindahkan pojok kiri atas jendela ke posisi yang sesuai
        self.move(qr.topLeft())

    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle(f"{APP_CONFIG['title']} - Login")
        self.resize(1000, 700) 
        self.setMinimumSize(800, 600)
        self.center_on_screen()
        self.setStyleSheet(self.get_stylesheet())
        self.set_window_icon()

        # 1. Root Layout (Layout terluar untuk menengahkan kontainer)
        root_layout = QHBoxLayout(self)
        
        # 2. Container Card (Kontainer utama form login)
        # Kita batasi lebar maksimalnya agar tidak ikut melebar saat maximized
        self.login_card = QFrame()
        self.login_card.setMinimumWidth(450) 
        self.login_card.setMaximumWidth(600)
        # self.login_card.setMinimumHeight(500) 
        self.login_card.setObjectName("loginCard")
        
        card_layout = QVBoxLayout(self.login_card)
        card_layout.setContentsMargins(40, 40, 40, 40)
        card_layout.setSpacing(15)

        # --- Content di dalam Card ---
        # Title
        title = QLabel("Barcode Scanner")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        card_layout.addWidget(title)

        # Subtitle
        subtitle = QLabel("Sistem Pemindai Barcode")
        subtitle.setFont(QFont("Arial", 11))
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #7F8C8D; margin-bottom: 20px;")
        card_layout.addWidget(subtitle)

        # Username
        username_label = QLabel("Username:")
        username_label.setFont(QFont("Arial", 15, QFont.Bold))
        card_layout.addWidget(username_label)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Masukkan username Anda")
        self.username_input.setMinimumHeight(45)
        card_layout.addWidget(self.username_input)

        # Password
        password_label = QLabel("Password:")
        password_label.setFont(QFont("Arial", 15, QFont.Bold))
        card_layout.addWidget(password_label)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Masukkan password Anda")
        self.password_input.setMinimumHeight(45)
        self.password_input.setEchoMode(QLineEdit.Password)
        card_layout.addWidget(self.password_input)

        # Buttons layout
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(10)

        # Login button
        self.login_btn = QPushButton("Login")
        self.login_btn.setMinimumHeight(50)
        self.login_btn.setCursor(Qt.PointingHandCursor)
        self.login_btn.clicked.connect(self.login)
        buttons_layout.addWidget(self.login_btn)

        # Reset button
        reset_btn = QPushButton("Reset")
        reset_btn.setObjectName("resetBtn")
        reset_btn.setMinimumHeight(50)
        reset_btn.setCursor(Qt.PointingHandCursor)
        reset_btn.clicked.connect(self.reset_form)
        buttons_layout.addWidget(reset_btn)

        card_layout.addLayout(buttons_layout)

        # 3. Menengahkan login_card di dalam root_layout
        # Tambahkan spacer di kiri, lalu card, lalu spacer di kanan
        root_layout.addStretch()
        
        # Bungkus card ke dalam layout vertikal agar tengah secara vertikal juga
        center_v_layout = QVBoxLayout()
        center_v_layout.addStretch()
        center_v_layout.addWidget(self.login_card)
        center_v_layout.addStretch()
        
        root_layout.addLayout(center_v_layout)
        root_layout.addStretch()

        self.setLayout(root_layout)
        self.password_input.returnPressed.connect(self.login)

    def get_stylesheet(self):
        return """
            QWidget {
                background-color: #ECF0F1;
            }
            #loginCard {
                background-color: white;
                border-radius: 15px;
                border: 1px solid #D5DBDB;
            }
            QLineEdit {
                border: 2px solid #BDC3C7;
                border-radius: 8px;
                padding: 8px 12px;
                background-color: #FBFCFC;
                
                /* Tambahkan baris ini untuk memperbesar teks & placeholder */
                font-size: 16px; 
            }
            QLineEdit:focus {
                border: 2px solid #3498DB;
                background-color: white;
            }
            QPushButton {
                background-color: #3498DB;
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #2980B9;
            }
            #resetBtn {
                background-color: #95A5A6;
            }
            #resetBtn:hover {
                background-color: #7F8C8D;
            }
            QLabel {
                color: #2C3E50;
                background-color: transparent;
            }   
        """

    def login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        if not username or not password:
            QMessageBox.warning(self, "Validation", "Username dan password harus diisi!")
            return
        user, error = self.db.authenticate_user(username, password)
        if error:
            QMessageBox.critical(self, "Database Error", f"Error: {error}")
            return
        if user:
            self.login_success.emit(user)
        else:
            QMessageBox.warning(self, "Login Failed", "Username atau password salah!")
            self.password_input.clear()

    def reset_form(self):
        self.username_input.clear()
        self.password_input.clear()
        self.username_input.setFocus()

    def set_window_icon(self):
        icon_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'icon.png')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))