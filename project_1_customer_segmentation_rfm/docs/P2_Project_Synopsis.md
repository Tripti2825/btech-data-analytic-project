# P2: Project Synopsis — Customer Segmentation using RFM

## 1. Problem
Online retail businesses collect large volumes of order data, but treating every customer the same wastes marketing budget and misses early signs of churn. The company needs a clear, data-driven way to group customers by how recently they bought (Recency), how often they buy (Frequency), and how much they spend (Monetary).

## 2. Objectives
- Clean raw online retail transactions and document all data-quality issues (duplicates, missing values, refunds, inconsistent text).
- Calculate Recency, Frequency, and Monetary metrics and 1–5 RFM scores in both Python and Oracle SQL (`NTILE(5)`).
- Assign every valid customer to one of at least 4 clear, non-empty customer segments and hand-check 20 sample customers.
- Build an interactive dashboard showing segment sizes, revenue contribution, and actionable marketing recommendations.

## 3. Scope
**In Scope:**
- Synthetic online retail transaction dataset (~5,200 raw order lines across ~600 customers and 12 months).
- Handling refunds/cancellations, single-order customers, score ties, and missing/duplicate records.
- Python data cleaning and RFM scoring, Oracle SQL DDL/DML/queries/views, Excel summary workbook, and interactive Streamlit dashboard.

**Out of Scope:**
- Real-time streaming ingestion from live payment gateways.
- Automated email/SMS campaign execution or third-party CRM API integration.
- Personally Identifiable Information (PII) such as customer emails, phone numbers, or home addresses.

## 4. Data Source
- **Synthetic Online Retail Transactions (`data/raw/online_retail_raw.csv`)** generated deterministically with a fixed random seed (`SEED = 42`), modeled after standard e-commerce order-line schemas (`InvoiceNo`, `CustomerID`, `InvoiceDate`, `ProductID`, `ProductCategory`, `Quantity`, `UnitPrice`, `Country`, `OrderStatus`).

## 5. Tools
- **Python 3.12** (`pandas`, `numpy`, `matplotlib`, `seaborn`, `openpyxl`) for data generation, cleaning, RFM calculation, validation, and charting.
- **Oracle SQL** (`DDL`, `LOAD`, `NTILE(5)` queries, reporting views) verified via an executable SQL mirror (`sqlite3`).
- **Excel** (Data Dictionary & formatted summary workbook) and **Streamlit** (interactive dashboard with slicers and drill-down; Power BI `.pbix`-ready star schema exports).

## 6. Deliverables
1. Problem statement, KPI definitions, Synopsis, SRS, and Data Dictionary.
2. Star Schema / ER diagram (`Fact_Transactions`, `Dim_Customer`, `Dim_Product`, `Dim_Date`).
3. Fixed-seed raw data generator & Python cleaning/RFM pipeline.
4. Oracle SQL scripts (`DDL`, `load`, `queries`, `views`) + Data Quality Report.
5. Interactive Streamlit dashboard, Excel summary workbook, Insights Summary, README, GitHub repository, DOC/PDF report, and demo video.

## 7. 6-Week Plan
| Week | Phase | Key Activities | Milestone / Output |
| :--- | :--- | :--- | :--- |
| **Week 1** | Define & Design | Finalize problem statement, KPIs, Synopsis, SRS, and Star Schema | Approved P1–P3 docs & ER diagram |
| **Week 2** | Data & Dictionary | Generate synthetic raw dataset with quality anomalies; create Data Dictionary | `data/raw/*.csv` & P5 Excel dictionary |
| **Week 3** | Data Cleaning | Write Python cleaning scripts; log duplicates, nulls, refunds, text issues | Cleaned CSVs & Data Quality Report |
| **Week 4** | SQL & RFM Engine | Write Oracle SQL DDL, load, `NTILE(5)` queries, views; Python RFM & 20-customer check | Verified RFM tables (Python = SQL) |
| **Week 5** | Dashboard & Visuals | Build interactive Streamlit dashboard & export Excel/BI summary tables & charts | Live dashboard & chart suite |
| **Week 6** | Testing & Submission | Final validation, insights summary, DOCX/PDF report, demo video, GitHub upload | Complete GitHub repo & submission files |

## 8. Expected Outcome
The project delivers a verified, end-to-end customer segmentation system that classifies every customer into clear value segments, highlights high-value at-risk buyers for win-back campaigns, and demonstrates full agreement between Python and SQL RFM calculations.
