# P4: Dataset Design — Customer Segmentation using RFM

## Dataset Strategy
We design and generate a realistic synthetic **Online Retail Transactions** dataset (`data/raw/online_retail_raw.csv`) using a fixed seed (`SEED = 42`) via `scripts/01_generate_raw_data.py`.

---

## Tables, Columns, Types, and Row Counts

### 1. Raw Table: `online_retail_raw.csv` (~5,250 raw rows)
| Column | Data Type | Description |
| :--- | :--- | :--- |
| `InvoiceNo` | `VARCHAR2(20)` | Order or refund invoice identifier (refunds prefixed with `C` or marked `Cancelled`) |
| `CustomerID` | `VARCHAR2(15)` | Unique customer identifier (e.g., `CUST1001`) |
| `InvoiceDate` | `VARCHAR2(30)` | Order timestamp (mixed formats injected in raw data) |
| `ProductID` | `VARCHAR2(15)` | Product SKU (`SKU101`–`SKU130`) |
| `ProductName` | `VARCHAR2(100)` | Product description |
| `Category` | `VARCHAR2(50)` | Retail category (`Electronics`, `Home & Kitchen`, `Fashion`, `Beauty`, `Sports`) |
| `Country` | `VARCHAR2(50)` | Customer country |
| `Quantity` | `NUMBER(10)` | Units purchased (negative for refunds; invalid `0` or `9999` outliers injected) |
| `UnitPrice` | `NUMBER(10,2)` | Price per unit in USD |
| `OrderStatus` | `VARCHAR2(20)` | `Completed` or `Cancelled` |

### 2. Star Schema Target Tables (Cleaned)
- `Dim_Customer`: ~580–600 valid distinct customers
- `Dim_Product`: 30 distinct products across 5 categories
- `Dim_Date`: ~365 calendar days (2025-01-01 to 2025-12-31)
- `Fact_Transactions`: ~4,800+ cleaned transaction lines (completed + valid linked refunds)

---

## Injected Data-Quality Problems & Edge Cases
1. **Exact Duplicate Rows (~120 rows):** Identical invoice-line records appended to simulate double-logging.
2. **Missing Values (~150 rows):** Null `CustomerID` (~90 rows), null `Category` (~35 rows), null `InvoiceDate` (~25 rows).
3. **Invalid Values (~70 rows):** `UnitPrice <= 0` (e.g., `0.00` or `-15.50`), `Quantity = 0` on completed orders, and malformed dates (`"INVALID_DATE"`).
4. **Inconsistent Text (~200 rows):** Mixed casing and leading/trailing spaces in `Country` (`"  united kingdom "`, `"USA"`, `"usa"`, `"India"`, `"INDIA"`) and `Category` (`"electronics"`, `"  FASHION "`).
5. **Topic-Specific Edge Cases:**
   - **Single-order customers (`F = 1`):** ~25% of customers intentionally placed only 1 order so quantile tie-breaking is tested.
   - **Refunds:** ~5% of orders have matching `Cancelled`/refund lines with negative quantities reducing Monetary value.
   - **Score Ties:** Multiple customers share identical `Recency` or `Frequency = 1` values, testing deterministic ranking/tie handling and guaranteeing **zero empty segments**.
