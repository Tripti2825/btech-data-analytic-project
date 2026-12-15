"""Fixed-seed synthetic Orders & Returns dataset generator for Product Returns Analysis.

Generates data/raw/orders_raw.csv and data/raw/returns_raw.csv with injected
quality issues (duplicates, nulls, invalid numbers, inconsistent casing) and
topic edge cases: orphan returns, partial returns, and repeated returns.
"""

from pathlib import Path
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

SEED = 42
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"


def build_product_catalog() -> list[dict]:
    """Return 24 retail products across 4 categories with realistic base return probabilities."""
    items = [
        ("SKU301", "Slim Fit Denim Jeans", "Apparel", 54.00, 0.24),
        ("SKU302", "Cotton Crew T-Shirt", "Apparel", 22.00, 0.14),
        ("SKU303", "Wool Blend Blazer", "Apparel", 118.00, 0.21),
        ("SKU304", "Linen Summer Dress", "Apparel", 68.00, 0.26),
        ("SKU305", "Fleece Zip Hoodie", "Apparel", 46.00, 0.12),
        ("SKU306", "Tailored Chinos", "Apparel", 49.00, 0.18),
        ("SKU307", "Running Sneakers", "Footwear", 85.00, 0.22),
        ("SKU308", "Leather Chelsea Boots", "Footwear", 130.00, 0.25),
        ("SKU309", "Canvas Slip-Ons", "Footwear", 42.00, 0.15),
        ("SKU310", "Trail Hiking Shoes", "Footwear", 105.00, 0.19),
        ("SKU311", "Comfort Sandals", "Footwear", 34.00, 0.11),
        ("SKU312", "Formal Oxford Shoes", "Footwear", 115.00, 0.20),
        ("SKU313", "Wireless ANC Headphones", "Electronics", 149.00, 0.16),
        ("SKU314", "Smart Fitness Watch", "Electronics", 129.00, 0.18),
        ("SKU315", "USB-C Fast Charger", "Electronics", 29.00, 0.08),
        ("SKU316", "Portable Bluetooth Speaker", "Electronics", 69.00, 0.13),
        ("SKU317", "4K Action Camera", "Electronics", 179.00, 0.20),
        ("SKU318", "Mechanical Gaming Mouse", "Electronics", 55.00, 0.10),
        ("SKU319", "Ceramic Table Lamp", "Home Decor", 58.00, 0.15),
        ("SKU320", "Woven Throw Blanket", "Home Decor", 39.00, 0.09),
        ("SKU321", "Wall Mirror 24-inch", "Home Decor", 76.00, 0.22),
        ("SKU322", "Scented Candle Trio", "Home Decor", 32.00, 0.07),
        ("SKU323", "Velvet Cushion Cover Set", "Home Decor", 28.00, 0.10),
        ("SKU324", "Minimalist Wall Clock", "Home Decor", 44.00, 0.11),
    ]
    return [
        {"ProductID": pid, "ProductName": n, "Category": c, "UnitPrice": p, "RetProb": r}
        for pid, n, c, p, r in items
    ]


def generate_orders_and_returns(seed: int = SEED) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Generate orders_raw and returns_raw with partial, repeated, and orphan returns."""
    rng = np.random.default_rng(seed)
    catalog = build_product_catalog()
    reasons = [
        "Size / Fit Issue",
        "Defective / Damaged",
        "Not as Described",
        "Changed Mind",
        "Wrong Item Sent",
        "Late Delivery",
    ]
    reason_probs = [0.30, 0.24, 0.17, 0.14, 0.09, 0.06]

    start_date = datetime(2025, 1, 1)
    order_rows = []
    return_rows = []
    line_counter = 1
    ret_counter = 90001

    for o_idx in range(2200):
        order_id = f"ORD{70001 + o_idx}"
        cust_id = f"CUST{5001 + int(rng.integers(0, 650))}"
        o_date = start_date + timedelta(days=int(rng.integers(0, 345)))
        n_items = int(rng.integers(1, 4))
        picked = rng.choice(len(catalog), size=n_items, replace=False)

        for idx in picked:
            item = catalog[int(idx)]
            sold_qty = int(rng.integers(1, 5))
            order_rows.append({
                "OrderLineID": f"OL{line_counter:05d}",
                "OrderID": order_id,
                "CustomerID": cust_id,
                "OrderDate": o_date.strftime("%Y-%m-%d"),
                "ProductID": item["ProductID"],
                "ProductName": item["ProductName"],
                "Category": item["Category"],
                "SoldQty": sold_qty,
                "UnitPrice": item["UnitPrice"],
            })
            line_counter += 1

            # Trigger return based on SKU probability
            if rng.random() < item["RetProb"]:
                reason = str(rng.choice(reasons, p=reason_probs))
                if sold_qty >= 3 and rng.random() < 0.25:
                    # Repeated return edge case: 2 separate returns on the same order-item!
                    r_date1 = o_date + timedelta(days=int(rng.integers(3, 12)))
                    r_date2 = r_date1 + timedelta(days=int(rng.integers(2, 10)))
                    for r_dt in [r_date1, r_date2]:
                        return_rows.append({
                            "ReturnID": f"RET{ret_counter}",
                            "OrderID": order_id,
                            "ProductID": item["ProductID"],
                            "ReturnDate": r_dt.strftime("%Y-%m-%d"),
                            "ReturnQty": 1,
                            "RefundAmount": round(item["UnitPrice"], 2),
                            "ReturnReason": reason,
                        })
                        ret_counter += 1
                else:
                    # Partial return if sold_qty > 1 and random roll, else full
                    ret_qty = int(rng.integers(1, sold_qty)) if (sold_qty > 1 and rng.random() < 0.55) else sold_qty
                    r_date = o_date + timedelta(days=int(rng.integers(3, 21)))
                    return_rows.append({
                        "ReturnID": f"RET{ret_counter}",
                        "OrderID": order_id,
                        "ProductID": item["ProductID"],
                        "ReturnDate": r_date.strftime("%Y-%m-%d"),
                        "ReturnQty": ret_qty,
                        "RefundAmount": round(ret_qty * item["UnitPrice"], 2),
                        "ReturnReason": reason,
                    })
                    ret_counter += 1

    # Inject 45 Orphan Returns (no matching OrderID or wrong ProductID for an existing order)
    for k in range(45):
        item = catalog[int(rng.integers(0, len(catalog)))]
        orphan_order = f"ORD99{900 + k}" if k < 30 else f"ORD{70001 + int(rng.integers(0, 100))}"
        if k >= 30:
            # Ensure wrong ProductID for existing order
            existing_prods = {r["ProductID"] for r in order_rows if r["OrderID"] == orphan_order}
            candidates = [c for c in catalog if c["ProductID"] not in existing_prods]
            if candidates:
                item = candidates[0]
        r_date = start_date + timedelta(days=int(rng.integers(15, 350)))
        r_qty = int(rng.integers(1, 3))
        return_rows.append({
            "ReturnID": f"RET{ret_counter}",
            "OrderID": orphan_order,
            "ProductID": item["ProductID"],
            "ReturnDate": r_date.strftime("%Y-%m-%d"),
            "ReturnQty": r_qty,
            "RefundAmount": round(r_qty * item["UnitPrice"], 2),
            "ReturnReason": str(rng.choice(reasons, p=reason_probs)),
        })
        ret_counter += 1

    orders_df = pd.DataFrame(order_rows)
    returns_df = pd.DataFrame(return_rows)

    # Inject quality anomalies into orders_raw
    o_dups = orders_df.sample(n=80, random_state=seed)
    orders_df = pd.concat([orders_df, o_dups], ignore_index=True)

    o_null_idx = rng.choice(orders_df.index, size=30, replace=False)
    orders_df.loc[o_null_idx[:15], "OrderID"] = np.nan
    orders_df.loc[o_null_idx[15:], "Category"] = np.nan

    o_bad_idx = rng.choice(orders_df.index.difference(o_null_idx), size=35, replace=False)
    orders_df.loc[o_bad_idx[:18], "SoldQty"] = 0
    orders_df.loc[o_bad_idx[18:], "UnitPrice"] = -10.0

    o_text_idx = rng.choice(orders_df.index, size=100, replace=False)
    for i in o_text_idx:
        cat = orders_df.at[i, "Category"]
        if pd.notna(cat):
            orders_df.at[i, "Category"] = f" {cat.lower()} " if i % 2 == 0 else cat.upper()

    # Inject quality anomalies into returns_raw
    r_dups = returns_df.sample(n=35, random_state=seed)
    returns_df = pd.concat([returns_df, r_dups], ignore_index=True)

    r_null_idx = rng.choice(returns_df.index, size=20, replace=False)
    returns_df.loc[r_null_idx[:10], "OrderID"] = np.nan
    returns_df.loc[r_null_idx[10:], "ReturnReason"] = np.nan

    r_bad_idx = rng.choice(returns_df.index.difference(r_null_idx), size=20, replace=False)
    returns_df.loc[r_bad_idx, "ReturnQty"] = 0

    r_text_idx = rng.choice(returns_df.index, size=90, replace=False)
    for i in r_text_idx:
        rs = returns_df.at[i, "ReturnReason"]
        if pd.notna(rs):
            returns_df.at[i, "ReturnReason"] = f"  {rs.lower()} " if i % 2 == 0 else rs.upper()

    orders_df = orders_df.sample(frac=1.0, random_state=seed).reset_index(drop=True)
    returns_df = returns_df.sample(frac=1.0, random_state=seed).reset_index(drop=True)
    return orders_df, returns_df


def main() -> None:
    """Generate orders_raw.csv and returns_raw.csv into data/raw/."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    orders_df, returns_df = generate_orders_and_returns(SEED)
    orders_df.to_csv(RAW_DIR / "orders_raw.csv", index=False)
    returns_df.to_csv(RAW_DIR / "returns_raw.csv", index=False)
    print(f"[P4] Generated orders_raw.csv ({len(orders_df):,} rows) & returns_raw.csv ({len(returns_df):,} rows)")
    print("\nSample orders_raw:")
    print(orders_df.head(5).to_string(index=False))
    print("\nSample returns_raw:")
    print(returns_df.head(5).to_string(index=False))


if __name__ == "__main__":
    main()
