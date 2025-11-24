#!/usr/bin/env python3
"""
Generate ER and Star Schema Diagrams for Supply Chain Database
"""
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np

def create_star_schema_diagram():
    """Create a star schema diagram showing fact and dimension tables"""
    fig, ax = plt.subplots(figsize=(16, 12))
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 15)
    ax.axis('off')
    
    # Colors
    fact_color = '#FF6B6B'
    dim_color = '#4ECDC4'
    
    # Central fact tables
    fact_tables = [
        {'name': 'FACT_SALES', 'x': 9, 'y': 10, 'w': 2.5, 'h': 2,
         'fields': ['sales_id (PK)', 'time_id (FK)', 'store_id (FK)', 
                   'product_id (FK)', 'customer_id (FK)', 'quantity_sold',
                   'total_amount', 'profit_amount']},
        {'name': 'FACT_INVENTORY', 'x': 9, 'y': 7, 'w': 2.5, 'h': 2,
         'fields': ['inventory_id (PK)', 'time_id (FK)', 'store_id (FK)',
                   'product_id (FK)', 'quantity_on_hand', 'quantity_available',
                   'days_of_supply']},
        {'name': 'FACT_LOGISTICS', 'x': 9, 'y': 4, 'w': 2.5, 'h': 2,
         'fields': ['logistics_id (PK)', 'time_id (FK)', 'source_store_id (FK)',
                   'dest_store_id (FK)', 'product_id (FK)', 'quantity_shipped',
                   'delivery_days']},
        {'name': 'FACT_DEMAND_FORECAST', 'x': 9, 'y': 1, 'w': 2.5, 'h': 2,
         'fields': ['forecast_id (PK)', 'time_id (FK)', 'store_id (FK)',
                   'product_id (FK)', 'forecasted_quantity', 'confidence_level']}
    ]
    
    # Dimension tables around the facts
    dim_tables = [
        {'name': 'DIM_TIME', 'x': 15, 'y': 6.5, 'w': 2.2, 'h': 1.8,
         'fields': ['time_id (PK)', 'date_value', 'day_of_week', 'week_of_year',
                   'month', 'quarter', 'year', 'is_holiday']},
        {'name': 'DIM_STORE', 'x': 6, 'y': 12, 'w': 2.2, 'h': 1.8,
         'fields': ['store_id (PK)', 'store_code', 'store_name', 'store_type',
                   'city', 'state', 'capacity']},
        {'name': 'DIM_PRODUCT', 'x': 2.5, 'y': 6.5, 'w': 2.2, 'h': 1.8,
         'fields': ['product_id (PK)', 'product_code', 'product_name', 'category',
                   'brand', 'unit_price', 'reorder_point']},
        {'name': 'DIM_CUSTOMER', 'x': 6, 'y': 1, 'w': 2.2, 'h': 1.5,
         'fields': ['customer_id (PK)', 'customer_type', 'segment',
                   'location_city', 'loyalty_tier']},
        {'name': 'DIM_SUPPLIER', 'x': 15, 'y': 1, 'w': 2.2, 'h': 1.5,
         'fields': ['supplier_id (PK)', 'supplier_code', 'supplier_name',
                   'lead_time_days', 'reliability_score']}
    ]
    
    # Draw fact tables
    for table in fact_tables:
        # Box
        rect = FancyBboxPatch((table['x'], table['y']), table['w'], table['h'],
                              boxstyle="round,pad=0.05", linewidth=2,
                              edgecolor='black', facecolor=fact_color, alpha=0.8)
        ax.add_patch(rect)
        
        # Title
        ax.text(table['x'] + table['w']/2, table['y'] + table['h'] - 0.2,
                table['name'], ha='center', va='top', fontweight='bold',
                fontsize=9)
        
        # Fields (first 4 only to save space)
        y_offset = table['y'] + table['h'] - 0.5
        for field in table['fields'][:4]:
            ax.text(table['x'] + 0.1, y_offset, field, ha='left', va='top',
                   fontsize=6.5)
            y_offset -= 0.25
        if len(table['fields']) > 4:
            ax.text(table['x'] + 0.1, y_offset, '...', ha='left', va='top',
                   fontsize=6.5, style='italic')
    
    # Draw dimension tables
    for table in dim_tables:
        # Box
        rect = FancyBboxPatch((table['x'], table['y']), table['w'], table['h'],
                              boxstyle="round,pad=0.05", linewidth=2,
                              edgecolor='black', facecolor=dim_color, alpha=0.8)
        ax.add_patch(rect)
        
        # Title
        ax.text(table['x'] + table['w']/2, table['y'] + table['h'] - 0.15,
                table['name'], ha='center', va='top', fontweight='bold',
                fontsize=8.5)
        
        # Fields (first 4 only)
        y_offset = table['y'] + table['h'] - 0.4
        for field in table['fields'][:4]:
            ax.text(table['x'] + 0.08, y_offset, field, ha='left', va='top',
                   fontsize=6)
            y_offset -= 0.22
        if len(table['fields']) > 4:
            ax.text(table['x'] + 0.08, y_offset, '...', ha='left', va='top',
                   fontsize=6, style='italic')
    
    # Draw relationships
    relationships = [
        # From DIM_TIME to facts
        ((15, 7.4), (11.5, 11)),
        ((15, 7.4), (11.5, 8)),
        ((15, 7.4), (11.5, 5)),
        ((15, 7.4), (11.5, 2)),
        # From DIM_STORE to facts
        ((7.1, 12.9), (9.7, 11)),
        ((7.1, 12.9), (9.7, 8)),
        ((7.1, 12.9), (9.7, 5)),
        ((7.1, 12.9), (9.7, 2)),
        # From DIM_PRODUCT to facts
        ((4.7, 7.4), (9, 11)),
        ((4.7, 7.4), (9, 8)),
        ((4.7, 7.4), (9, 5)),
        ((4.7, 7.4), (9, 2)),
        # From DIM_CUSTOMER to FACT_SALES
        ((7.1, 2.2), (9, 10.5)),
        # From DIM_SUPPLIER to DIM_PRODUCT
        ((15, 2), (4.7, 7)),
    ]
    
    for start, end in relationships:
        arrow = FancyArrowPatch(start, end, arrowstyle='->', 
                               connectionstyle="arc3,rad=.2", 
                               linewidth=1.5, color='gray', alpha=0.7)
        ax.add_patch(arrow)
    
    # Title and legend
    ax.text(10, 14.5, 'Retail Supply Chain - Star Schema Design', 
            ha='center', fontsize=16, fontweight='bold')
    
    fact_patch = mpatches.Patch(color=fact_color, label='Fact Tables', alpha=0.8)
    dim_patch = mpatches.Patch(color=dim_color, label='Dimension Tables', alpha=0.8)
    ax.legend(handles=[fact_patch, dim_patch], loc='upper left', fontsize=10)
    
    plt.tight_layout()
    plt.savefig('C:\\Users\\sudee\\OneDrive\\Desktop\\files\\retail_supply_chain_project\\retail_supply_chain\\schemas\\star_schema_diagram.png', 
                dpi=300, bbox_inches='tight')
    print("✓ Star schema diagram saved")

def create_detailed_er_diagram():
    """Create detailed ER diagram with cardinalities"""
    fig, ax = plt.subplots(figsize=(18, 14))
    ax.set_xlim(0, 22)
    ax.set_ylim(0, 18)
    ax.axis('off')
    
    entity_color = '#A8E6CF'
    
    # Entity positions and details
    entities = [
        {'name': 'STORE', 'x': 3, 'y': 12, 'w': 3, 'h': 2.5,
         'attrs': ['store_id (PK)', 'store_code', 'store_name', 'store_type',
                  'address', 'city', 'state', 'capacity', 'status']},
        {'name': 'PRODUCT', 'x': 10, 'y': 12, 'w': 3, 'h': 2.5,
         'attrs': ['product_id (PK)', 'product_code', 'product_name', 
                  'category', 'brand', 'unit_price', 'reorder_point']},
        {'name': 'SALES', 'x': 17, 'y': 12, 'w': 3, 'h': 2.5,
         'attrs': ['sales_id (PK)', 'store_id (FK)', 'product_id (FK)',
                  'customer_id (FK)', 'quantity_sold', 'total_amount']},
        {'name': 'INVENTORY', 'x': 3, 'y': 8, 'w': 3, 'h': 2.5,
         'attrs': ['inventory_id (PK)', 'store_id (FK)', 'product_id (FK)',
                  'quantity_on_hand', 'reorder_flag']},
        {'name': 'CUSTOMER', 'x': 17, 'y': 8, 'w': 3, 'h': 2,
         'attrs': ['customer_id (PK)', 'customer_type', 'segment',
                  'loyalty_tier']},
        {'name': 'LOGISTICS', 'x': 10, 'y': 5, 'w': 3, 'h': 2.5,
         'attrs': ['logistics_id (PK)', 'source_store_id (FK)', 
                  'dest_store_id (FK)', 'product_id (FK)', 'quantity_shipped']},
        {'name': 'SUPPLIER', 'x': 3, 'y': 3, 'w': 3, 'h': 2,
         'attrs': ['supplier_id (PK)', 'supplier_name', 'lead_time_days',
                  'reliability_score']},
        {'name': 'TIME', 'x': 17, 'y': 3, 'w': 3, 'h': 2,
         'attrs': ['time_id (PK)', 'date_value', 'month', 'quarter', 'year']},
    ]
    
    # Draw entities
    for entity in entities:
        rect = FancyBboxPatch((entity['x'], entity['y']), entity['w'], entity['h'],
                              boxstyle="round,pad=0.08", linewidth=2.5,
                              edgecolor='#2C3E50', facecolor=entity_color, alpha=0.9)
        ax.add_patch(rect)
        
        # Entity name
        ax.text(entity['x'] + entity['w']/2, entity['y'] + entity['h'] - 0.25,
                entity['name'], ha='center', va='top', fontweight='bold',
                fontsize=11)
        
        # Attributes
        y_offset = entity['y'] + entity['h'] - 0.6
        for attr in entity['attrs'][:5]:
            ax.text(entity['x'] + 0.15, y_offset, attr, ha='left', va='top',
                   fontsize=7.5)
            y_offset -= 0.3
        if len(entity['attrs']) > 5:
            ax.text(entity['x'] + 0.15, y_offset, '...', ha='left', va='top',
                   fontsize=7.5, style='italic')
    
    # Draw relationships with cardinalities
    relationships = [
        # (from_entity_center, to_entity_center, from_card, to_card, label)
        ((4.5, 12), (4.5, 10.5), '1', 'M', 'has'),
        ((11.5, 12), (11.5, 7.5), '1', 'M', 'shipped_via'),
        ((18.5, 12), (18.5, 10), '1', 'M', 'made_by'),
        ((6, 13.25), (10, 13.25), '1', 'M', 'sells'),
        ((13, 13.25), (17, 13.25), 'M', '1', 'contains'),
        ((4.5, 8), (10, 6.25), 'M', '1', 'tracks'),
        ((13, 6.25), (18.5, 9), 'M', '1', 'for'),
        ((4.5, 3.5), (10, 13), '1', 'M', 'supplies'),
    ]
    
    for start, end, card1, card2, label in relationships:
        # Draw arrow
        arrow = FancyArrowPatch(start, end, arrowstyle='<->', 
                               connectionstyle="arc3,rad=.1", 
                               linewidth=2, color='#34495E', alpha=0.8)
        ax.add_patch(arrow)
        
        # Cardinalities
        mid_x, mid_y = (start[0] + end[0])/2, (start[1] + end[1])/2
        offset = 0.3
        ax.text(start[0] + offset if start[0] < end[0] else start[0] - offset, 
               start[1] + offset if start[1] < end[1] else start[1] - offset,
               card1, fontsize=10, fontweight='bold', color='red')
        ax.text(end[0] - offset if start[0] < end[0] else end[0] + offset,
               end[1] - offset if start[1] < end[1] else end[1] + offset,
               card2, fontsize=10, fontweight='bold', color='red')
        
        # Relationship label
        ax.text(mid_x, mid_y + 0.5, label, ha='center', fontsize=8,
               style='italic', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    
    # Title
    ax.text(11, 17, 'Retail Supply Chain - Entity Relationship Diagram', 
            ha='center', fontsize=18, fontweight='bold')
    
    # Legend
    legend_text = "PK = Primary Key | FK = Foreign Key | 1:M = One-to-Many"
    ax.text(11, 0.5, legend_text, ha='center', fontsize=9, style='italic')
    
    plt.tight_layout()
    plt.savefig('C:\\Users\\sudee\\OneDrive\\Desktop\\files\\retail_supply_chain_project\\retail_supply_chain\\schemas\\er_diagram.png', 
                dpi=300, bbox_inches='tight')
    print("✓ ER diagram saved")

if __name__ == '__main__':
    print("Generating database diagrams...")
    create_star_schema_diagram()
    create_detailed_er_diagram()
    print("\n✓ All diagrams generated successfully!")
