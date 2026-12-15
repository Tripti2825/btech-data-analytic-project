# P3: Software Requirements Specification (SRS) — Product Returns and Refund Analysis

## 1. Introduction
### 1.1 Purpose
This SRS specifies the requirements for the **Product Returns and Refund Analysis** pipeline, reconciling e-commerce orders and returns across Python, Oracle SQL, and an interactive KPI dashboard.

### 1.2 Intended Audience
E-commerce operations managers, quality assurance leads, data analysts, and academic reviewers.

---

## 2. Overall Description
### 2.1 User Classes
- **Operations & QA Analyst:** Reviews Top 5 return reasons, product/category return rates, and orphan return exceptions.
- **Data Engineer:** Audits Python-to-SQL reconciliation and the 5-product manual verification check.

### 2.2 Assumptions
- Valid return rate for a product is computed strictly over **matched valid returns** (`ReturnQty <= SoldQty` aggregated across partial/repeated returns for the same order-item).
- Orphan returns (no matching `(OrderID, ProductID)` in cleaned orders) must be reported in a dedicated table rather than silently dropped or mixed into product return rates.

### 2.3 Constraints
- Reproducible execution with fixed seed `SEED = 42`.
- All SQL queries documented in Oracle SQL syntax and verified via executable `sqlite3` mirror.

---

## 3. Functional Requirements
| ID | Requirement | Priority |
| :--- | :--- | :--- |
| **FR1** | Generate raw `orders_raw.csv` and `returns_raw.csv` (`SEED = 42`) with duplicates, missing values, invalid amounts, inconsistent reason/category casing, partial returns, repeated returns, and orphan returns. | High |
| **FR2** | Clean and standardize both tables, deduplicate exact duplicates, and log all exclusions in a Data Quality Report. | High |
| **FR3** | Merge cleaned orders and returns on `(OrderID, ProductID)` and isolate **orphan return rows** into `orphan_returns.csv` and `fact_orphan_returns`. | High |
| **FR4** | Aggregate partial and repeated returns properly per `(OrderID, ProductID)` and compute return rates per product and per category in Python and Oracle SQL. | High |
| **FR5** | Rank and report the **Top 5 return reasons** by return volume and refund amount. | High |
| **FR6** | Verify return rates for **5 sample products manually** (row-by-row calculation) and assert 100% match with SQL and Python. | High |
| **FR7** | Provide an interactive Streamlit dashboard with category/reason filters, KPI cards, orphan return audit tab, and downloadable summaries. | Medium |

---

## 4. Non-Functional Requirements
| ID | Category | Requirement | How Measured |
| :--- | :--- | :--- | :--- |
| **NFR1** | Reproducibility | Fixed seed guarantees identical raw tables, orphan counts, and return rates. | `SEED = 42` deterministic verification. |
| **NFR2** | Accuracy | Python return rates, SQL return rates, and 5-product manual calculations agree 100%. | Automated `assert` checks. |
| **NFR3** | Performance | Complete ETL, merge, SQL check, and chart generation runs rapidly. | Execution time `< 10 seconds`. |
| **NFR4** | Maintainability | Clean modular Python scripts + documented Oracle SQL DDL/queries/views. | Single-purpose modules with docstrings. |

---

## 5. Data Requirements
- `Dim_Product` (`product_id`, `product_name`, `category`, `unit_price`)
- `Dim_Date` (`date_key`, `full_date`, `year`, `quarter`, `month`, `month_name`)
- `Fact_Orders` (`order_line_key`, `order_id`, `customer_id`, `product_id`, `date_key`, `sold_qty`, `unit_price`, `gross_revenue`)
- `Fact_Returns` (`return_id`, `order_id`, `product_id`, `date_key`, `return_qty`, `refund_amount`, `return_reason`, `return_type`)
- `Fact_Orphan_Returns` (`return_id`, `order_id`, `product_id`, `return_date`, `return_qty`, `refund_amount`, `return_reason`, `orphan_reason`)

---

## 6. Acceptance Criteria
1. Return rate per **product** and per **category** is accurately computed and verified against SQL.
2. **Top 5 return reasons** are clearly ranked and visualized.
3. **Orphan return rows** (returns without matching orders), **partial returns**, and **repeated returns** are explicitly reported.
4. Manual verification of **5 products** matches SQL and Python calculations 100%.
