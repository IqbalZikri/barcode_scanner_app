CREATE DATABASE IF NOT EXISTS barcode_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE barcode_db;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role ENUM('admin', 'operator', 'viewer') DEFAULT 'operator',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_username (username),
    INDEX idx_role (role),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS barcode_scans (
    id INT AUTO_INCREMENT PRIMARY KEY,
    barcode_code VARCHAR(255) NOT NULL,
    file_name VARCHAR(255),
    file_status ENUM('masuk', 'keluar') DEFAULT 'masuk',
    scanned_by INT NOT NULL,
    scan_count INT DEFAULT 1,
    scanned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (scanned_by) REFERENCES users(id) ON DELETE CASCADE,
    
    INDEX idx_barcode_code (barcode_code),
    INDEX idx_file_status (file_status),
    INDEX idx_scanned_by (scanned_by),
    INDEX idx_scanned_at (scanned_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS generated_barcodes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    barcode_code VARCHAR(255) UNIQUE NOT NULL,
    file_name VARCHAR(255),
    generated_by INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (generated_by) REFERENCES users(id) ON DELETE SET NULL,
    
    INDEX idx_barcode_code (barcode_code),
    INDEX idx_generated_by (generated_by),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Insert default admin user
-- Username: admin
-- Password: admin (SHA256 hashed)
-- Note: In production, change this password immediately!
INSERT INTO users (username, password, role) VALUES 
('admin', '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918', 'admin')
ON DUPLICATE KEY UPDATE username=username;

-- Display success message
SELECT 'Database setup completed successfully!' as status;
SELECT 'Default admin user created: admin/admin' as info;
SELECT CONCAT('Total users in database: ', COUNT(*)) as user_count FROM users;
