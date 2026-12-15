# P2: Project Synopsis — Product Returns and Refund Analysis

## 1. Problem
Product returns reduce retail profit margins, but separate order and return logs make it hard to track true return rates, top return reasons, partial/repeated returns, and unlinked orphan returns. The business needs a reconciled Python and SQL pipeline to measure product/category return KPIs accurately.

## 2. Objectives
- Clean separate `orders` and `returns` tables and standardize return reasons and categories.
- Detect and report orphan returns (returns with no matching order), partial returns, and repeated returns.
- Compute product and category return rates and Top 5 return reasons in Python and Oracle SQL, verified against a manual check of 5 products.
- Build an interactive return KPI dashboard for operations and merchandising teams.

## 3. Scope
**In Scope:**
- Synthetic e-commerce `orders_raw.csv` (~4,500 order lines) and `returns_raw.csv` (~850 return records) generated with fixed seed `SEED = 42`.
- Edge cases: orphan returns, partial returns, repeated returns on the same order, duplicates, missing IDs, and inconsistent text.
- Python data merge, Oracle SQL DDL/load/queries/views, Excel summary workbook, and Streamlit KPI dashboard.

**Out of Scope:**
- Reverse-logistics courier tracking APIs or warehouse restocking barcode scanners.
- Live payment gateway refund webhook automation.

## 4. Data Source
- **Synthetic Orders (`data/raw/orders_raw.csv`)** and **Synthetic Returns (`data/raw/returns_raw.csv`)** generated deterministically with `SEED = 42`.

## 5. Tools
- **Python 3.12** (`pandas`, `numpy`, `matplotlib`, `seaborn`, `openpyxl`) for data generation, cleaning, merging, manual validation, and charting.
- **Oracle SQL** (`DDL`, `LOAD`, return-rate queries, orphan detection, reporting views) verified locally via `sqlite3`.
- **Excel** (Data Dictionary & Excel workbook) and **Streamlit** (interactive return KPI dashboard).

## 6. Deliverables
1. Problem statement, KPI definitions, Synopsis, SRS, Dataset Design, and Data Dictionary.
2. Star Schema / ER diagram (`Fact_Orders`, `Fact_Returns`, `Fact_Orphan_Returns`, `Dim_Product`, `Dim_Date`).
3. Fixed-seed raw generator, Python cleaning/merge/validation scripts, and 5-product manual audit table.
4. Oracle SQL scripts (`DDL`, `load`, return-rate queries, views), Data Quality Report, and Insights Summary.
5. Interactive Streamlit dashboard, Excel workbook, README, GitHub repository, DOC/PDF report, and demo video.

## 7. 6-Week Plan
| Week | Phase | Key Activities | Milestone / Output |
| :--- | :--- | :--- | :--- |
| **Week 1** | Define & Design | Finalize problem statement, KPIs, Synopsis, SRS, and Star Schema | P1–P3 docs & Star Schema diagram |
| **Week 2** | Data & Dictionary | Generate `orders_raw` & `returns_raw` with quality issues & edge cases | `data/raw/*.csv` & P5 Data Dictionary |
| **Week 3** | Cleaning & Merge | Clean text/nulls/dups; merge orders & returns; isolate orphan returns | Cleaned CSVs & Orphan Return Report |
| **Week 4** | SQL & Validation | Write Oracle SQL return-rate queries; verify 5 products manually | SQL = Python = 5-Product Hand Check |
| **Week 5** | Dashboard & Visuals | Build Streamlit return KPI dashboard & export charts/Excel tables | Live app & Top 5 reason visuals |
| **Week 6** | Testing & Submission | Final checks, Insights Summary, DOC/PDF report, demo video, GitHub push | Complete GitHub repo & submission files |

## 8. Expected Outcome
An auditable returns analytics system that prevents orphan returns from corrupting product return rates, highlights the Top 5 return reasons, and achieves 100% agreement across SQL, Python, and manual verification.
