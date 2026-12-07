import os
import random
import numpy as np
import pandas as pd

os.makedirs("data/raw", exist_ok=True)
np.random.seed(42)
random.seed(42)

n_orders = 5000
categories = {
    "Electronics": (1500, 45000),
    "Fashion": (400, 4000),
    "Home & Kitchen": (500, 12000),
    "Beauty": (200, 2500),
    "Sports": (600, 8000),
}
cities = [
    "Mumbai", "Delhi", "Bengaluru", "Hyderabad",
    "Pune", "Prayagraj", "Lucknow", "Jaipur",
]
payment_modes = ["UPI", "Credit Card", "Debit Card", "COD"]

order_ids = [f"ORD-{10000 + i}" for i in range(n_orders)]
dates = pd.date_range("2025-01-01", "2025-12-31", freq="h")
order_dates = np.random.choice(dates, size=n_orders)
chosen_cats = np.random.choice(
    list(categories.keys()), size=n_orders, p=[0.22, 0.30, 0.20, 0.15, 0.13]
)

prices = [round(np.random.uniform(*categories[cat]), 2) for cat in chosen_cats]
quantities = np.random.choice([1, 2, 3, 4], size=n_orders, p=[0.65, 0.22, 0.09, 0.04])
discounts = np.random.choice(
    [0, 5, 10, 15, 20, 30, 40], size=n_orders, p=[0.25, 0.15, 0.20, 0.15, 0.12, 0.08, 0.05]
)

orders_df = pd.DataFrame({
    "order_id": order_ids,
    "customer_id": [f"CUST-{np.random.randint(1000, 2800)}" for _ in range(n_orders)],
    "order_date": order_dates,
    "category": chosen_cats,
    "city": np.random.choice(cities, size=n_orders),
    "payment_mode": np.random.choice(payment_modes, size=n_orders, p=[0.45, 0.20, 0.15, 0.20]),
    "unit_price": prices,
    "quantity": quantities,
    "discount_pct": discounts,
})

# Inject realistic messiness (missing cities & duplicate rows)
orders_df.loc[np.random.choice(orders_df.index, 45, replace=False), "city"] = np.nan
orders_df = pd.concat([orders_df, orders_df.sample(20, random_state=42)], ignore_index=True)

# Simulate returns based on category, discount, and COD
return_rows = []
reasons = ["Defective / Damaged", "Size / Fit Issue", "Wrong Item Sent", "Quality Not As Expected", "Changed Mind"]
for idx, row in orders_df.drop_duplicates("order_id").iterrows():
    prob = 0.08
    if row["category"] in ["Fashion", "Electronics"]:
        prob += 0.09
    if row["discount_pct"] >= 30:
        prob += 0.12
    if row["payment_mode"] == "COD":
        prob += 0.06
    if np.random.rand() < prob:
        days_later = int(np.random.randint(2, 18))
        return_date = pd.to_datetime(row["order_date"]) + pd.Timedelta(days=days_later)
        reason = (
            "Size / Fit Issue"
            if row["category"] == "Fashion" and np.random.rand() < 0.55
            else random.choice(reasons)
        )
        return_rows.append({
            "return_id": f"RET-{5000 + len(return_rows)}",
            "order_id": row["order_id"],
            "return_date": return_date,
            "return_reason": reason,
            "refund_status": np.random.choice(["Completed", "Pending"], p=[0.88, 0.12]),
        })

returns_df = pd.DataFrame(return_rows)
orders_df.to_csv("data/raw/orders.csv", index=False)
returns_df.to_csv("data/raw/returns.csv", index=False)
print(f"Done! Created orders.csv ({len(orders_df)} rows) and returns.csv ({len(returns_df)} rows)")