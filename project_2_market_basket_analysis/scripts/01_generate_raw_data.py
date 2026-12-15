"""Fixed-seed synthetic dataset generator for Market Basket Analysis.

Generates data/raw/retail_baskets_raw.csv with realistic co-purchase clusters
and topic-specific edge cases: single-item baskets, rare items, duplicate
lines within the same basket, missing IDs, invalid values, and mixed casing.
"""

from pathlib import Path
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

SEED = 42
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "retail_baskets_raw.csv"


def build_grocery_catalog() -> tuple[list[dict], dict[str, dict]]:
    """Return 28 retail/grocery SKUs (24 regular + 4 intentional rare specialty SKUs)."""
    items = [
        # Regular SKUs (SKU201 - SKU224)
        ("SKU201", "Artisan Bread", "Bakery & Dairy", 4.50),
        ("SKU202", "Organic Butter", "Bakery & Dairy", 5.25),
        ("SKU203", "Whole Milk 1L", "Bakery & Dairy", 3.40),
        ("SKU204", "Greek Yogurt", "Bakery & Dairy", 4.80),
        ("SKU205", "Cheddar Cheese", "Bakery & Dairy", 6.10),
        ("SKU206", "Arabica Coffee", "Beverages", 11.50),
        ("SKU207", "Oat Milk 1L", "Beverages", 4.20),
        ("SKU208", "Green Tea Box", "Beverages", 5.90),
        ("SKU209", "Sparkling Water", "Beverages", 2.99),
        ("SKU210", "Pasta Penne", "Pantry", 3.20),
        ("SKU211", "Marinara Sauce", "Pantry", 4.75),
        ("SKU212", "Olive Oil 500ml", "Pantry", 12.99),
        ("SKU213", "Basmati Rice 2kg", "Pantry", 8.50),
        ("SKU214", "Rolled Oats", "Pantry", 4.10),
        ("SKU215", "Raw Honey", "Pantry", 7.80),
        ("SKU216", "Tortilla Chips", "Snacks", 3.90),
        ("SKU217", "Salsa Dip", "Snacks", 4.40),
        ("SKU218", "Dark Chocolate", "Snacks", 4.60),
        ("SKU219", "Roasted Almonds", "Snacks", 7.50),
        ("SKU220", "Granola Bar Pack", "Snacks", 5.20),
        ("SKU221", "Organic Bananas", "Fresh Produce", 2.50),
        ("SKU222", "Avocado Twin Pack", "Fresh Produce", 4.90),
        ("SKU223", "Baby Spinach", "Fresh Produce", 3.60),
        ("SKU224", "Cherry Tomatoes", "Fresh Produce", 3.80),
        # Rare Specialty SKUs (SKU225 - SKU228) appearing in < 12 baskets
        ("SKU225", "Truffle Oil", "Specialty", 24.99),
        ("SKU226", "Saffron Tin", "Specialty", 29.50),
        ("SKU227", "Matcha Ceremonial", "Specialty", 22.00),
        ("SKU228", "Kombucha Reserve", "Specialty", 9.99),
    ]
    catalog = [
        {"ProductID": pid, "ProductName": name, "Category": cat, "UnitPrice": price}
        for pid, name, cat, price in items
    ]
    by_id = {x["ProductID"]: x for x in catalog}
    return catalog, by_id


def generate_raw_baskets(seed: int = SEED) -> pd.DataFrame:
    """Generate ~2,100 baskets with embedded co-purchase bundles and data-quality flaws."""
    rng = np.random.default_rng(seed)
    catalog, by_id = build_grocery_catalog()
    regular_ids = [x["ProductID"] for x in catalog[:24]]
    rare_ids = [x["ProductID"] for x in catalog[24:]]

    # Intentional affinity pairs for realistic market basket lift
    bundles = [
        ("SKU201", "SKU202", 0.62),  # Artisan Bread + Organic Butter
        ("SKU206", "SKU207", 0.58),  # Arabica Coffee + Oat Milk
        ("SKU210", "SKU211", 0.66),  # Pasta Penne + Marinara Sauce
        ("SKU216", "SKU217", 0.64),  # Tortilla Chips + Salsa Dip
        ("SKU214", "SKU221", 0.52),  # Rolled Oats + Organic Bananas
        ("SKU214", "SKU215", 0.48),  # Rolled Oats + Raw Honey
        ("SKU222", "SKU201", 0.45),  # Avocado + Artisan Bread
        ("SKU211", "SKU212", 0.44),  # Marinara Sauce + Olive Oil
        ("SKU204", "SKU215", 0.40),  # Greek Yogurt + Raw Honey
        ("SKU206", "SKU218", 0.38),  # Arabica Coffee + Dark Chocolate
    ]

    start_date = datetime(2025, 1, 1)
    rows = []
    n_baskets = 2100

    for b_idx in range(n_baskets):
        basket_id = f"BSK{20001 + b_idx}"
        cust_id = f"CUST{3001 + int(rng.integers(0, 480))}"
        tx_date = (start_date + timedelta(days=int(rng.integers(0, 365)), hours=int(rng.integers(7, 22)))).strftime("%Y-%m-%d %H:%M:%S")
        channel = "Online" if rng.random() < 0.45 else "In-Store"

        # ~20% single-item baskets
        if rng.random() < 0.20:
            chosen = [str(rng.choice(regular_ids))]
        else:
            basket_set = set()
            # Trigger 0 to 2 affinity bundles
            anchor = str(rng.choice(regular_ids))
            basket_set.add(anchor)
            for a, b, prob in bundles:
                if a == anchor and rng.random() < prob:
                    basket_set.add(b)
                elif b == anchor and rng.random() < (prob * 0.65):
                    basket_set.add(a)

            extra_k = int(rng.integers(1, 4))
            for item_id in rng.choice(regular_ids, size=extra_k, replace=False):
                basket_set.add(str(item_id))

            # Occasionally inject a rare specialty item (rare-item edge case)
            if rng.random() < 0.015:
                basket_set.add(str(rng.choice(rare_ids)))
            chosen = list(basket_set)

        for pid in chosen:
            item = by_id[pid]
            rows.append({
                "BasketID": basket_id,
                "TransactionDate": tx_date,
                "CustomerID": cust_id,
                "ProductID": item["ProductID"],
                "ProductName": item["ProductName"],
                "Category": item["Category"],
                "StoreChannel": channel,
                "Quantity": int(rng.integers(1, 4)),
                "UnitPrice": item["UnitPrice"],
            })

    df = pd.DataFrame(rows)

    # Inject duplicate lines within the SAME basket (different quantities / double scan!)
    dup_within_idx = rng.choice(df.index, size=140, replace=False)
    dup_within = df.loc[dup_within_idx].copy()
    dup_within["Quantity"] = 1
    df = pd.concat([df, dup_within], ignore_index=True)

    # Inject exact row duplicates (~80 rows)
    exact_dup_idx = rng.choice(df.index, size=80, replace=False)
    df = pd.concat([df, df.loc[exact_dup_idx]], ignore_index=True)

    # Inject missing values (BasketID ~40, Category ~40, ProductID ~30)
    null_b_idx = rng.choice(df.index, size=40, replace=False)
    df.loc[null_b_idx, "BasketID"] = np.nan

    rem = df.index.difference(null_b_idx)
    null_c_idx = rng.choice(rem, size=40, replace=False)
    df.loc[null_c_idx, "Category"] = np.nan

    rem = rem.difference(null_c_idx)
    null_p_idx = rng.choice(rem, size=30, replace=False)
    df.loc[null_p_idx, "ProductID"] = np.nan

    # Inject invalid Quantity <= 0 and UnitPrice <= 0
    rem = rem.difference(null_p_idx)
    bad_q_idx = rng.choice(rem, size=30, replace=False)
    df.loc[bad_q_idx, "Quantity"] = 0

    rem = rem.difference(bad_q_idx)
    bad_pr_idx = rng.choice(rem, size=30, replace=False)
    df.loc[bad_pr_idx, "UnitPrice"] = -2.50

    # Inject inconsistent casing/whitespace in Category & StoreChannel
    text_idx = rng.choice(df.index, size=160, replace=False)
    for i in text_idx[:80]:
        ch = df.at[i, "StoreChannel"]
        if pd.notna(ch):
            df.at[i, "StoreChannel"] = f"  {ch.lower()} " if i % 2 == 0 else ch.upper()
    for i in text_idx[80:]:
        cat = df.at[i, "Category"]
        if pd.notna(cat):
            df.at[i, "Category"] = f" {cat.lower()} " if i % 2 == 0 else cat.upper()

    df = df.sample(frac=1.0, random_state=seed).reset_index(drop=True)
    return df


def main() -> None:
    """Generate raw retail basket dataset into data/raw/retail_baskets_raw.csv."""
    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    df = generate_raw_baskets(SEED)
    df.to_csv(RAW_PATH, index=False)
    print(f"[P4] Generated raw basket dataset: {RAW_PATH}")
    print(f"[P4] Total raw rows: {len(df):,} | Columns: {list(df.columns)}")
    print(df.head(5).to_string(index=False))


if __name__ == "__main__":
    main()
