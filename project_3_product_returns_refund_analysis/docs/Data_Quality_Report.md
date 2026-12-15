# Data Quality Report — Product Returns & Refund Analysis

| Audit Check | Row Count / Value | Action Taken |
| :--- | ---: | :--- |
| Raw Orders Rows (`orders_raw.csv`) | 4,449 | Profiled |
| Orders Imputed Missing Category | 15 | Imputed from SKU catalog |
| Orders Exact Duplicates Removed | 78 | Deduplicated |
| Orders Invalid/Missing Dropped | 50 | Dropped null IDs or <=0 qty/price |
| **Cleaned Orders Rows** | **4,321** | Loaded to `fact_orders` |
| Raw Returns Rows (`returns_raw.csv`) | 877 | Profiled |
| Returns Exact Duplicates Removed | 32 | Deduplicated |
| Returns Invalid/Missing Dropped | 30 | Dropped null IDs or <=0 qty |
| **Valid Matched Return Rows** | **756** | Loaded to `fact_returns` |
| **Orphan Return Rows Isolated** | **59** | Reported in `orphan_returns.csv` ($6,730.00) |
| Partial Return Rows | 214 | Tagged `Partial Return` |
| Repeated Return Rows | 176 | Tagged `Repeated Return` |
