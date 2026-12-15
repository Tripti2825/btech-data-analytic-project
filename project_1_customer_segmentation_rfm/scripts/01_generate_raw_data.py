"""Fixed-seed synthetic dataset generator for Customer Segmentation using RFM.

Generates raw retail order lines into data/raw/online_retail_raw.csv with
realistic data-quality issues (duplicates, missing values, invalid values,
inconsistent text) and RFM edge cases (single-order customers, refunds, score ties).
"""

from pathlib import Path
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

SEED = 42
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "online_retail_raw.csv"


def build_product_catalog() -> list[dict]:
    """Return a deterministic 30-SKU retail product catalog across 5 categories."""
    categories = {
        "Electronics": [
            ("Wireless Mouse", 24.99), ("USB-C Hub", 39.50), ("Bluetooth Earbuds", 59.99),
            ("Mechanical Keyboard", 89.00), ("Webcam HD", 49.00), ("Portable SSD 500GB", 74.99),
        ],
        "Home & Kitchen": [
            ("Stainless Kettle", 34.00), ("Air Fryer Liner", 14.50), ("French Press", 28.00),
            ("LED Desk Lamp", 32.50), ("Ceramic Mug Set", 22.00), ("Storage Organizer", 19.99),
        ],
        "Fashion": [
            ("Cotton Hoodie", 45.00), ("Canvas Tote Bag", 18.00), ("Running Socks 3-Pack", 15.00),
            ("Denim Jacket", 79.00), ("Leather Belt", 29.50), ("Polarized Sunglasses", 35.00),
        ],
        "Beauty": [
            ("Vitamin C Serum", 26.00), ("Hydrating Cleanser", 16.50), ("Sunscreen SPF 50", 21.00),
            ("Lip Balm Trio", 12.00), ("Hair Repair Mask", 24.00), ("Aloe Gel", 13.50),
        ],
        "Sports": [
            ("Yoga Mat", 29.00), ("Resistance Bands", 18.50), ("Insulated Bottle", 25.00),
            ("Jump Rope", 14.00), ("Gym Duffel Bag", 48.00), ("Foam Roller", 27.00),
        ],
    }
    catalog = []
    idx = 101
    for cat, items in categories.items():
        for name, price in items:
            catalog.append({
                "ProductID": f"SKU{idx}",
                "ProductName": name,
                "Category": cat,
                "UnitPrice": price,
            })
            idx += 1
    return catalog


def generate_raw_transactions(seed: int = SEED) -> pd.DataFrame:
    """Generate synthetic online retail transactions with injected quality issues."""
    rng = np.random.default_rng(seed)
    catalog = build_product_catalog()
    countries = ["United Kingdom", "USA", "India", "Germany", "Canada", "Australia"]
    country_probs = [0.35, 0.25, 0.18, 0.08, 0.08, 0.06]

    start_date = datetime(2025, 1, 1)
    end_date = datetime(2025, 12, 31)
    total_days = (end_date - start_date).days

    # 600 customers split across behavioral tiers (including ~25% 1-order customers)
    customers = [f"CUST{1001 + i}" for i in range(600)]
    customer_countries = rng.choice(countries, size=len(customers), p=country_probs)

    rows = []
    invoice_counter = 500001

    for cust_idx, cust_id in enumerate(customers):
        tier_roll = rng.random()
        if tier_roll < 0.25:
            n_orders = 1  # Single-order customer edge case
        elif tier_roll < 0.55:
            n_orders = int(rng.integers(2, 4))
        elif tier_roll < 0.85:
            n_orders = int(rng.integers(4, 9))
        else:
            n_orders = int(rng.integers(9, 16))

        country = customer_countries[cust_idx]
        # Give loyal/VIP buyers more recent dates; hibernating buyers older dates
        for _ in range(n_orders):
            if n_orders >= 8:
                day_offset = int(rng.integers(240, total_days + 1))
            elif n_orders == 1:
                day_offset = int(rng.integers(0, total_days - 30))
            else:
                day_offset = int(rng.integers(0, total_days + 1))

            inv_date = start_date + timedelta(
                days=day_offset,
                hours=int(rng.integers(8, 22)),
                minutes=int(rng.integers(0, 60)),
            )
            inv_no = f"INV{invoice_counter}"
            invoice_counter += 1

            n_lines = int(rng.integers(1, 5))
            picked_items = rng.choice(len(catalog), size=n_lines, replace=False)
            order_lines = []
            for item_idx in picked_items:
                item = catalog[int(item_idx)]
                qty = int(rng.integers(1, 6))
                row = {
                    "InvoiceNo": inv_no,
                    "CustomerID": cust_id,
                    "InvoiceDate": inv_date.strftime("%Y-%m-%d %H:%M:%S"),
                    "ProductID": item["ProductID"],
                    "ProductName": item["ProductName"],
                    "Category": item["Category"],
                    "Country": country,
                    "Quantity": qty,
                    "UnitPrice": item["UnitPrice"],
                    "OrderStatus": "Completed",
                }
                rows.append(row)
                order_lines.append(row)

            # ~5% chance of partial or full refund invoice a few days later
            if rng.random() < 0.05:
                refund_line = order_lines[0].copy()
                refund_date = min(inv_date + timedelta(days=int(rng.integers(2, 14))), end_date)
                refund_line["InvoiceNo"] = f"C{inv_no}"
                refund_line["InvoiceDate"] = refund_date.strftime("%Y-%m-%d %H:%M:%S")
                refund_line["Quantity"] = -max(1, int(refund_line["Quantity"] // 2))
                refund_line["OrderStatus"] = "Cancelled"
                rows.append(refund_line)

    df = pd.DataFrame(rows)

    # Inject 1: Duplicate rows (~120 exact duplicates)
    dup_indices = rng.choice(df.index, size=120, replace=False)
    df_dups = df.loc[dup_indices].copy()
    df = pd.concat([df, df_dups], ignore_index=True)

    # Inject 2: Missing values (CustomerID ~90, Category ~35, InvoiceDate ~25)
    null_cust_idx = rng.choice(df.index, size=90, replace=False)
    df.loc[null_cust_idx, "CustomerID"] = np.nan

    remaining_idx = df.index.difference(null_cust_idx)
    null_cat_idx = rng.choice(remaining_idx, size=35, replace=False)
    df.loc[null_cat_idx, "Category"] = np.nan

    remaining_idx = remaining_idx.difference(null_cat_idx)
    null_date_idx = rng.choice(remaining_idx, size=25, replace=False)
    df.loc[null_date_idx, "InvoiceDate"] = np.nan

    # Inject 3: Invalid values (UnitPrice <= 0, Quantity == 0 on Completed, malformed date)
    remaining_idx = remaining_idx.difference(null_date_idx)
    bad_price_idx = rng.choice(remaining_idx, size=30, replace=False)
    df.loc[bad_price_idx[:15], "UnitPrice"] = 0.0
    df.loc[bad_price_idx[15:], "UnitPrice"] = -12.50

    remaining_idx = remaining_idx.difference(bad_price_idx)
    completed_rem = remaining_idx[df.loc[remaining_idx, "OrderStatus"] == "Completed"]
    bad_qty_idx = rng.choice(completed_rem, size=25, replace=False)
    df.loc[bad_qty_idx, "Quantity"] = 0

    remaining_idx = remaining_idx.difference(bad_qty_idx)
    bad_date_idx = rng.choice(remaining_idx, size=15, replace=False)
    df.loc[bad_date_idx, "InvoiceDate"] = "INVALID_DATE"

    # Inject 4: Inconsistent text casing and whitespace (~200 rows)
    text_idx = rng.choice(df.index, size=200, replace=False)
    country_variants = {
        "United Kingdom": "  united kingdom ",
        "USA": "usa  ",
        "India": " INDIA",
        "Germany": "germany",
        "Canada": "  Canada ",
        "Australia": "AUSTRALIA",
    }
    for i in text_idx[:120]:
        c = df.at[i, "Country"]
        if pd.notna(c) and c in country_variants:
            df.at[i, "Country"] = country_variants[c]

    for i in text_idx[120:]:
        cat = df.at[i, "Category"]
        if pd.notna(cat):
            df.at[i, "Category"] = f"  {cat.lower()} " if i % 2 == 0 else cat.upper()

    # Shuffle deterministically
    df = df.sample(frac=1.0, random_state=seed).reset_index(drop=True)
    return df


def main() -> None:
    """Generate raw dataset and save to data/raw/online_retail_raw.csv."""
    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    df = generate_raw_transactions(SEED)
    df.to_csv(RAW_PATH, index=False)
    print(f"[P4] Generated raw dataset: {RAW_PATH}")
    print(f"[P4] Total raw rows: {len(df):,} | Columns: {list(df.columns)}")
    print(df.head(5).to_string(index=False))


if __name__ == "__main__":
    main()
