-- ================================================================
-- RETAIL SUPPLY CHAIN ANALYTICS - SQL QUERIES
-- Sample queries for supply chain optimization and reporting
-- ================================================================

-- ----------------------------------------------------------------
-- 1. INVENTORY MANAGEMENT QUERIES
-- ----------------------------------------------------------------

-- Query 1.1: Current inventory status with reorder alerts
SELECT 
    ds.store_name,
    ds.city,
    dp.product_name,
    dp.category,
    fi.quantity_on_hand,
    dp.reorder_point,
    CASE 
        WHEN fi.quantity_on_hand <= dp.reorder_point THEN 'REORDER NOW'
        WHEN fi.quantity_on_hand <= dp.reorder_point * 1.5 THEN 'LOW STOCK'
        ELSE 'ADEQUATE'
    END as stock_status,
    fi.days_of_supply
FROM fact_inventory fi
JOIN dim_store ds ON fi.store_id = ds.store_id
JOIN dim_product dp ON fi.product_id = dp.product_id
WHERE fi.time_id = (SELECT MAX(time_id) FROM fact_inventory)
    AND fi.reorder_flag = TRUE
ORDER BY ds.city, dp.category, stock_status DESC;

-- Query 1.2: Inventory turnover analysis by product category
SELECT 
    dp.category,
    SUM(fs.quantity_sold) as total_sold,
    AVG(fi.quantity_on_hand) as avg_inventory,
    SUM(fs.quantity_sold) / NULLIF(AVG(fi.quantity_on_hand), 0) as turnover_ratio,
    COUNT(DISTINCT ds.store_id) as num_stores
FROM fact_sales fs
JOIN dim_product dp ON fs.product_id = dp.product_id
JOIN dim_store ds ON fs.store_id = ds.store_id
JOIN fact_inventory fi ON fs.product_id = fi.product_id 
    AND fs.store_id = fi.store_id
    AND fs.time_id = fi.time_id
JOIN dim_time dt ON fs.time_id = dt.time_id
WHERE dt.year = 2024
GROUP BY dp.category
ORDER BY turnover_ratio DESC;

-- Query 1.3: Stock-out incidents analysis
SELECT 
    dt.year,
    dt.month,
    dp.category,
    COUNT(DISTINCT CONCAT(fi.store_id, '-', fi.product_id)) as stockout_incidents,
    COUNT(DISTINCT fi.store_id) as affected_stores,
    SUM(COALESCE(fs.quantity_sold, 0)) as potential_lost_sales
FROM fact_inventory fi
JOIN dim_time dt ON fi.time_id = dt.time_id
JOIN dim_product dp ON fi.product_id = dp.product_id
LEFT JOIN fact_sales fs ON fi.store_id = fs.store_id 
    AND fi.product_id = fs.product_id
    AND fi.time_id = fs.time_id
WHERE fi.stock_out_flag = TRUE
GROUP BY dt.year, dt.month, dp.category
ORDER BY dt.year DESC, dt.month DESC, stockout_incidents DESC;

-- ----------------------------------------------------------------
-- 2. SALES PERFORMANCE QUERIES
-- ----------------------------------------------------------------

-- Query 2.1: Top performing products by revenue
SELECT 
    dp.product_name,
    dp.category,
    dp.brand,
    SUM(fs.quantity_sold) as total_units_sold,
    SUM(fs.total_amount) as total_revenue,
    SUM(fs.profit_amount) as total_profit,
    AVG(fs.unit_price) as avg_selling_price,
    (SUM(fs.profit_amount) / NULLIF(SUM(fs.total_amount), 0)) * 100 as profit_margin_pct
FROM fact_sales fs
JOIN dim_product dp ON fs.product_id = dp.product_id
JOIN dim_time dt ON fs.time_id = dt.time_id
WHERE dt.year = 2024
GROUP BY dp.product_id, dp.product_name, dp.category, dp.brand
ORDER BY total_revenue DESC
LIMIT 20;

-- Query 2.2: Sales trend analysis with year-over-year comparison
SELECT 
    dt.year,
    dt.month,
    dt.month_name,
    SUM(fs.total_amount) as monthly_revenue,
    SUM(fs.profit_amount) as monthly_profit,
    LAG(SUM(fs.total_amount)) OVER (PARTITION BY dt.month ORDER BY dt.year) as prev_year_revenue,
    ((SUM(fs.total_amount) - LAG(SUM(fs.total_amount)) OVER (PARTITION BY dt.month ORDER BY dt.year)) 
        / NULLIF(LAG(SUM(fs.total_amount)) OVER (PARTITION BY dt.month ORDER BY dt.year), 0)) * 100 as yoy_growth_pct
FROM fact_sales fs
JOIN dim_time dt ON fs.time_id = dt.time_id
GROUP BY dt.year, dt.month, dt.month_name
ORDER BY dt.year, dt.month;

-- Query 2.3: Customer segment analysis
SELECT 
    dc.customer_type,
    dc.segment,
    dc.loyalty_tier,
    COUNT(DISTINCT dc.customer_id) as num_customers,
    SUM(fs.total_amount) as total_revenue,
    AVG(fs.total_amount) as avg_transaction_value,
    COUNT(fs.sales_id) as total_transactions,
    SUM(fs.quantity_sold) as total_units
FROM fact_sales fs
JOIN dim_customer dc ON fs.customer_id = dc.customer_id
JOIN dim_time dt ON fs.time_id = dt.time_id
WHERE dt.year = 2024
GROUP BY dc.customer_type, dc.segment, dc.loyalty_tier
ORDER BY total_revenue DESC;

-- ----------------------------------------------------------------
-- 3. LOGISTICS AND SUPPLY CHAIN QUERIES
-- ----------------------------------------------------------------

-- Query 3.1: Warehouse transfer efficiency
SELECT 
    ds_src.store_name as source_warehouse,
    ds_dest.store_name as destination_warehouse,
    COUNT(fl.logistics_id) as num_shipments,
    SUM(fl.quantity_shipped) as total_quantity,
    AVG(fl.delivery_days) as avg_delivery_days,
    SUM(fl.shipping_cost) as total_shipping_cost,
    (SUM(CASE WHEN fl.on_time_flag = TRUE THEN 1 ELSE 0 END) * 100.0 / COUNT(*)) as on_time_pct,
    SUM(fl.damage_quantity) as total_damaged_units
FROM fact_logistics fl
JOIN dim_store ds_src ON fl.source_store_id = ds_src.store_id
JOIN dim_store ds_dest ON fl.destination_store_id = ds_dest.store_id
JOIN dim_time dt ON fl.time_id = dt.time_id
WHERE dt.year = 2024
GROUP BY ds_src.store_name, ds_dest.store_name
HAVING COUNT(fl.logistics_id) > 10
ORDER BY total_quantity DESC;

-- Query 3.2: Supplier performance scorecard
SELECT 
    dsu.supplier_name,
    dsu.country,
    COUNT(DISTINCT dp.product_id) as products_supplied,
    AVG(dsu.lead_time_days) as avg_lead_time,
    dsu.reliability_score,
    SUM(fs.quantity_sold) as total_units_sold,
    SUM(fs.total_amount) as total_revenue_generated
FROM dim_supplier dsu
JOIN dim_product dp ON dsu.supplier_id = dp.supplier_id
JOIN fact_sales fs ON dp.product_id = fs.product_id
JOIN dim_time dt ON fs.time_id = dt.time_id
WHERE dt.year = 2024
GROUP BY dsu.supplier_id, dsu.supplier_name, dsu.country, dsu.reliability_score
ORDER BY total_revenue_generated DESC;

-- Query 3.3: Regional distribution efficiency
SELECT 
    ds.state,
    COUNT(DISTINCT ds.store_id) as num_stores,
    SUM(fi.quantity_on_hand) as total_inventory,
    SUM(fs.total_amount) as total_sales,
    AVG(fl.delivery_days) as avg_delivery_time,
    (SUM(fs.total_amount) / NULLIF(SUM(fi.inventory_value), 0)) as sales_to_inventory_ratio
FROM dim_store ds
LEFT JOIN fact_inventory fi ON ds.store_id = fi.store_id
LEFT JOIN fact_sales fs ON ds.store_id = fs.store_id
LEFT JOIN fact_logistics fl ON ds.store_id = fl.destination_store_id
WHERE ds.status = 'active'
GROUP BY ds.state
ORDER BY total_sales DESC;

-- ----------------------------------------------------------------
-- 4. DEMAND FORECASTING QUERIES
-- ----------------------------------------------------------------

-- Query 4.1: Forecast accuracy analysis
SELECT 
    dp.product_name,
    dp.category,
    dt.month_name,
    SUM(fdf.forecasted_quantity) as forecasted_demand,
    SUM(fs.quantity_sold) as actual_demand,
    ABS(SUM(fs.quantity_sold) - SUM(fdf.forecasted_quantity)) as forecast_error,
    (ABS(SUM(fs.quantity_sold) - SUM(fdf.forecasted_quantity)) * 100.0 / 
        NULLIF(SUM(fs.quantity_sold), 0)) as mape_pct,
    AVG(fdf.confidence_level) as avg_confidence
FROM fact_demand_forecast fdf
JOIN dim_product dp ON fdf.product_id = dp.product_id
JOIN dim_time dt ON fdf.time_id = dt.time_id
LEFT JOIN fact_sales fs ON fdf.product_id = fs.product_id 
    AND fdf.store_id = fs.store_id 
    AND fdf.time_id = fs.time_id
WHERE dt.year = 2024
GROUP BY dp.product_id, dp.product_name, dp.category, dt.month, dt.month_name
ORDER BY forecast_error DESC
LIMIT 20;

-- Query 4.2: Demand patterns by cluster
SELECT 
    fdf.cluster_id,
    COUNT(DISTINCT fdf.product_id) as products_in_cluster,
    AVG(fdf.forecasted_quantity) as avg_forecasted_demand,
    MIN(fdf.forecasted_quantity) as min_demand,
    MAX(fdf.forecasted_quantity) as max_demand,
    STDDEV(fdf.forecasted_quantity) as demand_volatility,
    AVG(fdf.confidence_level) as avg_confidence
FROM fact_demand_forecast fdf
JOIN dim_time dt ON fdf.time_id = dt.time_id
WHERE dt.year = 2024 AND fdf.cluster_id IS NOT NULL
GROUP BY fdf.cluster_id
ORDER BY fdf.cluster_id;

-- ----------------------------------------------------------------
-- 5. SECURITY AND AUDIT QUERIES
-- ----------------------------------------------------------------

-- Query 5.1: API access patterns and anomalies
SELECT 
    DATE(timestamp) as access_date,
    api_endpoint,
    COUNT(*) as request_count,
    COUNT(DISTINCT user_id) as unique_users,
    COUNT(DISTINCT ip_address) as unique_ips,
    AVG(response_time_ms) as avg_response_time,
    SUM(CASE WHEN response_code >= 400 THEN 1 ELSE 0 END) as error_count,
    (SUM(CASE WHEN response_code >= 400 THEN 1 ELSE 0 END) * 100.0 / COUNT(*)) as error_rate_pct
FROM api_access_log
WHERE timestamp >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
GROUP BY DATE(timestamp), api_endpoint
HAVING error_rate_pct > 5 OR request_count > 10000
ORDER BY access_date DESC, request_count DESC;

-- Query 5.2: Security threat summary
SELECT 
    threat_type,
    severity,
    COUNT(*) as incident_count,
    SUM(CASE WHEN mitigated = TRUE THEN 1 ELSE 0 END) as mitigated_count,
    (SUM(CASE WHEN mitigated = TRUE THEN 1 ELSE 0 END) * 100.0 / COUNT(*)) as mitigation_rate_pct,
    MAX(timestamp) as last_incident
FROM security_threat_log
WHERE timestamp >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
GROUP BY threat_type, severity
ORDER BY 
    CASE severity 
        WHEN 'critical' THEN 1 
        WHEN 'high' THEN 2 
        WHEN 'medium' THEN 3 
        ELSE 4 
    END,
    incident_count DESC;

-- Query 5.3: Suspicious user activity detection
SELECT 
    user_id,
    COUNT(DISTINCT api_endpoint) as endpoints_accessed,
    COUNT(*) as total_requests,
    COUNT(DISTINCT ip_address) as unique_ips,
    MIN(timestamp) as first_access,
    MAX(timestamp) as last_access,
    SUM(CASE WHEN response_code = 403 THEN 1 ELSE 0 END) as forbidden_attempts,
    SUM(CASE WHEN response_code = 401 THEN 1 ELSE 0 END) as unauthorized_attempts
FROM api_access_log
WHERE timestamp >= DATE_SUB(CURDATE(), INTERVAL 1 DAY)
GROUP BY user_id
HAVING 
    COUNT(*) > 1000  -- High request volume
    OR COUNT(DISTINCT ip_address) > 5  -- Multiple IPs
    OR SUM(CASE WHEN response_code = 403 THEN 1 ELSE 0 END) > 10  -- Multiple forbidden attempts
ORDER BY total_requests DESC;

-- ================================================================
-- END OF QUERIES
-- ================================================================
