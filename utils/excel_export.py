from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime
import os

class ExcelExporter:
    def __init__(self):
        self.output_dir = './reports'
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def export_scan_history(self, scan_data, filename=None):
        """Export scan history ke Excel"""
        try:
            if not filename:
                filename = f"scan_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            
            filepath = os.path.join(self.output_dir, filename)

            # Membuat workbook baru
            wb = Workbook()
            ws = wb.active
            ws.title = "Scan History"

            # Styling
            header_fill = PatternFill(start_color="3498DB", end_color="3498DB", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF", size=12)
            center_alignment = Alignment(horizontal="center", vertical="center")
            thin_border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )

            # Headers
            headers = ["No", "Barcode Code", "Nama Berkas", "Keterangan", "Scanned By", "Scan Count", "Scanned Date", "Scanned Time"]
            ws.append(headers)

            # Format header
            for cell in ws[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = center_alignment
                cell.border = thin_border

            # Set column widths
            column_widths = [5, 20, 15, 15, 12, 15, 15]
            for idx, width in enumerate(column_widths, 1):
                ws.column_dimensions[get_column_letter(idx)].width = width

            # Add data
            for idx, scan in enumerate(scan_data, 1):
                scanned_at = scan.get('scanned_at', '')
                if scanned_at:
                    # Parse datetime
                    try:
                        dt = datetime.fromisoformat(str(scanned_at).replace('Z', '+00:00'))
                        date_str = dt.strftime('%Y-%m-%d')
                        time_str = dt.strftime('%H:%M:%S')
                    except:
                        date_str = str(scanned_at)
                        time_str = ''
                else:
                    date_str = ''
                    time_str = ''

                file_status = scan.get('file_status', 'masuk')
                status_display = file_status.capitalize() if file_status else 'Masuk'
                
                row = [
                    idx,
                    scan.get('barcode_code', ''),
                    scan.get('file_name', ''),
                    status_display,
                    scan.get('username', ''),
                    scan.get('scan_count', 1),
                    date_str,
                    time_str
                ]
                ws.append(row)

                # Format data rows
                for cell in ws[idx + 1]:
                    cell.border = thin_border
                    cell.alignment = Alignment(horizontal="left", vertical="center")

            # Save
            wb.save(filepath)
            return True, filepath
        except Exception as e:
            return False, f"Error exporting to Excel: {str(e)}"

    def export_statistics(self, stats_data, filename=None):
        """Export statistik ke Excel"""
        try:
            if not filename:
                filename = f"statistics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            
            filepath = os.path.join(self.output_dir, filename)

            # Membuat workbook
            wb = Workbook()
            ws = wb.active
            ws.title = "Statistics"

            # Styling
            header_fill = PatternFill(start_color="27AE60", end_color="27AE60", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF", size=12)
            data_fill = PatternFill(start_color="E8F8F5", end_color="E8F8F5", fill_type="solid")
            thin_border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )

            # Add title
            ws.merge_cells('A1:B1')
            title_cell = ws['A1']
            title_cell.value = "Scan Statistics Report"
            title_cell.font = Font(bold=True, size=14)
            title_cell.alignment = Alignment(horizontal="center", vertical="center")

            # Add generated date
            ws.merge_cells('A2:B2')
            date_cell = ws['A2']
            date_cell.value = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            date_cell.font = Font(italic=True, size=10)

            # Add statistics
            row_num = 4
            stats_items = [
                ("Total Scans", stats_data.get('total_scans', 0)),
                ("Total Users", stats_data.get('total_users', 0)),
                ("Unique Barcodes", stats_data.get('total_unique_barcodes', 0)),
                ("Last Scan Date", stats_data.get('last_scan_date', 'N/A'))
            ]

            for label, value in stats_items:
                ws[f'A{row_num}'] = label
                ws[f'B{row_num}'] = value

                ws[f'A{row_num}'].fill = header_fill
                ws[f'A{row_num}'].font = header_font
                ws[f'A{row_num}'].border = thin_border

                ws[f'B{row_num}'].fill = data_fill
                ws[f'B{row_num}'].border = thin_border
                ws[f'B{row_num}'].alignment = Alignment(horizontal="center")

                row_num += 1

            # Set column widths
            ws.column_dimensions['A'].width = 20
            ws.column_dimensions['B'].width = 30

            # Save
            wb.save(filepath)
            return True, filepath
        except Exception as e:
            return False, f"Error exporting statistics: {str(e)}"

    def export_user_report(self, user_data, filename=None):
        """Export user report ke Excel"""
        try:
            if not filename:
                filename = f"user_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            
            filepath = os.path.join(self.output_dir, filename)

            # Membuat workbook
            wb = Workbook()
            ws = wb.active
            ws.title = "Users"

            # Styling
            header_fill = PatternFill(start_color="E74C3C", end_color="E74C3C", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF", size=12)
            thin_border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )

            # Headers
            headers = ["No", "Username", "Role", "Created Date"]
            ws.append(headers)

            # Format header
            for cell in ws[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center")
                cell.border = thin_border

            # Set column widths
            column_widths = [5, 20, 25, 15, 20]
            for idx, width in enumerate(column_widths, 1):
                ws.column_dimensions[get_column_letter(idx)].width = width

            # Add data
            for idx, user in enumerate(user_data, 1):
                created_at = user.get('created_at', '')
                if created_at:
                    try:
                        dt = datetime.fromisoformat(str(created_at).replace('Z', '+00:00'))
                        created_str = dt.strftime('%Y-%m-%d %H:%M:%S')
                    except:
                        created_str = str(created_at)
                else:
                    created_str = ''

                row = [
                    idx,
                    user.get('username', ''),
                    user.get('role', ''),
                    created_str
                ]
                ws.append(row)

                # Format rows
                for cell in ws[idx + 1]:
                    cell.border = thin_border
                    cell.alignment = Alignment(horizontal="left", vertical="center")

            # Save
            wb.save(filepath)
            return True, filepath
        except Exception as e:
            return False, f"Error exporting user report: {str(e)}"

    def list_exported_files(self):
        """Mendapatkan daftar file yang sudah di-export"""
        try:
            if not os.path.exists(self.output_dir):
                return []
            
            files = os.listdir(self.output_dir)
            return sorted(files, reverse=True)
        except Exception as e:
            print(f"Error listing files: {str(e)}")
            return []

    def get_file_path(self, filename):
        """Mendapatkan path file export"""
        return os.path.join(self.output_dir, filename)
