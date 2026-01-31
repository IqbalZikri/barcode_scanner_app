# Database Configuration
# DB_CONFIG = {
#     'host': '127.0.0.1',
#     'user': 'root',
#     'password': 'root',  # Sesuaikan dengan password MySQL Anda
#     'database': 'barcode_db',
#     'charset': 'utf8mb4',
#     'cursorclass': 'DictCursor',
# }

# App Configuration
APP_CONFIG = {
    'title': 'Barcode Scanner',
    'version': '1.0.0',
    'window_width': 1000,
    'window_height': 700,
    'theme_color': '#2C3E50',
    'accent_color': '#3498DB',
}

# Barcode Configuration
BARCODE_CONFIG = {
    'format': 'CODE128',
    'output_dir': './barcodes',
}

# Role Permissions
ROLES = {
    'admin': {
        'can_scan': True,
        'can_generate': True,
        'can_export': True,
        'can_manage_users': True,
        'can_view_reports': True,
    },
    'operator': {
        'can_scan': True,
        'can_generate': True,
        'can_export': True,
        'can_manage_users': False,
        'can_view_reports': False,
    },
    'viewer': {
        'can_scan': False,
        'can_generate': False,
        'can_export': True,
        'can_manage_users': False,
        'can_view_reports': True,
    }
}
