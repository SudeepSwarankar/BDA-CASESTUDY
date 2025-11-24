#!/usr/bin/env python3
"""
Reducer for Sales and Stock Data Processing
Aggregates mapped data to compute demand patterns and inventory metrics
"""
import sys
import json
from collections import defaultdict

def reducer():
    """
    Reduce function to aggregate sales and inventory data
    Input: Key-Value pairs from mapper
    Output: Aggregated metrics per key
    """
    current_key = None
    aggregated_data = defaultdict(lambda: {
        'total_quantity': 0,
        'total_stock': 0,
        'count': 0,
        'locations': set()
    })
    
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        try:
            key, value_str = line.split('\t', 1)
            value = json.loads(value_str)
            
            if current_key != key:
                # Output previous key's result
                if current_key:
                    output_result(current_key, aggregated_data[current_key])
                current_key = key
            
            # Aggregate values
            agg = aggregated_data[key]
            agg['total_quantity'] += value.get('quantity', 0)
            agg['total_stock'] += value.get('stock', 0)
            agg['count'] += value.get('count', 1)  # Default to 1 if count not provided
            agg['locations'].add(value.get('location', 'unknown'))
                
        except (ValueError, json.JSONDecodeError) as e:
            # Optional: log errors for debugging
            # sys.stderr.write(f"Reducer error: {e}\n")
            continue
    
    # Output final key
    if current_key:
        output_result(current_key, aggregated_data[current_key])

def output_result(key, agg_data):
    """Output aggregated results in JSON format"""
    try:
        result = {
            'key': key,
            'total_quantity': agg_data['total_quantity'],
            'average_quantity': round(agg_data['total_quantity'] / agg_data['count'], 2) if agg_data['count'] > 0 else 0,
            'average_stock': round(agg_data['total_stock'] / agg_data['count'], 2) if agg_data['count'] > 0 else 0,
            'transaction_count': agg_data['count'],
            'unique_locations': len(agg_data['locations'])
        }
        
        print(json.dumps(result))
    except Exception as e:
        # Handle output errors gracefully
        sys.stderr.write(f"Output error for key {key}: {e}\n")

if __name__ == '__main__':
    reducer()