import sqlite3
import pandas as pd

conn = sqlite3.connect("data/fmcg_platform.db")

pd.read_sql_query("SELECT * FROM vw_inventory_risk", conn).to_csv("data/processed/vw_inventory_risk.csv", index=False)
pd.read_sql_query("SELECT * FROM vw_demand_momentum", conn).to_csv("data/processed/vw_demand_momentum.csv", index=False)

conn.close()
print("SQL views exported to data/processed/ for Power BI!")
