import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

np.random.seed(42)
random.seed(42)

# 1. Products Catalogue
products = [
    ("PRD-001", "ChocoMalt 400g", "Beverages", 1800, 2400, 5),
    ("PRD-002", "ChocoMalt Refill 800g", "Beverages", 3300, 4200, 5),
    ("PRD-003", "GoldCrest Instant Coffee 100g", "Beverages", 2100, 2900, 7),
    ("PRD-004", "VitaMilk Full Cream 400g", "Dairy", 2500, 3200, 6),
    ("PRD-005", "VitaMilk Sachet Pack (10x)", "Dairy", 1200, 1600, 4),
    ("PRD-006", "MamaChoice Seasoning Cubes (100x)", "Culinary", 950, 1350, 3),
    ("PRD-007", "JollofMix Spice Sachet", "Culinary", 150, 250, 3),
    ("PRD-008", "NutriOats Family Pack 500g", "Cereals", 1600, 2200, 6),
    ("PRD-009", "BabyGrow Infant Cereal 400g", "Cereals", 2800, 3600, 7),
    ("PRD-010", "CrispBite Wafer Roll", "Confectionery", 300, 500, 4),
]
df_products = pd.DataFrame(products, columns=[
    "product_id", "product_name", "category", "unit_cost_ngn", "unit_price_ngn", "lead_time_days"
])

# 2. Nigerian Regional Warehouses
locations = [
    ("WH-LAG", "Lagos", "Ikeja", "Distributor"),
    ("WH-SW", "South-West", "Ibadan", "Retail"),
    ("WH-SE", "South-East", "Onitsha", "Distributor"),
    ("WH-NC", "North-Central", "Abuja", "Retail"),
    ("WH-NW", "North-West", "Kano", "Distributor"),
]
df_locations = pd.DataFrame(locations, columns=[
    "warehouse_id", "region", "city", "channel"
])

# 3. Generate 90 Days of Sales Transactions
end_date = datetime(2026, 12, 28)
start_date = end_date - timedelta(days=90)
date_range = pd.date_range(start_date, end_date)

sales_rows = []
tx_id = 10000

for single_date in date_range:
    for _, loc in df_locations.iterrows():
        region_multiplier = 1.6 if loc["region"] in ["Lagos", "South-East"] else 1.0
        
        for _, prod in df_products.iterrows():
            # Simulate a recent 14-day demand spike for ChocoMalt & Seasoning
            recent_spike = 1.8 if (single_date >= end_date - timedelta(days=14) and prod["product_id"] in ["PRD-001", "PRD-006"]) else 1.0
            is_promo = 1 if random.random() < 0.2 else 0
            promo_boost = 1.35 if is_promo else 1.0
            
            base_units = random.randint(15, 65)
            units_sold = int(base_units * region_multiplier * recent_spike * promo_boost)
            
            sales_rows.append({
                "transaction_id": f"TX-{tx_id}",
                "date": single_date.strftime("%Y-%m-%d"),
                "product_id": prod["product_id"],
                "warehouse_id": loc["warehouse_id"],
                "units_sold": units_sold,
                "is_promo": is_promo
            })
            tx_id += 1

df_sales = pd.DataFrame(sales_rows)

# Inject realistic messy data so our ETL pipeline has real cleaning work
df_sales.loc[10, "units_sold"] = -15
df_sales.loc[45, "units_sold"] = np.nan
df_sales = pd.concat([df_sales, df_sales.iloc[:5]])

# 4. Generate Current Inventory Snapshot
inv_rows = []
for _, loc in df_locations.iterrows():
    for _, prod in df_products.iterrows():
        avg_daily_est = 45 if loc["region"] in ["Lagos", "South-East"] else 30
        safety_stock = avg_daily_est * 3
        reorder_point = (avg_daily_est * prod["lead_time_days"]) + safety_stock
        
        if prod["product_id"] == "PRD-001" and loc["warehouse_id"] == "WH-LAG":
            stock_on_hand = 85   # Critical stockout risk
        elif prod["product_id"] == "PRD-006" and loc["warehouse_id"] == "WH-SE":
            stock_on_hand = 110  # Low stock risk
        elif prod["product_id"] == "PRD-009":
            stock_on_hand = 2500 # Overstocked
        else:
            stock_on_hand = random.randint(int(reorder_point * 0.7), int(reorder_point * 1.8))
            
        inv_rows.append({
            "snapshot_date": end_date.strftime("%Y-%m-%d"),
            "product_id": prod["product_id"],
            "warehouse_id": loc["warehouse_id"],
            "stock_on_hand": stock_on_hand,
            "reorder_point": reorder_point,
            "safety_stock": safety_stock
        })

df_inventory = pd.DataFrame(inv_rows)

df_products.to_csv("data/raw/products.csv", index=False)
df_locations.to_csv("data/raw/locations.csv", index=False)
df_sales.to_csv("data/raw/sales_raw.csv", index=False)
df_inventory.to_csv("data/raw/inventory_raw.csv", index=False)

print("Raw datasets generated successfully in data/raw/!")
