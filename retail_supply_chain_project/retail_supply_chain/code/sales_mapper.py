#!/usr/bin/env python3
"""
Mapper for Sales and Stock Data Processing
Processes retail sales data and emits key-value pairs for demand analysis
"""
import sys
import json
from datetime import datetime

def mapper():
    """
    Map function to process sales and stock records
    Input: CSV format - store_id, product_id, date, quantity, stock_level, location
    Output: Key-Value pairs for demand aggregation
    """
    for line in sys.stdin:
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        
        try:
            fields = line.split(',')
            if len(fields) < 6:
                continue
            
            store_id = fields[0].strip()
            product_id = fields[1].strip()
            date_str = fields[2].strip()
            quantity = int(fields[3].strip())
            stock_level = int(fields[4].strip())
            location = fields[5].strip()
            
            # Parse date for temporal analysis
            date_obj = datetime.strptime(date_str, '%Y-%m-%d')
            week = date_obj.strftime('%Y-W%W')
            month = date_obj.strftime('%Y-%m')
            
            # Emit multiple key-value pairs for different aggregation levels
            
            # 1. Product-Location aggregation
            key1 = f"{product_id}|{location}"
            value1 = json.dumps({
                'quantity': quantity,
                'stock': stock_level,
                'count': 1
            })
            print(f"{key1}\t{value1}")
            
            # 2. Weekly demand pattern
            key2 = f"{product_id}|{week}"
            value2 = json.dumps({
                'quantity': quantity,
                'count': 1
            })
            print(f"{key2}\t{value2}")
            
            # 3. Store-level inventory
            key3 = f"{store_id}|{product_id}"
            value3 = json.dumps({
                'quantity': quantity,
                'stock': stock_level,
                'location': location
            })
            print(f"{key3}\t{value3}")
            
        except (ValueError, IndexError) as e:
            # Skip malformed records
            continue

if __name__ == '__main__':
    mapper()
