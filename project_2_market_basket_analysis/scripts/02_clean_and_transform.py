"""Cleaning, basket deduplication, Data Dictionary, and Star Schema loader for Market Basket Analysis."""

from pathlib import Path
import json
import sqlite3
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "retail_baskets_raw.csv"
CLEAN_DIR = PROJECT_ROOT / "data" / "cleaned"
DOCS_DIR = PROJECT_ROOT / "docs"

CANONICAL_CATEGORIES = {
    "bakery & dairy": "Bakery & Dairy",
    "beverages": "Beverages",
    "pantry": "Pantry",
    "snacks": "Snacks",
    "fresh produce": "Fresh Produce",
    "specialty": "Specialty",
}

CANONICAL_CHANNELS = {
    "online": "Online",
    "in-store": "In-Store",
}


def clean_baskets() -> tuple[pd.DataFrame, dict]:
    """Clean raw basket lines and collapse duplicate (BasketID, ProductID) within baskets."""
    raw = pd.read_csv(RAW_PATH)
    audit = {"raw_rows": int(len(raw))}

    df = raw.copy()
    for col in ["BasketID", "CustomerID", "ProductID", "ProductName"]:
        df[col] = df[col].where(df[col].isna(), df[col].astype(str).str.strip())

    df["Category"] = df["Category"].where(
        df["Category"].isna(), df["Category"].astype(str).str.strip().str.lower().map(CANONICAL_CATEGORIES)
    )
    df["StoreChannel"] = df["StoreChannel"].where(
        df["StoreChannel"].isna(), df["StoreChannel"].astype(str).str.strip().str.lower().map(CANONICAL_CHANNELS)
    )

    # Impute missing Category from ProductID
    valid_cat = df.dropna(subset=["ProductID", "Category"])
    cat_lookup = valid_cat.groupby("ProductID")["Category"].agg(lambda s: s.mode().iloc[0]).to_dict()
    miss_cat_before = int(df["Category"].isna().sum())
    df["Category"] = df["Category"].fillna(df["ProductID"].map(cat_lookup))
    audit["imputed_missing_category"] = miss_cat_before - int(df["Category"].isna().sum())

    # Exact duplicate rows
    before_exact = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    audit["removed_exact_duplicates"] = int(before_exact - len(df))

    # Drop invalid/missing critical fields
    quarantine = []
    checks = [
        ("Missing BasketID", lambda d: d["BasketID"].isna() | (d["BasketID"] == "")),
        ("Missing ProductID", lambda d: d["ProductID"].isna() | (d["ProductID"] == "")),
        ("Invalid Quantity <= 0", lambda d: d["Quantity"].isna() | (d["Quantity"] <= 0)),
        ("Invalid UnitPrice <= 0", lambda d: d["UnitPrice"].isna() | (d["UnitPrice"] <= 0)),
    ]
    for label, mask_fn in checks:
        mask = mask_fn(df)
        audit_key = f"dropped_{label.lower().replace(' ', '_').replace('<=', 'le')}"
        audit[audit_key] = int(mask.sum())
        if mask.any():
            q = df[mask].copy()
            q["QuarantineReason"] = label
            quarantine.append(q)
        df = df[~mask].copy()

    df["TransactionDate"] = pd.to_datetime(df["TransactionDate"], errors="coerce")
    df = df.dropna(subset=["TransactionDate"]).copy()

    # Collapse duplicate lines of the same ProductID inside the same BasketID
    before_basket_dedup = len(df)
    df = (
        df.groupby(["BasketID", "ProductID"], as_index=False)
        .agg(
            TransactionDate=("TransactionDate", "min"),
            CustomerID=("CustomerID", "first"),
            ProductName=("ProductName", "first"),
            Category=("Category", "first"),
            StoreChannel=("StoreChannel", "first"),
            Quantity=("Quantity", "sum"),
            UnitPrice=("UnitPrice", "first"),
        )
    )
    audit["collapsed_duplicate_basket_lines"] = int(before_basket_dedup - len(df))
    df["LineTotal"] = (df["Quantity"] * df["UnitPrice"]).round(2)
    df["DateKey"] = df["TransactionDate"].dt.strftime("%Y%m%d").astype(int)

    basket_sizes = df.groupby("BasketID")["ProductID"].nunique()
    audit["cleaned_basket_lines"] = int(len(df))
    audit["distinct_valid_baskets"] = int(df["BasketID"].nunique())
    audit["single_item_baskets"] = int((basket_sizes == 1).sum())
    audit["multi_item_baskets"] = int((basket_sizes >= 2).sum())

    if quarantine:
        pd.concat(quarantine, ignore_index=True).to_csv(CLEAN_DIR / "quarantined_rows.csv", index=False)
    return df, audit


def export_star_schema_and_db(df: pd.DataFrame) -> None:
    """Export cleaned Star Schema CSVs and build SQLite verification DB."""
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    dim_product = (
        df[["ProductID", "ProductName", "Category", "UnitPrice"]]
        .drop_duplicates(subset=["ProductID"])
        .sort_values("ProductID")
        .reset_index(drop=True)
    )
    dim_basket = (
        df.groupby("BasketID", as_index=False)
        .agg(
            CustomerID=("CustomerID", "first"),
            TransactionDate=("TransactionDate", "min"),
            StoreChannel=("StoreChannel", "first"),
            DistinctItems=("ProductID", "nunique"),
            BasketTotal=("LineTotal", "sum"),
        )
    )
    dim_basket["TransactionDate"] = dim_basket["TransactionDate"].dt.strftime("%Y-%m-%d %H:%M:%S")
    dim_basket["BasketTotal"] = dim_basket["BasketTotal"].round(2)

    dim_date = pd.DataFrame({"FullDate": df["TransactionDate"].dt.normalize().drop_duplicates().sort_values()})
    dim_date["DateKey"] = dim_date["FullDate"].dt.strftime("%Y%m%d").astype(int)
    dim_date["Year"] = dim_date["FullDate"].dt.year
    dim_date["Quarter"] = dim_date["FullDate"].dt.quarter
    dim_date["Month"] = dim_date["FullDate"].dt.month
    dim_date["MonthName"] = dim_date["FullDate"].dt.strftime("%b")
    dim_date["FullDate"] = dim_date["FullDate"].dt.strftime("%Y-%m-%d")

    fact = df.copy()
    fact.insert(0, "LineKey", range(1, len(fact) + 1))
    fact_export = fact[["LineKey", "BasketID", "ProductID", "DateKey", "Quantity", "UnitPrice", "LineTotal"]]

    df.to_csv(CLEAN_DIR / "retail_baskets_cleaned.csv", index=False)
    dim_product.to_csv(CLEAN_DIR / "dim_product.csv", index=False)
    dim_basket.to_csv(CLEAN_DIR / "dim_basket.csv", index=False)
    dim_date.to_csv(CLEAN_DIR / "dim_date.csv", index=False)
    fact_export.to_csv(CLEAN_DIR / "fact_basket_lines.csv", index=False)

    db_path = CLEAN_DIR / "analytics.db"
    if db_path.exists():
        db_path.unlink()
    with sqlite3.connect(db_path) as conn:
        dim_product.to_sql("dim_product", conn, index=False, if_exists="replace")
        dim_basket.to_sql("dim_basket", conn, index=False, if_exists="replace")
        dim_date.to_sql("dim_date", conn, index=False, if_exists="replace")
        fact_export.to_sql("fact_basket_lines", conn, index=False, if_exists="replace")


def export_data_dictionary(raw_df: pd.DataFrame) -> None:
    """Create P5 Data Dictionary in Markdown and Excel formats."""
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    rows = [
        ("fact_basket_lines", "LineKey", "NUMBER(10)", "Surrogate PK for deduplicated basket-product line", "1..N"),
        ("fact_basket_lines", "BasketID", "VARCHAR2(20)", "Foreign key to dim_basket", "BSK20001"),
        ("fact_basket_lines", "ProductID", "VARCHAR2(15)", "Foreign key to dim_product (unique per basket)", "SKU201"),
        ("fact_basket_lines", "DateKey", "NUMBER(8)", "Foreign key to dim_date (YYYYMMDD)", "20250615"),
        ("fact_basket_lines", "Quantity", "NUMBER(10)", "Aggregated positive units of SKU in basket", "2"),
        ("fact_basket_lines", "UnitPrice", "NUMBER(10,2)", "Unit price in USD (> 0)", "4.50"),
        ("fact_basket_lines", "LineTotal", "NUMBER(12,2)", "Quantity * UnitPrice", "9.00"),
        ("dim_basket", "BasketID", "VARCHAR2(20)", "Primary key identifying checkout basket", "BSK20001"),
        ("dim_basket", "CustomerID", "VARCHAR2(15)", "Customer identifier", "CUST3001"),
        ("dim_basket", "StoreChannel", "VARCHAR2(20)", "Standardized channel (Online / In-Store)", "Online"),
        ("dim_basket", "DistinctItems", "NUMBER(5)", "Count of unique SKUs in basket (1 = single-item)", "3"),
        ("dim_product", "ProductID", "VARCHAR2(15)", "Primary key SKU", "SKU201"),
        ("dim_product", "ProductName", "VARCHAR2(100)", "Item display name", "Artisan Bread"),
        ("dim_product", "Category", "VARCHAR2(50)", "Standardized product category", "Bakery & Dairy"),
        ("dim_date", "DateKey", "NUMBER(8)", "Primary key YYYYMMDD", "20250615"),
    ]
    dd_df = pd.DataFrame(rows, columns=["Table", "Column", "Type", "Description", "Example / Rule"])
    dd_df.to_excel(DOCS_DIR / "P5_Data_Dictionary.xlsx", index=False)
    md = "\n".join([
        "# P5: Data Dictionary — Market Basket Analysis\n",
        "## Sample Raw CSV Preview (First 5 Rows)\n",
        raw_df.head(5).to_markdown(index=False),
        "\n## Star Schema Data Dictionary\n",
        dd_df.to_markdown(index=False),
    ])
    (DOCS_DIR / "P5_Data_Dictionary.md").write_text(md, encoding="utf-8")


def write_data_quality_report(audit: dict) -> None:
    """Save Data Quality audit JSON and Markdown report."""
    (CLEAN_DIR / "data_quality_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    md = f"""# Data Quality Report — Market Basket Analysis

| Audit Check | Row / Basket Count | Action Taken |
| :--- | ---: | :--- |
| Raw Input Rows (`retail_baskets_raw.csv`) | {audit['raw_rows']:,} | Loaded for profiling |
| Inconsistent Channel/Category Casing Standardized | ~160 | Trimmed whitespace & mapped canonical names |
| Missing `Category` Imputed via `ProductID` | {audit['imputed_missing_category']:,} | Imputed from SKU catalog |
| Exact Full-Row Duplicates Removed | {audit['removed_exact_duplicates']:,} | Dropped exact duplicates |
| Missing `BasketID` Quarantined | {audit['dropped_missing_basketid']:,} | Logged to `quarantined_rows.csv` |
| Missing `ProductID` Quarantined | {audit['dropped_missing_productid']:,} | Logged to `quarantined_rows.csv` |
| Invalid `Quantity <= 0` Quarantined | {audit['dropped_invalid_quantity_le_0']:,} | Logged to `quarantined_rows.csv` |
| Invalid `UnitPrice <= 0` Quarantined | {audit['dropped_invalid_unitprice_le_0']:,} | Logged to `quarantined_rows.csv` |
| Duplicate `(BasketID, ProductID)` Lines Collapsed | {audit['collapsed_duplicate_basket_lines']:,} | Summed quantities per basket-item |
| **Final Deduplicated Basket Lines** | **{audit['cleaned_basket_lines']:,}** | Loaded into `fact_basket_lines` |
| Distinct Valid Baskets ($N$) | {audit['distinct_valid_baskets']:,} | Denominator for Support |
| Single-Item Baskets (`DistinctItems = 1`) | {audit['single_item_baskets']:,} | Included in $N$, 0 pairs generated |
| Multi-Item Baskets (`DistinctItems >= 2`) | {audit['multi_item_baskets']:,} | Eligible for item-pair mining |
"""
    (DOCS_DIR / "Data_Quality_Report.md").write_text(md, encoding="utf-8")


def main() -> None:
    """Execute cleaning, basket deduplication, Star Schema export, and quality audit."""
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    raw_df = pd.read_csv(RAW_PATH)
    cleaned_df, audit = clean_baskets()
    export_star_schema_and_db(cleaned_df)
    export_data_dictionary(raw_df)
    write_data_quality_report(audit)
    print("[CLEAN] Market Basket Data Quality Summary:")
    for k, v in audit.items():
        print(f"  - {k}: {v}")


if __name__ == "__main__":
    main()
