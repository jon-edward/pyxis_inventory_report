from fpdf import FPDF
from datetime import datetime

from sample_data import generate_sample_data


FONT_FAMILY = "Courier"


class PyxisInventoryReport(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=15)
        
    def header(self):
        self.set_font(FONT_FAMILY, 'B', 16)
        self.cell(0, 10, 'Pyxis MedStation Inventory Report', 0, 1, 'C')
        self.set_font(style="", size=10)
        self.cell(0, 6, f'Report Generated: {datetime.now().strftime("%Y-%m-%d %H:%M")}', 0, 1 ,'C')
        self.ln(5)
        
    def footer(self):
        self.set_y(-15)
        self.set_font(style='I', size=8)
        self.cell(0, 10, f'Page {self.page_no()} of {{nb}}', 0, 0, 'C')
        
    def add_device_header(self, device_name, location):
        self.set_font('Arial', 'B', 14)
        self.set_fill_color(70, 130, 180)
        self.set_text_color(255, 255, 255)
        self.cell(0, 10, f'{device_name} - {location}', 0, 1, 'L', True)
        self.set_text_color(0, 0, 0)
        self.ln(3)
        
    def add_line_item(self, drug_name, current, min_qty, max_qty, est_days, first_removal, last_removal, is_critical=False):
        with self.unbreakable():
            # Highlight critical items
            if is_critical:
                self.set_fill_color(255, 240, 240)
            else:
                self.set_fill_color(255, 255, 255)
                
            # Drug name (bold)
            self.set_font('Courier', 'B', 11)
            self.cell(0, 7, drug_name, 0, 1, 'L', True)
            
            # Data points
            self.set_font('Courier', '', 10)
            left_margin = self.l_margin
            
            # First line of data
            self.set_x(left_margin + 5)
            self.cell(45, 6, f'Current: {current}', 0, 0)
            self.cell(35, 6, f'Min: {min_qty}', 0, 0)
            self.cell(35, 6, f'Max: {max_qty}', 0, 0)
            
            # Color code the days remaining
            if is_critical:
                self.set_text_color(200, 0, 0)
                self.set_font('Arial', 'B', 10)
            
            self.cell(0, 6, f'Est. Days Remaining: {est_days}', 0, 1)
            
            # Reset color
            self.set_text_color(0, 0, 0)
            self.set_font('Arial', '', 10)
            
            # Second line of data
            self.set_x(left_margin + 5)
            self.cell(90, 6, f'First Removal: {first_removal}', 0, 0)
            self.cell(0, 6, f'Last Removal: {last_removal}', 0, 1, 'L', True)
            
            self.ln(2)

def create_report():
    """Create the PDF report"""
    pdf = PyxisInventoryReport()
    pdf.add_page()
    
    # Add report summary
    pdf.set_font('Courier', 'B', 12)
    pdf.cell(0, 8, 'Inventory Status Summary', 0, 1)
    pdf.set_font('Arial', '', 10)
    
    devices_data = generate_sample_data()
    total_items = sum(len(device['inventory']) for device in devices_data)
    total_critical = sum(sum(1 for item in device['inventory'] if item['is_critical']) 
                        for device in devices_data)
    
    pdf.cell(0, 6, f'Total Devices: {len(devices_data)}', 0, 1)
    pdf.cell(0, 6, f'Total Line Items: {total_items}', 0, 1)
    pdf.cell(0, 6, f'Critical Items: {total_critical}', 0, 1)
    pdf.ln(5)
    
    # Legend
    pdf.set_font('Arial', 'I', 9)
    pdf.set_fill_color(255, 240, 240)
    pdf.cell(5, 5, '', 1, 0, 'C', True)
    pdf.cell(0, 5, ' = Critical Stock (Below minimum or < 3 days remaining)', 0, 1)
    pdf.ln(8)
    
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
        
        pdf.ln(5)
    
    # Add footer notes
    pdf.set_font('Courier', '', 8)
    pdf.multi_cell(0, 5, 
        'Notes:\n'
        '* Estimated days remaining calculated based on average usage over last 7 days\n'
        '* Critical items highlighted require immediate attention\n'
        '* First/Last removal times based on transaction logs\n'
        '* Contact Pharmacy (ext. 5555) for restocking requests'
    )
    
    # Save the PDF
    output_filename = 'pyxis_inventory_report.pdf'
    pdf.output(output_filename)
    print(f"Report generated successfully: {output_filename}")
    
    return output_filename

if __name__ == "__main__":
    create_report()