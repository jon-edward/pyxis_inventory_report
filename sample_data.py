import random
from datetime import datetime, timedelta

def generate_sample_data():
    """Generate sample inventory data for multiple devices"""
    devices = [
        {
            'name': 'PYXIS-ICU-03',
            'location': '3rd Floor ICU',
            'drugs': [
                ('Morphine Sulfate 2mg/mL', 8, 5, 50),
                ('Fentanyl 50mcg/mL', 3, 5, 30),
                ('Atropine 0.4mg/mL', 15, 10, 25),
                ('Epinephrine 1mg/mL', 12, 8, 40),
                ('Midazolam 5mg/mL', 22, 10, 50),
                ('Propofol 10mg/mL', 2, 5, 30),
                ('Norepinephrine 4mg/4mL', 18, 10, 35),
            ]
        },
        {
            'name': 'PYXIS-ED-01',
            'location': 'Emergency Department',
            'drugs': [
                ('Naloxone 0.4mg/mL', 25, 15, 45),
                ('Lidocaine 20mg/mL', 30, 15, 50),
                ('Sodium Bicarbonate 8.4%', 6, 8, 25),
                ('Calcium Chloride 100mg/mL', 4, 5, 20),
                ('Amiodarone 50mg/mL', 19, 10, 40),
                ('Vasopressin 20 units/mL', 11, 8, 20),
            ]
        },
        {
            'name': 'PYXIS-OR-05',
            'location': 'Operating Room Suite',
            'drugs': [
                ('Rocuronium 10mg/mL', 1, 5, 25),
                ('Succinylcholine 20mg/mL', 18, 10, 30),
                ('Dexmedetomidine 100mcg/mL', 14, 8, 30),
                ('Ketamine 50mg/mL', 20, 10, 35),
                ('Labetalol 5mg/mL', 16, 10, 40),
                ('Hydralazine 20mg/mL', 22, 12, 35),
                ('Metoprolol 1mg/mL', 13, 8, 30),
            ]
        }
    ]
    
    inventory_by_device = []
    
    for device in devices:
        device_inventory = []
        
        for drug_name, current, min_qty, max_qty in device['drugs']:
            # Generate random usage and removal times
            usage_per_day = random.uniform(0.5, 4)
            days_remaining = int(current / usage_per_day) if current > 0 else 0
            
            # Generate removal timestamps
            first_removal_days_ago = random.randint(10, 30)
            last_removal_hours_ago = random.randint(1, 48)
            
            first_removal = (datetime.now() - timedelta(days=first_removal_days_ago)).strftime('%Y-%m-%d %H:%M')
            last_removal = (datetime.now() - timedelta(hours=last_removal_hours_ago)).strftime('%Y-%m-%d %H:%M')
            
            # Mark as critical if below minimum or stockout within 3 days
            is_critical = (current < min_qty) or (days_remaining < 3)
            
            device_inventory.append({
                'drug_name': drug_name,
                'current': current,
                'min': min_qty,
                'max': max_qty,
                'est_days': days_remaining,
                'first_removal': first_removal,
                'last_removal': last_removal,
                'is_critical': is_critical
            })
        
        inventory_by_device.append({
            'device_name': device['name'],
            'location': device['location'],
            'inventory': device_inventory
        })
    
    return inventory_by_device