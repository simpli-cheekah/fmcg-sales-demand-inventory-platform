from fastapi import FastAPI, Query
import sqlite3
import pandas as pd
from typing import Optional

app = FastAPI(
    title="FMCG Sales, Demand & Inventory Intelligence Platform API",
    description="Enterprise API serving regional revenue metrics, stockout alerts, replenishment recommendations, and demand anomaly signals.",
    version="1.0.0"
)

DB_PATH = "data/fmcg_platform.db"

def query_db(sql: str, params: tuple = ()):
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(sql, conn, params=params)
    conn.close()
    return df.to_dict(orient="records")

@app.get("/")
def health_check():
    return {"status": "online", "platform": "FMCG Sales, Demand & Inventory Intelligence Platform"}

@app.get("/api/v1/sales/summary")
def get_sales_summary(region: Optional[str] = Query(None, description="Filter by region e.g., Lagos, South-East")):
    sql = """
    SELECT 
        l.region,
        l.channel,
        p.category,
        SUM(s.units_sold) AS total_units_sold,
        SUM(s.revenue_ngn) AS total_revenue_ngn,
        SUM(s.profit_ngn) AS total_profit_ngn
    FROM fact_sales s
    JOIN dim_locations l ON s.warehouse_id = l.warehouse_id
    JOIN dim_products p ON s.product_id = p.product_id
    """
    params = ()
    if region:
        sql += " WHERE l.region = ?"
        params = (region,)
    sql += " GROUP BY l.region, l.channel, p.category ORDER BY total_revenue_ngn DESC"
    return {"data": query_db(sql, params)}

@app.get("/api/v1/inventory/alerts")
def get_inventory_alerts(status: Optional[str] = Query(None, description="Filter: CRITICAL - STOCKOUT IMMINENT, REORDER NEEDED, OVERSTOCKED")):
    sql = "SELECT * FROM vw_inventory_risk"
    params = ()
    if status:
        sql += " WHERE inventory_status = ?"
        params = (status,)
    else:
        sql += " WHERE inventory_status != 'HEALTHY'"
    sql += " ORDER BY days_of_inventory_remaining ASC"
    return {"alerts_count": len(query_db(sql, params)), "alerts": query_db(sql, params)}

@app.get("/api/v1/demand/anomalies")
def get_demand_anomalies():
    sql = "SELECT * FROM vw_demand_momentum"
    return {"demand_signals": query_db(sql)}
