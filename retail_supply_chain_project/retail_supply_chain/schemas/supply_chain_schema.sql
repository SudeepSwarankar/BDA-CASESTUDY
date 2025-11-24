-- ================================================================
-- RETAIL SUPPLY CHAIN DATABASE SCHEMA
-- Star Schema Design for OLAP Operations
-- ================================================================

-- ----------------------------------------------------------------
-- DIMENSION TABLES
-- ----------------------------------------------------------------

-- Store/Warehouse Dimension
CREATE TABLE dim_store (
    store_id INT PRIMARY KEY AUTO_INCREMENT,
    store_code VARCHAR(20) UNIQUE NOT NULL,
    store_name VARCHAR(100) NOT NULL,
    store_type ENUM('warehouse', 'retail', 'distribution_center') NOT NULL,
    address VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(50),
    zip_code VARCHAR(20),
    country VARCHAR(50) DEFAULT 'USA',
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    square_footage INT,
    capacity INT,
    manager_name VARCHAR(100),
    open_date DATE,
    status ENUM('active', 'inactive', 'maintenance') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_store_type (store_type),
    INDEX idx_location (city, state),
    INDEX idx_status (status)
);

-- Product Dimension
CREATE TABLE dim_product (
    product_id INT PRIMARY KEY AUTO_INCREMENT,
    product_code VARCHAR(50) UNIQUE NOT NULL,
    product_name VARCHAR(200) NOT NULL,
    category VARCHAR(100),
    subcategory VARCHAR(100),
    brand VARCHAR(100),
    supplier_id INT,
    unit_price DECIMAL(10, 2),
    cost_price DECIMAL(10, 2),
    unit_of_measure VARCHAR(20),
    weight DECIMAL(8, 2),
    dimensions VARCHAR(50),
    perishable BOOLEAN DEFAULT FALSE,
    shelf_life_days INT,
    reorder_point INT,
    reorder_quantity INT,
    lead_time_days INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_category (category, subcategory),
    INDEX idx_brand (brand),
    INDEX idx_supplier (supplier_id),
    INDEX idx_perishable (perishable)
);

-- Time Dimension
CREATE TABLE dim_time (
    time_id INT PRIMARY KEY AUTO_INCREMENT,
    date_value DATE UNIQUE NOT NULL,
    day_of_week INT,
    day_name VARCHAR(10),
    week_of_year INT,
    month INT,
    month_name VARCHAR(10),
    quarter INT,
    year INT,
    is_weekend BOOLEAN,
    is_holiday BOOLEAN DEFAULT FALSE,
    holiday_name VARCHAR(100),
    fiscal_year INT,
    fiscal_quarter INT,
    
    INDEX idx_date (date_value),
    INDEX idx_year_month (year, month),
    INDEX idx_quarter (year, quarter)
);

-- Customer Dimension (for demand analysis)
CREATE TABLE dim_customer (
    customer_id INT PRIMARY KEY AUTO_INCREMENT,
    customer_code VARCHAR(50) UNIQUE,
    customer_type ENUM('retail', 'wholesale', 'online') NOT NULL,
    segment VARCHAR(50),
    location_city VARCHAR(100),
    location_state VARCHAR(50),
    loyalty_tier VARCHAR(20),
    registration_date DATE,
    
    INDEX idx_customer_type (customer_type),
    INDEX idx_segment (segment)
);

-- Supplier Dimension
CREATE TABLE dim_supplier (
    supplier_id INT PRIMARY KEY AUTO_INCREMENT,
    supplier_code VARCHAR(50) UNIQUE NOT NULL,
    supplier_name VARCHAR(200) NOT NULL,
    contact_person VARCHAR(100),
    email VARCHAR(100),
    phone VARCHAR(20),
    address VARCHAR(255),
    city VARCHAR(100),
    country VARCHAR(50),
    lead_time_days INT,
    reliability_score DECIMAL(3, 2),
    
    INDEX idx_supplier_name (supplier_name),
    INDEX idx_country (country)
);

-- ----------------------------------------------------------------
-- FACT TABLES
-- ----------------------------------------------------------------

-- Sales Fact Table
CREATE TABLE fact_sales (
    sales_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    time_id INT NOT NULL,
    store_id INT NOT NULL,
    product_id INT NOT NULL,
    customer_id INT,
    
    -- Measures
    quantity_sold INT NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    discount_amount DECIMAL(10, 2) DEFAULT 0,
    tax_amount DECIMAL(10, 2) DEFAULT 0,
    total_amount DECIMAL(12, 2) NOT NULL,
    cost_amount DECIMAL(12, 2),
    profit_amount DECIMAL(12, 2),
    
    transaction_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (time_id) REFERENCES dim_time(time_id),
    FOREIGN KEY (store_id) REFERENCES dim_store(store_id),
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
    FOREIGN KEY (customer_id) REFERENCES dim_customer(customer_id),
    
    INDEX idx_time (time_id),
    INDEX idx_store (store_id),
    INDEX idx_product (product_id),
    INDEX idx_composite (time_id, store_id, product_id)
);

-- Inventory Fact Table
CREATE TABLE fact_inventory (
    inventory_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    time_id INT NOT NULL,
    store_id INT NOT NULL,
    product_id INT NOT NULL,
    
    -- Measures
    quantity_on_hand INT NOT NULL,
    quantity_available INT NOT NULL,
    quantity_reserved INT DEFAULT 0,
    quantity_in_transit INT DEFAULT 0,
    reorder_flag BOOLEAN DEFAULT FALSE,
    stock_out_flag BOOLEAN DEFAULT FALSE,
    overstock_flag BOOLEAN DEFAULT FALSE,
    
    days_of_supply DECIMAL(5, 2),
    inventory_value DECIMAL(12, 2),
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (time_id) REFERENCES dim_time(time_id),
    FOREIGN KEY (store_id) REFERENCES dim_store(store_id),
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
    
    INDEX idx_time (time_id),
    INDEX idx_store (store_id),
    INDEX idx_product (product_id),
    INDEX idx_flags (reorder_flag, stock_out_flag),
    UNIQUE KEY unique_inventory (time_id, store_id, product_id)
);

-- Logistics Fact Table
CREATE TABLE fact_logistics (
    logistics_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    time_id INT NOT NULL,
    source_store_id INT NOT NULL,
    destination_store_id INT NOT NULL,
    product_id INT NOT NULL,
    
    -- Measures
    quantity_shipped INT NOT NULL,
    shipping_cost DECIMAL(10, 2),
    delivery_days INT,
    on_time_flag BOOLEAN,
    damage_quantity INT DEFAULT 0,
    
    shipment_date DATE,
    delivery_date DATE,
    carrier VARCHAR(100),
    tracking_number VARCHAR(100),
    
    FOREIGN KEY (time_id) REFERENCES dim_time(time_id),
    FOREIGN KEY (source_store_id) REFERENCES dim_store(store_id),
    FOREIGN KEY (destination_store_id) REFERENCES dim_store(store_id),
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
    
    INDEX idx_time (time_id),
    INDEX idx_source (source_store_id),
    INDEX idx_destination (destination_store_id),
    INDEX idx_product (product_id)
);

-- Demand Forecast Fact Table (ML Model Output)
CREATE TABLE fact_demand_forecast (
    forecast_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    time_id INT NOT NULL,
    store_id INT NOT NULL,
    product_id INT NOT NULL,
    
    -- Measures
    forecasted_quantity INT NOT NULL,
    confidence_level DECIMAL(5, 2),
    lower_bound INT,
    upper_bound INT,
    
    forecast_model VARCHAR(50),
    cluster_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (time_id) REFERENCES dim_time(time_id),
    FOREIGN KEY (store_id) REFERENCES dim_store(store_id),
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
    
    INDEX idx_time (time_id),
    INDEX idx_store_product (store_id, product_id),
    INDEX idx_cluster (cluster_id)
);

-- ----------------------------------------------------------------
-- SECURITY AND AUDIT TABLES
-- ----------------------------------------------------------------

-- API Access Log (for STRIDE analysis)
CREATE TABLE api_access_log (
    log_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    api_endpoint VARCHAR(255) NOT NULL,
    http_method VARCHAR(10),
    user_id INT,
    ip_address VARCHAR(45),
    user_agent TEXT,
    request_body TEXT,
    response_code INT,
    response_time_ms INT,
    authentication_method VARCHAR(50),
    api_key_hash VARCHAR(255),
    
    INDEX idx_timestamp (timestamp),
    INDEX idx_user (user_id),
    INDEX idx_endpoint (api_endpoint),
    INDEX idx_response_code (response_code)
);

-- Security Threat Log
CREATE TABLE security_threat_log (
    threat_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    threat_type ENUM('spoofing', 'tampering', 'repudiation', 'information_disclosure', 
                     'denial_of_service', 'elevation_of_privilege') NOT NULL,
    severity ENUM('low', 'medium', 'high', 'critical') NOT NULL,
    source_ip VARCHAR(45),
    target_resource VARCHAR(255),
    description TEXT,
    mitigated BOOLEAN DEFAULT FALSE,
    mitigation_details TEXT,
    
    INDEX idx_timestamp (timestamp),
    INDEX idx_threat_type (threat_type),
    INDEX idx_severity (severity),
    INDEX idx_mitigated (mitigated)
);

-- ----------------------------------------------------------------
-- VIEWS FOR ANALYTICS
-- ----------------------------------------------------------------

-- Sales Performance View
CREATE VIEW v_sales_performance AS
SELECT 
    dt.date_value,
    dt.year,
    dt.month,
    ds.store_name,
    ds.city,
    dp.product_name,
    dp.category,
    SUM(fs.quantity_sold) as total_quantity,
    SUM(fs.total_amount) as total_revenue,
    SUM(fs.profit_amount) as total_profit,
    AVG(fs.unit_price) as avg_price
FROM fact_sales fs
JOIN dim_time dt ON fs.time_id = dt.time_id
JOIN dim_store ds ON fs.store_id = ds.store_id
JOIN dim_product dp ON fs.product_id = dp.product_id
GROUP BY dt.date_value, dt.year, dt.month, ds.store_name, ds.city, 
         dp.product_name, dp.category;

-- Inventory Status View
CREATE VIEW v_inventory_status AS
SELECT 
    ds.store_name,
    dp.product_name,
    dp.category,
    fi.quantity_on_hand,
    fi.quantity_available,
    fi.reorder_flag,
    fi.stock_out_flag,
    fi.days_of_supply,
    dp.reorder_point
FROM fact_inventory fi
JOIN dim_store ds ON fi.store_id = ds.store_id
JOIN dim_product dp ON fi.product_id = dp.product_id
WHERE fi.time_id = (SELECT MAX(time_id) FROM fact_inventory);

-- ================================================================
-- END OF SCHEMA
-- ================================================================
