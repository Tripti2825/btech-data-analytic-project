# Data Quality Report — Customer Segmentation using RFM

| Audit Check | Row / Record Count | Action Taken |
| :--- | ---: | :--- |
| Raw Input Rows (`online_retail_raw.csv`) | 7,242 | Loaded for profiling |
| Inconsistent Country/Category Casing Standardized | ~200 | Trimmed whitespace & mapped to canonical names |
| Missing `Category` Imputed via `ProductID` | 35 | Imputed from SKU catalog lookup |
| Exact Duplicate Rows Removed | 108 | Dropped exact duplicates |
| Missing `CustomerID` Quarantined | 90 | Logged to `quarantined_rows.csv` |
| Missing / Malformed `InvoiceDate` Quarantined | 40 | Logged to `quarantined_rows.csv` |
| Invalid `UnitPrice <= 0` Quarantined | 30 | Logged to `quarantined_rows.csv` |
| Invalid `Quantity` Quarantined | 25 | Logged to `quarantined_rows.csv` |
| **Final Cleaned Transaction Rows** | **6,949** | Loaded into `fact_transactions` |
| Completed Order Lines | 6,825 | Used for Recency, Frequency & Gross Spend |
| Valid Refund/Cancelled Lines | 124 | Applied to Net Monetary calculation |
| Distinct Valid Customers | 599 | Scored in RFM model |
