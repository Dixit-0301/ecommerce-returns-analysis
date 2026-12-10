import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# Create a folder to store our generated PNG charts
os.makedirs("charts", exist_ok=True)

# Connect to the clean SQLite database we built on Day 2
conn = sqlite3.connect("database/ecommerce.db")

# Set a clean visual style for all charts
plt.style.use("seaborn-v0_8-whitegrid")

# ---------------------------------------------------------
# CHART 1: Return Rate (%) by Product Category
# ---------------------------------------------------------
q1 = """
SELECT
    category,
    ROUND(100.0 * SUM(is_returned) / COUNT(order_id), 2) AS return_rate_pct
FROM orders_enriched
GROUP BY category
ORDER BY return_rate_pct ASC;
"""
df_cat = pd.read_sql_query(q1, conn)

plt.figure(figsize=(8, 4.5))
bars = plt.barh(df_cat["category"], df_cat["return_rate_pct"], color="#2b5c8f")
plt.title("Return Rate (%) by Product Category", fontsize=13, fontweight="bold")
plt.xlabel("Return Rate (%)")
plt.xlim(0, df_cat["return_rate_pct"].max() + 5)

# Add exact percentage labels next to each bar
for bar in bars:
    width = bar.get_width()
    plt.text(width + 0.4, bar.get_y() + bar.get_height()/2, f"{width}%", va="center", fontsize=10)

plt.tight_layout()
plt.savefig("charts/1_category_return_rate.png", dpi=300)
plt.close()

# ---------------------------------------------------------
# CHART 2: Return Rate (%) by Payment Mode
# ---------------------------------------------------------
q2 = """
SELECT
    payment_mode,
    ROUND(100.0 * SUM(is_returned) / COUNT(order_id), 2) AS return_rate_pct
FROM orders_enriched
GROUP BY payment_mode
ORDER BY return_rate_pct DESC;
"""
df_pay = pd.read_sql_query(q2, conn)

plt.figure(figsize=(7.5, 4.5))
bars = plt.bar(df_pay["payment_mode"], df_pay["return_rate_pct"], color="#d95f02", width=0.55)
plt.title("Return Rate (%) by Payment Mode", fontsize=13, fontweight="bold")
plt.ylabel("Return Rate (%)")
plt.ylim(0, df_pay["return_rate_pct"].max() + 5)

for bar in bars:
    height = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, height + 0.4, f"{height}%", ha="center", fontsize=10)

plt.tight_layout()
plt.savefig("charts/2_payment_mode_returns.png", dpi=300)
plt.close()

# ---------------------------------------------------------
# CHART 3: Top Customer Return Reasons
# ---------------------------------------------------------
q3 = """
SELECT
    return_reason,
    COUNT(*) AS return_count
FROM returns
GROUP BY return_reason
ORDER BY return_count ASC;
"""
df_reason = pd.read_sql_query(q3, conn)

plt.figure(figsize=(8.5, 4.5))
bars = plt.barh(df_reason["return_reason"], df_reason["return_count"], color="#1b9e77")
plt.title("Breakdown of Customer Return Reasons", fontsize=13, fontweight="bold")
plt.xlabel("Number of Returned Orders")
plt.xlim(0, df_reason["return_count"].max() + 25)

for bar in bars:
    width = bar.get_width()
    plt.text(width + 3, bar.get_y() + bar.get_height()/2, f"{int(width)}", va="center", fontsize=10)

plt.tight_layout()
plt.savefig("charts/3_top_return_reasons.png", dpi=300)
plt.close()

conn.close()
print("Success! 3 EDA charts saved inside the 'charts/' folder.")