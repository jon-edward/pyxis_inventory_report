from fpdf import FPDF
from datetime import datetime, timedelta
from dataclasses import dataclass
import random

from sample_data import generate_sample_data

# ============================================================================
# STYLE CONFIGURATION - Customize these settings to match your preferences
# ============================================================================

@dataclass
class ReportStyle:
    """Centralized style configuration for easy customization"""
    
    # Font settings
    font_family: str = 'Arial'  # Options: 'Arial', 'Courier', 'Times', 'Helvetica'
    font_size_title: int = 16
    font_size_header: int = 14
    font_size_section: int = 12
    font_size_body: int = 10
    font_size_small: int = 9
    font_size_footer: int = 8
    
    # Color scheme (RGB tuples)
    color_header_bg: tuple[int, int, int] = (70, 130, 180)      # Steel blue
    color_header_text: tuple[int, int, int] = (255, 255, 255)   # White
    color_critical_bg: tuple[int, int, int] = (255, 240, 240)   # Light red
    color_critical_text: tuple[int, int, int] = (200, 0, 0)     # Dark red
    color_normal_text: tuple[int, int, int] = (0, 0, 0)         # Black
    color_legend_bg: tuple[int, int, int] = (255, 240, 240)     # Light red (for legend box)
    
    # Layout settings
    indent_size: int = 5
    line_spacing_items: int = 2
    section_spacing: int = 5
    device_spacing: int = 8
    
    # Data display options
    show_device_location: bool = True
    highlight_critical_items: bool = True
    bold_drug_names: bool = True
    show_summary: bool = True
    show_legend: bool = True
    show_footer_notes: bool = True
    
    # Critical thresholds
    critical_days_threshold: int = 3  # Days remaining to flag as critical
    critical_min_threshold: bool = True  # Flag items below minimum


# ============================================================================
# PDF Report Class
# ============================================================================

class PyxisInventoryReport(FPDF):
    def __init__(self, style=None):
        super().__init__()
        self.style = style if style is not None else ReportStyle()
        self.set_auto_page_break(auto=True, margin=15)
        
    def header(self):
        self.set_font(self.style.font_family, 'B', self.style.font_size_title)
        self.cell(0, 10, 'Pyxis MedStation Inventory Report', 0, 1, 'C')
        self.set_font(self.style.font_family, '', self.style.font_size_body)
        self.cell(0, 6, f'Report Generated: {datetime.now().strftime("%Y-%m-%d %H:%M")}', 0, 1, 'C')
        self.ln(5)
        
    def footer(self):
        self.set_y(-15)
        self.set_font(self.style.font_family, 'I', self.style.font_size_footer)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')
        
    def add_device_header(self, device_name, location):
        self.set_font(self.style.font_family, 'B', self.style.font_size_header)
        self.set_fill_color(*self.style.color_header_bg)
        self.set_text_color(*self.style.color_header_text)
        
        header_text = f'{device_name}'
        if self.style.show_device_location:
            header_text += f' - {location}'
            
        self.cell(0, 10, header_text, 0, 1, 'L', True)
        self.set_text_color(*self.style.color_normal_text)
        self.ln(3)
        
    def add_line_item(self, drug_name, current, min_qty, max_qty, est_days, first_removal, last_removal, is_critical=False):
        with self.unbreakable():
            # Apply critical highlighting if enabled
            if is_critical and self.style.highlight_critical_items:
                self.set_fill_color(*self.style.color_critical_bg)
            else:
                self.set_fill_color(255, 255, 255)
                
            # Drug name
            font_style = 'B' if self.style.bold_drug_names else ''
            self.set_font(self.style.font_family, font_style, self.style.font_size_body + 1)
            self.cell(0, 7, drug_name, 0, 1, 'L', True)
            
            # Data points
            self.set_font(self.style.font_family, '', self.style.font_size_body)
            left_margin = self.l_margin
            
            # First line of data
            self.set_x(left_margin + self.style.indent_size)
            self.cell(45, 6, f'Current: {current}', 0, 0)
            self.cell(35, 6, f'Min: {min_qty}', 0, 0)
            self.cell(35, 6, f'Max: {max_qty}', 0, 0)
            
            # Color code the days remaining if critical
            if is_critical and self.style.highlight_critical_items:
                self.set_text_color(*self.style.color_critical_text)
                self.set_font(self.style.font_family, 'B', self.style.font_size_body)
            
            self.cell(0, 6, f'Est. Days Remaining: {est_days}', 0, 1)
            
            # Reset color and font
            self.set_text_color(*self.style.color_normal_text)
            self.set_font(self.style.font_family, '', self.style.font_size_body)
            
            # Second line of data
            self.set_x(left_margin + self.style.indent_size)
            self.cell(90, 6, f'First Removal: {first_removal}', 0, 0)
            self.cell(0, 6, f'Last Removal: {last_removal}', 0, 1, 'L', True)
            
            self.ln(self.style.line_spacing_items)

# ============================================================================
# Report Generation
# ============================================================================

def create_report(style=None):
    """Create the PDF report with customizable styling"""
    if style is None:
        style = ReportStyle()
    pdf = PyxisInventoryReport(style)
    pdf.add_page()
    
    devices_data = generate_sample_data()
    
    # Add summary section (optional)
    if style.show_summary:
        pdf.set_font(style.font_family, 'B', style.font_size_section)
        pdf.cell(0, 8, 'Inventory Status Summary', 0, 1)
        pdf.set_font(style.font_family, '', style.font_size_body)
        
        total_items = sum(len(device['inventory']) for device in devices_data)
        total_critical = sum(sum(1 for item in device['inventory'] if item['is_critical']) 
                            for device in devices_data)
        
        pdf.cell(0, 6, f'Total Devices: {len(devices_data)}', 0, 1)
        pdf.cell(0, 6, f'Total Line Items: {total_items}', 0, 1)
        pdf.cell(0, 6, f'Critical Items: {total_critical}', 0, 1)
        pdf.ln(style.section_spacing)
    
    # Add legend (optional)
    if style.show_legend and style.highlight_critical_items:
        pdf.set_font(style.font_family, 'I', style.font_size_small)
        pdf.set_fill_color(*style.color_legend_bg)
        pdf.cell(5, 5, '', 1, 0, 'C', True)
        pdf.cell(0, 5, f' = Critical Stock (Below minimum or < {style.critical_days_threshold} days remaining)', 0, 1)
        pdf.ln(style.device_spacing)
    
    # Add inventory by device
    for device in devices_data:
        pdf.add_device_header(device['device_name'], device['location'])
        
        for item in device['inventory']:
            pdf.add_line_item(
                item['drug_name'],
                item['current'],
                item['min'],
                item['max'],
                item['est_days'],
                item['first_removal'],
                item['last_removal'],
                item['is_critical']
            )
        
        pdf.ln(style.section_spacing)
    
    # Add footer notes (optional)
    if style.show_footer_notes:
        pdf.set_font(style.font_family, 'I', style.font_size_small)
        pdf.multi_cell(0, 5, 
            'Notes:\n'
            '- Estimated days remaining calculated based on average usage over last 7 days\n'
            '- Critical items highlighted require immediate attention\n'
            '- First/Last removal times based on transaction logs\n'
            '- Contact Pharmacy (ext. 5555) for restocking requests'
        )
    
    # Save the PDF
    output_filename = 'pyxis_inventory_report.pdf'
    pdf.output(output_filename)
    print(f"Report generated successfully: {output_filename}")
    
    return output_filename


# ============================================================================
# Example Usage
# ============================================================================

if __name__ == "__main__":
    # Use default style
    # create_report()
    
    # Or customize the style:
    custom_style = ReportStyle()
    custom_style.font_family = 'Courier'
    # custom_style.show_device_location = False
    create_report(custom_style)