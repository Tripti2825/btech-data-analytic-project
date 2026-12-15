"""Clean orders & returns, isolate orphan returns, export Data Dictionary & SQLite DB."""

from pathlib import Path
import json
import sqlite3
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
CLEAN_DIR = PROJECT_ROOT / "data" / "cleaned"
DOCS_DIR = PROJECT_ROOT / "docs"

CANONICAL_CATEGORIES = {
    "apparel": "Apparel",
    "footwear": "Footwear",
    "electronics": "Electronics",
    "home decor": "Home Decor",
}

CANONICAL_REASONS = {
    "size / fit issue": "Size / Fit Issue",
    "defective / damaged": "Defective / Damaged",
    "not as described": "Not as Described",
    "changed mind": "Changed Mind",
    "wrong item sent": "Wrong Item Sent",
    "late delivery": "Late Delivery",
}


def clean_orders_and_returns() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    """Clean orders & returns, separate orphan returns, and log quality audit."""
    orders_raw = pd.read_csv(RAW_DIR / "orders_raw.csv")
    returns_raw = pd.read_csv(RAW_DIR / "returns_raw.csv")
    audit = {
        "orders_raw_rows": int(len(orders_raw)),
        "returns_raw_rows": int(len(returns_raw)),
    }

    # Clean orders
    o = orders_raw.copy()
    for col in ["OrderLineID", "OrderID", "CustomerID", "ProductID", "ProductName"]:
        o[col] = o[col].where(o[col].isna(), o[col].astype(str).str.strip())
    o["Category"] = o["Category"].where(
        o["Category"].isna(), o["Category"].astype(str).str.strip().str.lower().map(CANONICAL_CATEGORIES)
    )
    cat_lookup = o.dropna(subset=["ProductID", "Category"]).groupby("ProductID")["Category"].agg(lambda s: s.mode().iloc[0]).to_dict()
    miss_cat = int(o["Category"].isna().sum())
    o["Category"] = o["Category"].fillna(o["ProductID"].map(cat_lookup))
    audit["orders_imputed_category"] = miss_cat - int(o["Category"].isna().sum())

    before_o_dup = len(o)
    o = o.drop_duplicates().reset_index(drop=True)
    audit["orders_removed_exact_duplicates"] = int(before_o_dup - len(o))

    o_bad_mask = (
        o["OrderID"].isna() | (o["OrderID"] == "")
        | o["SoldQty"].isna() | (o["SoldQty"] <= 0)
        | o["UnitPrice"].isna() | (o["UnitPrice"] <= 0)
    )
    audit["orders_dropped_invalid_or_missing"] = int(o_bad_mask.sum())
    o = o[~o_bad_mask].copy()
    o["OrderDate"] = pd.to_datetime(o["OrderDate"], errors="coerce")
    o = o.dropna(subset=["OrderDate"]).copy()
    o["GrossRevenue"] = (o["SoldQty"] * o["UnitPrice"]).round(2)
    o["DateKey"] = o["OrderDate"].dt.strftime("%Y%m%d").astype(int)
    audit["orders_cleaned_rows"] = int(len(o))

    # Clean returns
    r = returns_raw.copy()
    for col in ["ReturnID", "OrderID", "ProductID"]:
        r[col] = r[col].where(r[col].isna(), r[col].astype(str).str.strip())
    r["ReturnReason"] = r["ReturnReason"].where(
        r["ReturnReason"].isna(), r["ReturnReason"].astype(str).str.strip().str.lower().map(CANONICAL_REASONS)
    )
    r["ReturnReason"] = r["ReturnReason"].fillna("Unspecified")

    before_r_dup = len(r)
    r = r.drop_duplicates().reset_index(drop=True)
    audit["returns_removed_exact_duplicates"] = int(before_r_dup - len(r))

    r_bad_mask = (
        r["OrderID"].isna() | (r["OrderID"] == "")
        | r["ProductID"].isna() | (r["ProductID"] == "")
        | r["ReturnQty"].isna() | (r["ReturnQty"] <= 0)
    )
    audit["returns_dropped_invalid_or_missing"] = int(r_bad_mask.sum())
    r = r[~r_bad_mask].copy()
    r["ReturnDate"] = pd.to_datetime(r["ReturnDate"], errors="coerce")
    r = r.dropna(subset=["ReturnDate"]).copy()
    r["DateKey"] = r["ReturnDate"].dt.strftime("%Y%m%d").astype(int)

    # Identify Orphan Returns (no matching (OrderID, ProductID) in cleaned orders)
    valid_order_keys = o[["OrderID", "ProductID", "SoldQty", "Category", "ProductName"]].drop_duplicates()
    merged = r.merge(valid_order_keys, on=["OrderID", "ProductID"], how="left", indicator=True)

    orphan_df = merged[merged["_merge"] == "left_only"].drop(columns=["_merge", "SoldQty", "Category", "ProductName"]).copy()
    orphan_df["OrphanReason"] = orphan_df["OrderID"].apply(
        lambda oid: "OrderID Not Found" if oid not in set(o["OrderID"]) else "ProductID Not in Order"
    )
    valid_returns = merged[merged["_merge"] == "both"].drop(columns=["_merge"]).copy()

    # Classify Partial vs Full vs Repeated returns
    ret_counts = valid_returns.groupby(["OrderID", "ProductID"])["ReturnID"].transform("count")
    valid_returns["ReturnType"] = [
        "Repeated Return" if cnt >= 2 else ("Partial Return" if rq < sq else "Full Return")
        for cnt, rq, sq in zip(ret_counts, valid_returns["ReturnQty"], valid_returns["SoldQty"])
    ]

    audit["valid_matched_returns"] = int(len(valid_returns))
    audit["orphan_return_rows"] = int(len(orphan_df))
    audit["orphan_refund_exposure"] = round(float(orphan_df["RefundAmount"].sum()), 2)
    audit["partial_return_rows"] = int((valid_returns["ReturnType"] == "Partial Return").sum())
    audit["repeated_return_rows"] = int((valid_returns["ReturnType"] == "Repeated Return").sum())

    return o, valid_returns, orphan_df, audit


def export_star_schema_and_db(orders_df: pd.DataFrame, returns_df: pd.DataFrame, orphan_df: pd.DataFrame) -> None:
    """Export cleaned tables and build SQLite verification database."""
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    dim_product = (
        orders_df[["ProductID", "ProductName", "Category", "UnitPrice"]]
        .drop_duplicates(subset=["ProductID"])
        .sort_values("ProductID")
        .reset_index(drop=True)
    )
    all_dates = pd.concat([orders_df["OrderDate"], returns_df["ReturnDate"]]).dt.normalize().drop_duplicates().sort_values()
    dim_date = pd.DataFrame({"FullDate": all_dates})
    dim_date["DateKey"] = dim_date["FullDate"].dt.strftime("%Y%m%d").astype(int)
    dim_date["Year"] = dim_date["FullDate"].dt.year
    dim_date["Quarter"] = dim_date["FullDate"].dt.quarter
    dim_date["Month"] = dim_date["FullDate"].dt.month
    dim_date["MonthName"] = dim_date["FullDate"].dt.strftime("%b")
    dim_date["FullDate"] = dim_date["FullDate"].dt.strftime("%Y-%m-%d")

    fact_orders = orders_df[["OrderLineID", "OrderID", "CustomerID", "ProductID", "DateKey", "SoldQty", "UnitPrice", "GrossRevenue"]].copy()
    fact_returns = returns_df[["ReturnID", "OrderID", "ProductID", "DateKey", "ReturnQty", "RefundAmount", "ReturnReason", "ReturnType"]].copy()
    orphan_out = orphan_df.copy()
    orphan_out["ReturnDate"] = orphan_out["ReturnDate"].dt.strftime("%Y-%m-%d")

    dim_product.to_csv(CLEAN_DIR / "dim_product.csv", index=False)
    dim_date.to_csv(CLEAN_DIR / "dim_date.csv", index=False)
    fact_orders.to_csv(CLEAN_DIR / "fact_orders.csv", index=False)
    fact_returns.to_csv(CLEAN_DIR / "fact_returns.csv", index=False)
    orphan_out.to_csv(CLEAN_DIR / "orphan_returns.csv", index=False)

    db_path = CLEAN_DIR / "analytics.db"
    if db_path.exists():
        db_path.unlink()
    with sqlite3.connect(db_path) as conn:
        dim_product.to_sql("dim_product", conn, index=False, if_exists="replace")
        dim_date.to_sql("dim_date", conn, index=False, if_exists="replace")
        fact_orders.to_sql("fact_orders", conn, index=False, if_exists="replace")
        fact_returns.to_sql("fact_returns", conn, index=False, if_exists="replace")
        orphan_out.to_sql("fact_orphan_returns", conn, index=False, if_exists="replace")


def export_data_dictionary(orders_raw: pd.DataFrame, returns_raw: pd.DataFrame) -> None:
    """Create P5 Data Dictionary in Markdown and Excel formats."""
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    rows = [
        ("fact_orders", "OrderLineID", "VARCHAR2(20)", "Primary key for order line", "OL00001"),
        ("fact_orders", "OrderID", "VARCHAR2(20)", "Order identifier", "ORD70001"),
        ("fact_orders", "CustomerID", "VARCHAR2(15)", "Customer identifier", "CUST5001"),
        ("fact_orders", "ProductID", "VARCHAR2(15)", "FK to dim_product", "SKU301"),
        ("fact_orders", "SoldQty", "NUMBER(10)", "Positive units sold", "3"),
        ("fact_orders", "GrossRevenue", "NUMBER(12,2)", "SoldQty * UnitPrice", "162.00"),
        ("fact_returns", "ReturnID", "VARCHAR2(20)", "Primary key for matched return", "RET90001"),
        ("fact_returns", "OrderID", "VARCHAR2(20)", "Matched OrderID", "ORD70001"),
        ("fact_returns", "ProductID", "VARCHAR2(15)", "FK to dim_product", "SKU301"),
        ("fact_returns", "ReturnQty", "NUMBER(10)", "Positive returned units", "1"),
        ("fact_returns", "RefundAmount", "NUMBER(12,2)", "Refund issued in USD", "54.00"),
        ("fact_returns", "ReturnReason", "VARCHAR2(60)", "Standardized return reason", "Size / Fit Issue"),
        ("fact_returns", "ReturnType", "VARCHAR2(25)", "Full / Partial / Repeated Return", "Partial Return"),
        ("fact_orphan_returns", "OrphanReason", "VARCHAR2(40)", "Why return failed order match", "OrderID Not Found"),
        ("dim_product", "ProductID", "VARCHAR2(15)", "Primary key SKU", "SKU301"),
        ("dim_product", "Category", "VARCHAR2(50)", "Standardized category", "Apparel"),
    ]
    dd_df = pd.DataFrame(rows, columns=["Table", "Column", "Type", "Description", "Example / Rule"])
    dd_df.to_excel(DOCS_DIR / "P5_Data_Dictionary.xlsx", index=False)
    md = "\n".join([
        "# P5: Data Dictionary — Product Returns & Refund Analysis\n",
        "## Sample `orders_raw.csv` (First 5 Rows)\n",
        orders_raw.head(5).to_markdown(index=False),
        "\n## Sample `returns_raw.csv` (First 5 Rows)\n",
        returns_raw.head(5).to_markdown(index=False),
        "\n## Star Schema Data Dictionary\n",
        dd_df.to_markdown(index=False),
    ])
    (DOCS_DIR / "P5_Data_Dictionary.md").write_text(md, encoding="utf-8")


def write_data_quality_report(audit: dict) -> None:
    """Save Data Quality audit JSON and Markdown report."""
    (CLEAN_DIR / "data_quality_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    md = f"""# Data Quality Report — Product Returns & Refund Analysis

| Audit Check | Row Count / Value | Action Taken |
| :--- | ---: | :--- |
| Raw Orders Rows (`orders_raw.csv`) | {audit['orders_raw_rows']:,} | Profiled |
| Orders Imputed Missing Category | {audit['orders_imputed_category']:,} | Imputed from SKU catalog |
| Orders Exact Duplicates Removed | {audit['orders_removed_exact_duplicates']:,} | Deduplicated |
| Orders Invalid/Missing Dropped | {audit['orders_dropped_invalid_or_missing']:,} | Dropped null IDs or <=0 qty/price |
| **Cleaned Orders Rows** | **{audit['orders_cleaned_rows']:,}** | Loaded to `fact_orders` |
| Raw Returns Rows (`returns_raw.csv`) | {audit['returns_raw_rows']:,} | Profiled |
| Returns Exact Duplicates Removed | {audit['returns_removed_exact_duplicates']:,} | Deduplicated |
| Returns Invalid/Missing Dropped | {audit['returns_dropped_invalid_or_missing']:,} | Dropped null IDs or <=0 qty |
| **Valid Matched Return Rows** | **{audit['valid_matched_returns']:,}** | Loaded to `fact_returns` |
| **Orphan Return Rows Isolated** | **{audit['orphan_return_rows']:,}** | Reported in `orphan_returns.csv` (${audit['orphan_refund_exposure']:,.2f}) |
| Partial Return Rows | {audit['partial_return_rows']:,} | Tagged `Partial Return` |
| Repeated Return Rows | {audit['repeated_return_rows']:,} | Tagged `Repeated Return` |
"""
    (DOCS_DIR / "Data_Quality_Report.md").write_text(md, encoding="utf-8")


def main() -> None:
    """Run cleaning, orphan isolation, Star Schema export, and quality audit."""
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    orders_raw = pd.read_csv(RAW_DIR / "orders_raw.csv")
    returns_raw = pd.read_csv(RAW_DIR / "returns_raw.csv")
    o, valid_r, orphan_r, audit = clean_orders_and_returns()
    export_star_schema_and_db(o, valid_r, orphan_r)
    export_data_dictionary(orders_raw, returns_raw)
    write_data_quality_report(audit)
    print("[CLEAN] Product Returns Data Quality Summary:")
    for k, v in audit.items():
        print(f"  - {k}: {v}")


if __name__ == "__main__":
    main()
