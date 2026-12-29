import pandas as pd
import sqlite3

def run_etl():
    print("Starting FMCG Intelligence Platform ETL Pipeline...")
    
    # 1. EXTRACT
    products = pd.read_csv("data/raw/products.csv")
    locations = pd.read_csv("data/raw/locations.csv")
    sales = pd.read_csv("data/raw/sales_raw.csv")
    inventory = pd.read_csv("data/raw/inventory_raw.csv")
    
    initial_sales_count = len(sales)
    
    # 2. TRANSFORM & VALIDATE
    sales = sales.drop_duplicates(subset=["transaction_id"])
    sales = sales.dropna(subset=["units_sold"])
    sales = sales[sales["units_sold"] > 0]
    sales["units_sold"] = sales["units_sold"].astype(int)
    
    sales["date"] = pd.to_datetime(sales["date"]).dt.strftime("%Y-%m-%d")
    inventory["snapshot_date"] = pd.to_datetime(inventory["snapshot_date"]).dt.strftime("%Y-%m-%d")
    
    sales = sales.merge(
        products[["product_id", "unit_cost_ngn", "unit_price_ngn"]],
        on="product_id",
        how="left"
    )
    sales["revenue_ngn"] = sales["units_sold"] * sales["unit_price_ngn"]
    sales["profit_ngn"] = sales["units_sold"] * (sales["unit_price_ngn"] - sales["unit_cost_ngn"])
    
    fact_sales = sales[[
        "transaction_id", "date", "product_id", "warehouse_id",
        "units_sold", "revenue_ngn", "profit_ngn", "is_promo"
    ]]
    
    cleaned_sales_count = len(fact_sales)
    print(f"Data Quality Audit: {initial_sales_count - cleaned_sales_count} bad/duplicate records removed.")
    
    # Save clean CSVs (super easy to load into Power BI later)
    products.to_csv("data/processed/dim_products.csv", index=False)
    locations.to_csv("data/processed/dim_locations.csv", index=False)
    fact_sales.to_csv("data/processed/fact_sales.csv", index=False)
    inventory.to_csv("data/processed/fact_inventory.csv", index=False)
    
    # 3. LOAD TO SQLITE
    db_path = "data/fmcg_platform.db"
    conn = sqlite3.connect(db_path)
    
    products.to_sql("dim_products", conn, if_exists="replace", index=False)
    locations.to_sql("dim_locations", conn, if_exists="replace", index=False)
    fact_sales.to_sql("fact_sales", conn, if_exists="replace", index=False)
    inventory.to_sql("fact_inventory", conn, if_exists="replace", index=False)
    
    conn.close()
    print(f"ETL Complete! Database created at {db_path} ({cleaned_sales_count} clean sales rows loaded).")

if __name__ == "__main__":
    run_etl()
