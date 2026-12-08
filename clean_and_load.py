import os
import sqlite3
import pandas as pd

os.makedirs("data/processed", exist_ok=True)
os.makedirs("database", exist_ok=True)

# 1. Load raw CSVs
orders = pd.read_csv("data/raw/orders.csv")
returns = pd.read_csv("data/raw/returns.csv")

print(f"Raw orders: {len(orders)} rows | Raw returns: {len(returns)} rows")

# 2. Data Cleaning
# Remove exact/duplicate order_ids (keep first occurrence)
orders = orders.drop_duplicates(subset=["order_id"], keep="first").copy()
returns = returns.drop_duplicates(subset=["order_id"], keep="first").copy()

# Fill missing cities with 'Unknown'
orders["city"] = orders["city"].fillna("Unknown").str.strip()

# Standardize datetime columns
orders["order_date"] = pd.to_datetime(orders["order_date"])
returns["return_date"] = pd.to_datetime(returns["return_date"])

# 3. Feature Engineering (Business Metrics)
orders["gross_amount"] = (orders["unit_price"] * orders["quantity"]).round(2)
orders["discount_amount"] = (orders["gross_amount"] * (orders["discount_pct"] / 100.0)).round(2)
orders["net_revenue"] = (orders["gross_amount"] - orders["discount_amount"]).round(2)
orders["order_month"] = orders["order_date"].dt.to_period("M").astype(str)

# Merge return flag & days-to-return onto orders for fast BI/SQL analysis
merged = orders.merge(
    returns[["order_id", "return_id", "return_date", "return_reason", "refund_status"]],
    on="order_id",
    how="left",
)
merged["is_returned"] = merged["return_id"].notna().astype(int)
merged["days_to_return"] = (merged["return_date"] - merged["order_date"]).dt.days

# 4. Save Cleaned CSVs
orders.to_csv("data/processed/orders_clean.csv", index=False)
returns.to_csv("data/processed/returns_clean.csv", index=False)
merged.to_csv("data/processed/orders_enriched.csv", index=False)

# 5. Load into SQLite Database
db_path = "database/ecommerce.db"
conn = sqlite3.connect(db_path)

orders.to_sql("orders", conn, if_exists="replace", index=False)
returns.to_sql("returns", conn, if_exists="replace", index=False)
merged.to_sql("orders_enriched", conn, if_exists="replace", index=False)

# Verify row counts via SQL
cursor = conn.cursor()
for table in ["orders", "returns", "orders_enriched"]:
    count = cursor.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"SQLite table '{table}': {count} rows")

conn.close()
print("Done! Cleaned datasets saved and loaded into database/ecommerce.db")