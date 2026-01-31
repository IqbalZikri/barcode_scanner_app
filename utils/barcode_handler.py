import barcode
from barcode.writer import ImageWriter
from config import BARCODE_CONFIG
import os
from PIL import Image
import io

class BarcodeHandler:
    def __init__(self):
        self.output_dir = BARCODE_CONFIG['output_dir']
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def generate_barcode(self, kode_barcode, filename=None):
        """Generate barcode CODE128 dan simpan sebagai gambar"""
        try:
            # Validasi barcode code
            if not kode_barcode or len(kode_barcode) == 0:
                return False, "Barcode code tidak boleh kosong"

            # Generate barcode
            barcode_format = barcode.get_barcode_class('CODE128')
            barcode_instance = barcode_format(kode_barcode, writer=ImageWriter())

            # Tentukan nama file
            if not filename:
                filename = kode_barcode
            
            filepath = os.path.join(self.output_dir, filename)

            # Simpan barcode
            barcode_instance.save(filepath)
            
            return True, filepath
        except Exception as e:
            return False, f"Error generating barcode: {str(e)}"

    def get_barcode_image(self, barcode_code):
        """Generate barcode dan return sebagai PIL Image object"""
        try:
            barcode_format = barcode.get_barcode_class('CODE128')
            barcode_instance = barcode_format(barcode_code, writer=ImageWriter())
            
            # Generate ke buffer
            buffer = io.BytesIO()
            barcode_instance.write(buffer)
            buffer.seek(0)
            
            # Load dari buffer
            image = Image.open(buffer)
            return True, image
        except Exception as e:
            return False, f"Error generating barcode image: {str(e)}"

    def generate_batch_barcodes(self, barcode_data_list):
        """Generate multiple barcodes (barcode_data_list: list of dicts dengan 'code' dan 'name')"""
        results = []
        for item in barcode_data_list:
            code = item.get('code')
            name = item.get('name', '')
            success, result = self.generate_barcode(code, name)
            results.append({
                'code': code,
                'name': name,
                'success': success,
                'result': result
            })
        return results

    def list_barcodes(self):
        """Mendapatkan daftar barcode yang sudah di-generate"""
        try:
            if not os.path.exists(self.output_dir):
                return []
            
            files = os.listdir(self.output_dir)
            barcode_files = [f for f in files if f.endswith('.png')]
            return barcode_files
        except Exception as e:
            print(f"Error listing barcodes: {str(e)}")
            return []

    def get_barcode_file_path(self, barcode_code):
        """Mendapatkan path file barcode"""
        return os.path.join(self.output_dir, f"{barcode_code}.png")

    def delete_barcode(self, barcode_code):
        """Menghapus file barcode"""
        try:
            filepath = self.get_barcode_file_path(barcode_code)
            if os.path.exists(filepath):
                os.remove(filepath)
                return True, "Barcode deleted successfully"
            return False, "Barcode file not found"
        except Exception as e:
            return False, f"Error deleting barcode: {str(e)}"
