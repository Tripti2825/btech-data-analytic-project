# P2: Project Synopsis — Market Basket Analysis

## 1. Problem
E-commerce and grocery retailers miss cross-sell revenue when product bundles and checkout recommendations are not backed by co-purchase evidence. Raw point-of-sale basket logs also contain duplicate item scans, single-item baskets, and rare SKUs that distort simple frequency counts.

## 2. Objectives
- Clean raw retail basket lines and eliminate duplicate lines within the same basket.
- Compute item-pair counts using Oracle SQL self-joins and Python combinations, proving 100% parity.
- Report the Top 10 item pairs with Support, Confidence, and Lift while handling rare items and single-item baskets.
- Visualize the pair matrix and bundle recommendations in an interactive dashboard.

## 3. Scope
**In Scope:**
- Synthetic grocery & retail basket dataset (~6,000 raw lines across ~2,100 baskets and 28 SKUs).
- Edge cases: single-item baskets, rare items, duplicate basket lines, missing/invalid fields, and mixed text casing.
- Python association rule mining, Oracle SQL DDL/load/self-join/views, Excel summary workbook, and Streamlit pair-matrix dashboard.

**Out of Scope:**
- Real-time collaborative filtering neural models or user session clickstream tracking.
- Dynamic automated price changes in live ERP/POS databases.

## 4. Data Source
- **Synthetic Retail Basket Transactions (`data/raw/retail_baskets_raw.csv`)** generated deterministically with `SEED = 42` (`BasketID`, `TransactionDate`, `CustomerID`, `ProductID`, `ProductName`, `Category`, `Quantity`, `UnitPrice`, `StoreChannel`).

## 5. Tools
- **Python 3.12** (`pandas`, `numpy`, `matplotlib`, `seaborn`, `openpyxl`) for cleaning, pair mining, support/confidence/lift calculation, and charting.
- **Oracle SQL** (`DDL`, `LOAD`, self-join item-pair queries, reporting views) verified locally via `sqlite3`.
- **Excel** (Data Dictionary & Excel workbook) and **Streamlit** (interactive Pair Matrix dashboard).

## 6. Deliverables
1. Problem statement, KPI definitions, Synopsis, SRS, Dataset Design, and Data Dictionary.
2. Star Schema / ER diagram (`Fact_Basket_Lines`, `Dim_Basket`, `Dim_Product`, `Dim_Date`).
3. Fixed-seed raw generator, Python cleaning & rule-mining scripts, and SQL-vs-Python parity validator.
4. Oracle SQL scripts (`DDL`, `load`, self-join queries, views), Data Quality Report, and Insights Summary.
5. Interactive Streamlit dashboard, Excel workbook, README, GitHub repository, DOC/PDF report, and demo video.

## 7. 6-Week Plan
| Week | Phase | Key Activities | Milestone / Output |
| :--- | :--- | :--- | :--- |
| **Week 1** | Define & Design | Finalize problem statement, KPIs, Synopsis, SRS, and Star Schema | P1–P3 docs & Star Schema diagram |
| **Week 2** | Data & Dictionary | Generate synthetic basket dataset with injected quality issues & edge cases | `data/raw/*.csv` & P5 Data Dictionary |
| **Week 3** | Cleaning & Deduplication | Clean nulls/invalids and deduplicate repeated SKUs within baskets | Cleaned CSVs & Data Quality Report |
| **Week 4** | Association Mining & SQL | Implement Python Support/Confidence/Lift & SQL self-join pair counts | Top 10 pairs & 100% SQL=Python proof |
| **Week 5** | Dashboard & Matrix | Build Streamlit pair-matrix dashboard & export charts/Excel tables | Live app & heatmap visuals |
| **Week 6** | Testing & Submission | Final checks, Insights Summary, DOC/PDF report, demo video, GitHub push | Complete GitHub repo & submission files |

## 8. Expected Outcome
A fully audited Market Basket Analysis solution that identifies high-lift product bundles, proves exact agreement between SQL self-joins and Python pair counts, and guides store merchandising.
