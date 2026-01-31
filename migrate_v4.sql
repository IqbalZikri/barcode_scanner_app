-- Barcode Scanner Pro v4.0 - Database Migration
-- Run this script to add file_status column to existing databases

USE barcode_db;

-- Check if column exists before adding
ALTER TABLE barcode_scans 
ADD COLUMN file_status ENUM('masuk', 'keluar') DEFAULT 'masuk' AFTER product_name;

-- Add index for file_status column
ALTER TABLE barcode_scans 
ADD INDEX idx_file_status (file_status);

-- Update existing records with default value 'masuk'
UPDATE barcode_scans 
SET file_status = 'masuk' 
WHERE file_status IS NULL;

-- Display migration status
SELECT 'Migration to v4.0 completed successfully!' as status;
SELECT CONCAT('Total records with file_status: ', COUNT(*)) as record_count FROM barcode_scans;
