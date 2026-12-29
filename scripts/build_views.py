import sqlite3

DB_PATH = "data/fmcg_platform.db"

def create_business_views():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1. Inventory Risk & Replenishment View
    cursor.execute("DROP VIEW IF EXISTS vw_inventory_risk;")
    cursor.execute("""
    CREATE VIEW vw_inventory_risk AS
    WITH recent_velocity AS (
        SELECT 
            product_id,
            warehouse_id,
            ROUND(SUM(units_sold) / 30.0, 2) AS avg_daily_sales_30d
        FROM fact_sales
        WHERE date >= date((SELECT MAX(date) FROM fact_sales), '-30 days')
        GROUP BY product_id, warehouse_id
    )
    SELECT 
        i.snapshot_date,
        l.region,
        l.city,
        l.channel,
        p.product_id,
        p.product_name,
        p.category,
        p.lead_time_days,
        i.stock_on_hand,
        i.reorder_point,
        i.safety_stock,
        COALESCE(v.avg_daily_sales_30d, 0) AS avg_daily_sales_30d,
        CASE 
            WHEN COALESCE(v.avg_daily_sales_30d, 0) > 0 
            THEN ROUND(i.stock_on_hand / v.avg_daily_sales_30d, 1)
            ELSE 999.0 
        END AS days_of_inventory_remaining,
        CASE 
            WHEN i.stock_on_hand <= i.safety_stock THEN 'CRITICAL - STOCKOUT IMMINENT'
            WHEN i.stock_on_hand <= i.reorder_point THEN 'REORDER NEEDED'
            WHEN COALESCE(v.avg_daily_sales_30d, 0) > 0 
                 AND (i.stock_on_hand / v.avg_daily_sales_30d) > 45 THEN 'OVERSTOCKED'
            ELSE 'HEALTHY'
        END AS inventory_status,
        CASE 
            WHEN i.stock_on_hand <= i.reorder_point 
            THEN MAX(0, ROUND((COALESCE(v.avg_daily_sales_30d, 0) * (p.lead_time_days + 14)) + i.safety_stock - i.stock_on_hand, 0))
            ELSE 0
        END AS suggested_reorder_qty
    FROM fact_inventory i
    JOIN dim_products p ON i.product_id = p.product_id
    JOIN dim_locations l ON i.warehouse_id = l.warehouse_id
    LEFT JOIN recent_velocity v 
        ON i.product_id = v.product_id AND i.warehouse_id = v.warehouse_id;
    """)

    # 2. Demand Momentum & Anomaly View
    cursor.execute("DROP VIEW IF EXISTS vw_demand_momentum;")
    cursor.execute("""
    CREATE VIEW vw_demand_momentum AS
    WITH windows AS (
        SELECT 
            product_id,
            SUM(CASE WHEN date >= date((SELECT MAX(date) FROM fact_sales), '-14 days') THEN units_sold ELSE 0 END) / 14.0 AS recent_14d_rate,
            SUM(CASE WHEN date < date((SELECT MAX(date) FROM fact_sales), '-14 days') 
                      AND date >= date((SELECT MAX(date) FROM fact_sales), '-74 days') THEN units_sold ELSE 0 END) / 60.0 AS baseline_60d_rate
        FROM fact_sales
        GROUP BY product_id
    )
    SELECT 
        p.product_id,
        p.product_name,
        p.category,
        ROUND(w.recent_14d_rate, 1) AS recent_14d_daily_avg,
        ROUND(w.baseline_60d_rate, 1) AS baseline_60d_daily_avg,
        ROUND(((w.recent_14d_rate - w.baseline_60d_rate) / NULLIF(w.baseline_60d_rate, 0)) * 100, 1) AS demand_change_pct,
        CASE 
            WHEN ((w.recent_14d_rate - w.baseline_60d_rate) / NULLIF(w.baseline_60d_rate, 0)) >= 0.25 THEN 'DEMAND SURGE'
            WHEN ((w.recent_14d_rate - w.baseline_60d_rate) / NULLIF(w.baseline_60d_rate, 0)) <= -0.20 THEN 'DEMAND DROP'
            ELSE 'STABLE'
        END AS demand_signal
    FROM windows w
    JOIN dim_products p ON w.product_id = p.product_id
    ORDER BY demand_change_pct DESC;
    """)

    conn.commit()
    conn.close()
    print("SQL Business Views created successfully!")

if __name__ == "__main__":
    create_business_views()
