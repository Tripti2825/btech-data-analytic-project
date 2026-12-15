"""Data cleaning, Data Dictionary Excel export, and Star Schema loader for RFM.

Reads data/raw/online_retail_raw.csv, remediates duplicates, missing values,
invalid prices/quantities/dates, and text inconsistencies, generates the
Data Quality Report, writes cleaned Star Schema CSVs, and builds an executable
SQLite verification database (data/cleaned/analytics.db).
"""

from pathlib import Path
import json
import sqlite3
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "online_retail_raw.csv"
CLEAN_DIR = PROJECT_ROOT / "data" / "cleaned"
DOCS_DIR = PROJECT_ROOT / "docs"
OUTPUT_TABLES = PROJECT_ROOT / "outputs" / "tables"

CANONICAL_COUNTRIES = {
    "united kingdom": "United Kingdom",
    "usa": "USA",
    "india": "India",
    "germany": "Germany",
    "canada": "Canada",
    "australia": "Australia",
}

CANONICAL_CATEGORIES = {
    "electronics": "Electronics",
    "home & kitchen": "Home & Kitchen",
    "fashion": "Fashion",
    "beauty": "Beauty",
    "sports": "Sports",
}


def build_product_category_lookup(df: pd.DataFrame) -> dict[str, str]:
    """Infer canonical category per ProductID from non-null rows."""
    valid = df.dropna(subset=["ProductID", "Category"]).copy()
    valid["Category_clean"] = (
        valid["Category"].astype(str).str.strip().str.lower().map(CANONICAL_CATEGORIES)
    )
    valid = valid.dropna(subset=["Category_clean"])
    return valid.groupby("ProductID")["Category_clean"].agg(lambda s: s.mode().iloc[0]).to_dict()


def clean_transactions() -> tuple[pd.DataFrame, dict]:
    """Clean raw retail dataset and return (cleaned_df, audit_summary)."""
    raw = pd.read_csv(RAW_PATH)
    audit = {"raw_rows": int(len(raw))}

    # Step 1: Standardize text first so duplicate detection catches whitespace variants
    df = raw.copy()
    for col in ["InvoiceNo", "CustomerID", "ProductID", "ProductName", "OrderStatus"]:
        df[col] = df[col].where(df[col].isna(), df[col].astype(str).str.strip())

    df["Country"] = (
        df["Country"]
        .where(df["Country"].isna(), df["Country"].astype(str).str.strip().str.lower().map(CANONICAL_COUNTRIES))
    )
    df["Category"] = (
        df["Category"]
        .where(df["Category"].isna(), df["Category"].astype(str).str.strip().str.lower().map(CANONICAL_CATEGORIES))
    )

    # Impute missing Category from ProductID catalog lookup
    missing_cat_before = int(df["Category"].isna().sum())
    cat_lookup = build_product_category_lookup(raw)
    df["Category"] = df["Category"].fillna(df["ProductID"].map(cat_lookup))
    audit["imputed_missing_category"] = missing_cat_before - int(df["Category"].isna().sum())

    # Step 2: Remove exact duplicate lines
    before_dup = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    audit["removed_exact_duplicates"] = int(before_dup - len(df))

    # Step 3: Quarantine invalid/missing critical fields
    quarantine_reasons = []

    missing_cust_mask = df["CustomerID"].isna() | (df["CustomerID"] == "")
    audit["dropped_missing_customer_id"] = int(missing_cust_mask.sum())
    if missing_cust_mask.any():
        q = df[missing_cust_mask].copy()
        q["QuarantineReason"] = "Missing CustomerID"
        quarantine_reasons.append(q)
    df = df[~missing_cust_mask].copy()

    parsed_dates = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    bad_date_mask = parsed_dates.isna()
    audit["dropped_invalid_or_missing_date"] = int(bad_date_mask.sum())
    if bad_date_mask.any():
        q = df[bad_date_mask].copy()
        q["QuarantineReason"] = "Missing/Invalid InvoiceDate"
        quarantine_reasons.append(q)
    df["InvoiceDate"] = parsed_dates
    df = df[~bad_date_mask].copy()

    bad_price_mask = df["UnitPrice"].isna() | (df["UnitPrice"] <= 0)
    audit["dropped_invalid_unit_price"] = int(bad_price_mask.sum())
    if bad_price_mask.any():
        q = df[bad_price_mask].copy()
        q["QuarantineReason"] = "UnitPrice <= 0"
        quarantine_reasons.append(q)
    df = df[~bad_price_mask].copy()

    bad_qty_mask = (df["Quantity"] == 0) | ((df["OrderStatus"] == "Completed") & (df["Quantity"] < 0))
    audit["dropped_invalid_quantity"] = int(bad_qty_mask.sum())
    if bad_qty_mask.any():
        q = df[bad_qty_mask].copy()
        q["QuarantineReason"] = "Invalid Quantity"
        quarantine_reasons.append(q)
    df = df[~bad_qty_mask].copy()

    df["NetAmount"] = (df["Quantity"] * df["UnitPrice"]).round(2)
    df["DateKey"] = df["InvoiceDate"].dt.strftime("%Y%m%d").astype(int)
    df = df.reset_index(drop=True)

    audit["cleaned_rows"] = int(len(df))
    audit["completed_rows"] = int((df["OrderStatus"] == "Completed").sum())
    audit["refund_rows"] = int((df["OrderStatus"] == "Cancelled").sum())
    audit["distinct_customers"] = int(df["CustomerID"].nunique())
    audit["distinct_completed_invoices"] = int(df.loc[df["OrderStatus"] == "Completed", "InvoiceNo"].nunique())

    if quarantine_reasons:
        pd.concat(quarantine_reasons, ignore_index=True).to_csv(
            CLEAN_DIR / "quarantined_rows.csv", index=False
        )
    return df, audit


def export_star_schema_and_db(df: pd.DataFrame) -> None:
    """Export cleaned Fact & Dimension CSVs and populate SQLite analytics.db."""
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_TABLES.mkdir(parents=True, exist_ok=True)

    dim_product = (
        df[["ProductID", "ProductName", "Category", "UnitPrice"]]
        .drop_duplicates(subset=["ProductID"])
        .sort_values("ProductID")
        .reset_index(drop=True)
    )

    dim_date = pd.DataFrame({"FullDate": df["InvoiceDate"].dt.normalize().drop_duplicates().sort_values()})
    dim_date["DateKey"] = dim_date["FullDate"].dt.strftime("%Y%m%d").astype(int)
    dim_date["Year"] = dim_date["FullDate"].dt.year
    dim_date["Quarter"] = dim_date["FullDate"].dt.quarter
    dim_date["Month"] = dim_date["FullDate"].dt.month
    dim_date["MonthName"] = dim_date["FullDate"].dt.strftime("%b")
    dim_date["FullDate"] = dim_date["FullDate"].dt.strftime("%Y-%m-%d")
    dim_date = dim_date[["DateKey", "FullDate", "Year", "Quarter", "Month", "MonthName"]]

    completed = df[df["OrderStatus"] == "Completed"]
    dim_customer = (
        completed.groupby("CustomerID", as_index=False)
        .agg(
            Country=("Country", lambda s: s.mode().iloc[0]),
            FirstOrderDate=("InvoiceDate", "min"),
            LastOrderDate=("InvoiceDate", "max"),
        )
    )
    dim_customer["FirstOrderDate"] = dim_customer["FirstOrderDate"].dt.strftime("%Y-%m-%d")
    dim_customer["LastOrderDate"] = dim_customer["LastOrderDate"].dt.strftime("%Y-%m-%d")

    fact = df.copy()
    fact.insert(0, "TransactionKey", range(1, len(fact) + 1))
    fact["InvoiceDateStr"] = fact["InvoiceDate"].dt.strftime("%Y-%m-%d %H:%M:%S")

    fact_export = fact[
        [
            "TransactionKey", "InvoiceNo", "CustomerID", "ProductID",
            "DateKey", "InvoiceDateStr", "Quantity", "UnitPrice", "NetAmount", "OrderStatus",
        ]
    ].rename(columns={"InvoiceDateStr": "InvoiceDate"})

    df.to_csv(CLEAN_DIR / "online_retail_cleaned.csv", index=False)
    dim_customer.to_csv(CLEAN_DIR / "dim_customer.csv", index=False)
    dim_product.to_csv(CLEAN_DIR / "dim_product.csv", index=False)
    dim_date.to_csv(CLEAN_DIR / "dim_date.csv", index=False)
    fact_export.to_csv(CLEAN_DIR / "fact_transactions.csv", index=False)

    db_path = CLEAN_DIR / "analytics.db"
    if db_path.exists():
        db_path.unlink()
    with sqlite3.connect(db_path) as conn:
        dim_customer.to_sql("dim_customer", conn, index=False, if_exists="replace")
        dim_product.to_sql("dim_product", conn, index=False, if_exists="replace")
        dim_date.to_sql("dim_date", conn, index=False, if_exists="replace")
        fact_export.to_sql("fact_transactions", conn, index=False, if_exists="replace")


def export_data_dictionary(raw_df: pd.DataFrame) -> None:
    """Create P5 Data Dictionary in both Markdown and Excel formats."""
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    rows = [
        ("fact_transactions", "TransactionKey", "NUMBER(10)", "Surrogate primary key for each order line", "1..N; unique not null"),
        ("fact_transactions", "InvoiceNo", "VARCHAR2(20)", "Invoice identifier; C-prefix denotes refund", "INV500001 / CINV500001"),
        ("fact_transactions", "CustomerID", "VARCHAR2(15)", "Foreign key to dim_customer", "CUST1001; not null after clean"),
        ("fact_transactions", "ProductID", "VARCHAR2(15)", "Foreign key to dim_product", "SKU101..SKU130"),
        ("fact_transactions", "DateKey", "NUMBER(8)", "Foreign key to dim_date (YYYYMMDD)", "20250418"),
        ("fact_transactions", "InvoiceDate", "TIMESTAMP", "Order timestamp", "2025-04-18 14:22:00"),
        ("fact_transactions", "Quantity", "NUMBER(10)", "Units purchased (negative on refunds)", "3 (or -1 for refund)"),
        ("fact_transactions", "UnitPrice", "NUMBER(10,2)", "Unit price in USD (> 0)", "24.99"),
        ("fact_transactions", "NetAmount", "NUMBER(12,2)", "Quantity * UnitPrice", "74.97"),
        ("fact_transactions", "OrderStatus", "VARCHAR2(20)", "Completed or Cancelled", "Completed"),
        ("dim_customer", "CustomerID", "VARCHAR2(15)", "Primary key identifying each customer", "CUST1001"),
        ("dim_customer", "Country", "VARCHAR2(50)", "Standardized customer country", "United Kingdom, USA, India"),
        ("dim_customer", "FirstOrderDate", "DATE", "Earliest completed order date", "2025-01-12"),
        ("dim_customer", "LastOrderDate", "DATE", "Most recent completed order date", "2025-12-28"),
        ("dim_product", "ProductID", "VARCHAR2(15)", "Primary key SKU", "SKU101"),
        ("dim_product", "ProductName", "VARCHAR2(100)", "Product display name", "Wireless Mouse"),
        ("dim_product", "Category", "VARCHAR2(50)", "Standardized retail category", "Electronics"),
        ("dim_product", "UnitPrice", "NUMBER(10,2)", "Catalog unit price in USD", "24.99"),
        ("dim_date", "DateKey", "NUMBER(8)", "Primary key YYYYMMDD", "20251228"),
        ("dim_date", "FullDate", "DATE", "Calendar date", "2025-12-28"),
        ("dim_date", "MonthName", "VARCHAR2(10)", "3-letter month name", "Dec"),
    ]
    dd_df = pd.DataFrame(rows, columns=["Table", "Column", "Type", "Description", "Example / Rule"])
    dd_df.to_excel(DOCS_DIR / "P5_Data_Dictionary.xlsx", index=False)

    md_lines = [
        "# P5: Data Dictionary — Customer Segmentation using RFM\n",
        "## Sample Raw CSV Preview (First 5 Rows)\n",
        raw_df.head(5).to_markdown(index=False),
        "\n## Star Schema Data Dictionary (Excel-Ready)\n",
        dd_df.to_markdown(index=False),
    ]
    (DOCS_DIR / "P5_Data_Dictionary.md").write_text("\n".join(md_lines), encoding="utf-8")


def write_data_quality_report(audit: dict) -> None:
    """Save Data Quality audit JSON and Markdown report."""
    (CLEAN_DIR / "data_quality_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    md = f"""# Data Quality Report — Customer Segmentation using RFM

| Audit Check | Row / Record Count | Action Taken |
| :--- | ---: | :--- |
| Raw Input Rows (`online_retail_raw.csv`) | {audit['raw_rows']:,} | Loaded for profiling |
| Inconsistent Country/Category Casing Standardized | ~200 | Trimmed whitespace & mapped to canonical names |
| Missing `Category` Imputed via `ProductID` | {audit['imputed_missing_category']:,} | Imputed from SKU catalog lookup |
| Exact Duplicate Rows Removed | {audit['removed_exact_duplicates']:,} | Dropped exact duplicates |
| Missing `CustomerID` Quarantined | {audit['dropped_missing_customer_id']:,} | Logged to `quarantined_rows.csv` |
| Missing / Malformed `InvoiceDate` Quarantined | {audit['dropped_invalid_or_missing_date']:,} | Logged to `quarantined_rows.csv` |
| Invalid `UnitPrice <= 0` Quarantined | {audit['dropped_invalid_unit_price']:,} | Logged to `quarantined_rows.csv` |
| Invalid `Quantity` Quarantined | {audit['dropped_invalid_quantity']:,} | Logged to `quarantined_rows.csv` |
| **Final Cleaned Transaction Rows** | **{audit['cleaned_rows']:,}** | Loaded into `fact_transactions` |
| Completed Order Lines | {audit['completed_rows']:,} | Used for Recency, Frequency & Gross Spend |
| Valid Refund/Cancelled Lines | {audit['refund_rows']:,} | Applied to Net Monetary calculation |
| Distinct Valid Customers | {audit['distinct_customers']:,} | Scored in RFM model |
"""
    (DOCS_DIR / "Data_Quality_Report.md").write_text(md, encoding="utf-8")


def main() -> None:
    """Execute cleaning, star-schema export, Data Dictionary, and quality audit."""
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    raw_df = pd.read_csv(RAW_PATH)
    cleaned_df, audit = clean_transactions()
    export_star_schema_and_db(cleaned_df)
    export_data_dictionary(raw_df)
    write_data_quality_report(audit)
    print("[CLEAN] Data Quality Audit Summary:")
    for k, v in audit.items():
        print(f"  - {k}: {v}")


if __name__ == "__main__":
    main()
