# FMCG Sales, Demand & Inventory Intelligence Platform

An end-to-end data engineering, SQL analytics, REST API, and Business Intelligence solution designed to help consumer goods companies monitor regional revenue, detect demand anomalies, and prevent warehouse stockouts across Nigerian distribution channels.

---

## Business Problem
Fast-Moving Consumer Goods (FMCG) companies operating across multiple regions face constant operational tension between **stockouts** (lost sales during sudden demand spikes) and **overstocking** (working capital tied up in slow-moving inventory). Management needed a unified intelligence system to answer:
* Which commercial regions and channels (**Distributors vs. Retail**) generate the highest revenue and gross profit?
* Which SKUs are approaching stockout based on real-time 30-day sales velocity and supplier lead times?
* Which products are experiencing unusual 14-day demand surges compared to their 60-day baseline?
* How much inventory should be replenished per warehouse to prevent stockouts?

---

## Platform Previews

### 1. Commercial & Revenue Overview (Power BI)
![Overview Dashboard](https://github.com/simpli-cheekah/fmcg-sales-demand-inventory-platform/blob/main/assests%2FOverview_dashboard.png)

### 2. Inventory Risk & Demand Control Tower (Power BI)
![Inventory Monitor](https://github.com/simpli-cheekah/fmcg-sales-demand-inventory-platform/blob/main/assests%2Finventory_dashboard.png)

### 3. Live REST API Documentation (FastAPI Swagger UI)
![FastAPI Docs](https://github.com/simpli-cheekah/fmcg-sales-demand-inventory-platform/blob/main/assests%2Ffastapi_docs%201.png)

### 4. Executive Business & Technical Insights Report(docs)
![Executive Business & Technical Insights Report](https://github.com/simpli-cheekah/fmcg-sales-demand-inventory-platform/blob/main/Executive_Insights_Report.docx)

---

## System Architecture & Tech Stack

```text
Raw CSV Logs ──> Python & Pandas ETL ──> SQLite Star Schema ──> SQL Business Views
                                                                       │
                                              ┌────────────────────────┴────────────────────────┐
                                              ▼                                                 ▼
                                       FastAPI REST API                                 Power BI Dashboard
                                (Automated Alerts & Downstream Apps)              (Executive & Supply Chain BI)
```

* **Data Ingestion (`scripts/generate_raw_data.py`):** Simulates 90 days of multi-region FMCG transactions across 5 Nigerian commercial hubs (**Lagos, South-West, South-East, North-Central, North-West**) with realistic data quality anomalies.
* **ETL Pipeline (`scripts/etl_pipeline.py`):** Cleans raw transaction logs using **Python & Pandas** (deduplication, null/negative value filtering, Naira revenue and gross profit computation) and loads a structured Star Schema into **SQLite** (`data/fmcg_platform.db`).
* **SQL Analytics Engine (`scripts/build_views.py`):** Encapsulates core supply chain logic into reusable SQL views:
  * `vw_inventory_risk`: Calculates 30-day average daily velocity, **Days of Inventory Remaining (DOI)**, stockout risk flags (`CRITICAL - STOCKOUT IMMINENT`, `REORDER NEEDED`, `OVERSTOCKED`, `HEALTHY`), and dynamic reorder quantities.
  * `vw_demand_momentum`: Compares 14-day sales run-rate against a 60-day baseline to detect demand surges (`>= +25%`) and drops (`<= -20%`).
* **REST API Service (`api/main.py`):** Built with **FastAPI** to expose live endpoints (`/api/v1/sales/summary`, `/api/v1/inventory/alerts`, `/api/v1/demand/anomalies`) with interactive Swagger documentation.
* **Business Intelligence (`bi/`):** Two-page **Power BI** executive dashboard combining commercial performance tracking with a supply chain replenishment control tower.

---

## Key Insights & Business Impact
* **Regional Revenue Concentration:** Lagos and South-East distributor hubs drive over **45%** of total revenue volume.
* **Proactive Stockout Prevention:** Identified a **+78% 14-day demand surge** on *ChocoMalt 400g* and *MamaChoice Seasoning Cubes*, triggering immediate critical replenishment alerts before stock depletion.
* **Working Capital Optimization:** Flagged overstocked infant cereal SKUs (`>45 days` of inventory cover) to pause unnecessary reorders.

---

## Project Structure

```text
fmcg-sales-demand-inventory-platform/
├── api/
│   └── main.py                  # FastAPI application & endpoints
├── assets/
│   ├── overview_dashboard.png   # Power BI Page 1 screenshot
│   ├── inventory_monitor.png    # Power BI Page 2 screenshot
│   └── fastapi_docs.png         # FastAPI Swagger UI screenshot
├── bi/
│   └── FMCG_Sales_Demand_Inventory_Platform.pbix
├── data/
│   ├── raw/                     # Simulated raw CSV extracts
│   ├── processed/               # Cleaned Star Schema & SQL view exports
│   └── fmcg_platform.db         # SQLite relational database
├── scripts/
│   ├── generate_raw_data.py     # Synthetic FMCG data generator
│   ├── etl_pipeline.py          # Data cleaning, validation & DB loader
│   ├── build_views.py           # SQL analytical views creation
│   └── export_views.py          # Analytical view exporter for BI
├── .gitignore
├── requirements.txt
└── README.md
```

---

## How to Run Locally

**1. Clone the repository**
```bash
git clone https://github.com
cd fmcg-sales-demand-inventory-platform
```

**2. Set up virtual environment & install dependencies**
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**3. Run the ETL pipeline & build SQL views**
```bash
python scripts/generate_raw_data.py
python scripts/etl_pipeline.py
python scripts/build_views.py
python scripts/export_views.py
```

**4. Launch the FastAPI server**
```bash
uvicorn api.main:app --reload
```
Open `http://127.0.0` in your browser to explore and test the interactive API endpoints.
