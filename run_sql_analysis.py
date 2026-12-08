import os
import sqlite3
import pandas as pd

os.makedirs("sql", exist_ok=True)
conn = sqlite3.connect("database/ecommerce.db")

queries = {
    "1_overall_kpi_summary": """
        SELECT
            COUNT(order_id) AS total_orders,
            SUM(is_returned) AS total_returns,
            ROUND(100.0 * SUM(is_returned) / COUNT(order_id), 2) AS return_rate_pct,
            ROUND(SUM(net_revenue), 2) AS total_net_revenue,
            ROUND(SUM(CASE WHEN is_returned = 1 THEN net_revenue ELSE 0 END), 2) AS revenue_lost_to_returns
        FROM orders_enriched;
    """,
    "2_return_rate_by_category": """
        SELECT
            category,
            COUNT(order_id) AS total_orders,
            SUM(is_returned) AS returned_orders,
            ROUND(100.0 * SUM(is_returned) / COUNT(order_id), 2) AS return_rate_pct,
            ROUND(SUM(net_revenue), 2) AS net_revenue,
            ROUND(SUM(CASE WHEN is_returned = 1 THEN net_revenue ELSE 0 END), 2) AS lost_revenue
        FROM orders_enriched
        GROUP BY category
        ORDER BY return_rate_pct DESC;
    """,
    "3_payment_mode_impact": """
        SELECT
            payment_mode,
            COUNT(order_id) AS total_orders,
            SUM(is_returned) AS returned_orders,
            ROUND(100.0 * SUM(is_returned) / COUNT(order_id), 2) AS return_rate_pct,
            ROUND(AVG(days_to_return), 1) AS avg_days_to_return
        FROM orders_enriched
        GROUP BY payment_mode
        ORDER BY return_rate_pct DESC;
    """,
    "4_discount_tier_vs_returns": """
        SELECT
            CASE
                WHEN discount_pct = 0 THEN 'No Discount (0%)'
                WHEN discount_pct <= 15 THEN 'Low Discount (5-15%)'
                WHEN discount_pct <= 20 THEN 'Medium Discount (20%)'
                ELSE 'High Discount (30-40%)'
            END AS discount_tier,
            COUNT(order_id) AS total_orders,
            ROUND(100.0 * SUM(is_returned) / COUNT(order_id), 2) AS return_rate_pct
        FROM orders_enriched
        GROUP BY discount_tier
        ORDER BY return_rate_pct DESC;
    """,
    "5_top_return_reasons": """
        SELECT
            return_reason,
            COUNT(*) AS return_count,
            ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM returns), 2) AS share_pct
        FROM returns
        GROUP BY return_reason
        ORDER BY return_count DESC;
    """
}

# Save pure .sql file for GitHub portfolio readability
with open("sql/business_analysis.sql", "w") as f:
    for name, sql in queries.items():
        f.write(f"-- {name}\n{sql.strip()}\n\n")

# Execute and print results
for name, sql in queries.items():
    print(f"\n=== {name.upper()} ===")
    df = pd.read_sql_query(sql, conn)
    print(df.to_string(index=False))

conn.close()
print("\nSaved SQL queries to sql/business_analysis.sql")