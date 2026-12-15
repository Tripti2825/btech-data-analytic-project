# P3: Software Requirements Specification (SRS) — Customer Segmentation using RFM

## 1. Introduction
### 1.1 Purpose
This Software Requirements Specification (SRS) defines the functional, non-functional, data, and acceptance requirements for the **Customer Segmentation using RFM** analytics system.

### 1.2 Intended Audience
Marketing analysts, CRM retention managers, data engineering reviewers, and B.Tech academic evaluators.

---

## 2. Overall Description
### 2.1 User Classes
- **Data Analyst / Engineer:** Runs data generation, cleaning, SQL verification, and RFM scoring pipelines.
- **Marketing Manager:** Filters the dashboard by segment, country, or date range to design retention and VIP campaigns.
- **Academic / Technical Reviewer:** Audits code reproducibility, SQL-vs-Python parity, and the 20-customer manual RFM verification.

### 2.2 Assumptions
- The analysis reference date is fixed as `MAX(InvoiceDate) + 1 day` over valid completed transactions.
- Refunds/cancellations are recorded with negative quantities or `Cancelled` status and must reduce net Monetary value without inflating purchase Frequency.
- Synthetic data generated with `SEED = 42` accurately simulates retail order-line anomalies.

### 2.3 Constraints
- All processing must run reproducibly offline using Python 3.12 and standard SQL (`Oracle SQL` syntax for production scripts; `SQLite` mirror for automated local verification).
- Every customer with valid net purchases must fall into a defined, non-empty segment (`>= 4` segments).

---

## 3. Functional Requirements
| ID | Requirement | Priority |
| :--- | :--- | :--- |
| **FR1** | The system shall generate a deterministic raw retail transaction dataset (`data/raw/online_retail_raw.csv`) with injected duplicates, missing customer IDs, invalid prices/quantities, and inconsistent text casing. | High |
| **FR2** | The system shall clean raw records by removing exact duplicates, quarantining orphan/null `CustomerID` and invalid-price rows, trimming/standardizing text fields, and logging all exclusions in a Data Quality Report. | High |
| **FR3** | The system shall compute Recency (days), Frequency (distinct valid invoices), and Monetary (net spend) per valid customer in Python (`pandas`). | High |
| **FR4** | The system shall score `R`, `F`, and `M` on a 1–5 scale using deterministic quantile/tie-breaking rules and assign each customer to one of at least 4 non-empty segments (*Champions*, *Loyal Customers*, *Potential Loyalists*, *At Risk*, *Hibernating*). | High |
| **FR5** | The system shall provide Oracle SQL scripts (DDL, data load notes, `NTILE(5)` RFM queries, and reporting views) and verify equivalent SQL outputs locally. | High |
| **FR6** | The system shall perform an independent 20-customer manual RFM recalculation check and report 100% match status. | High |
| **FR7** | The system shall export cleaned star-schema tables, segment summaries, and static high-resolution charts (`outputs/charts/`, `outputs/tables/`). | Medium |
| **FR8** | The system shall provide an interactive Streamlit dashboard with segment, country, and category slicers, KPI cards, and customer drill-down. | Medium |

---

## 4. Non-Functional Requirements
| ID | Category | Requirement | How Measured |
| :--- | :--- | :--- | :--- |
| **NFR1** | Reproducibility | Running scripts `01` through `04` from a clean directory produces identical datasets, RFM scores, and charts. | Fixed random seed (`SEED = 42`); byte/value comparison across two consecutive runs. |
| **NFR2** | Accuracy | Python RFM metrics and segment counts match SQL calculations and the 20-customer hand check. | Automated assertions (`assert`) verifying zero discrepancy across 20 sampled customers. |
| **NFR3** | Performance | End-to-end data generation, cleaning, and RFM scoring completes quickly on standard student hardware. | Wall-clock pipeline execution time `< 10 seconds` for ~5,200 raw rows. |
| **NFR4** | Maintainability | Code is modularly split into generation, cleaning, analysis, visualization, SQL, and UI layers. | Separate single-purpose scripts with docstrings and zero duplicate logic. |
| **NFR5** | Usability | Dashboard and reports present KPIs, charts, and tables clearly for non-technical stakeholders. | All charts labeled with units/titles; dashboard loads without runtime errors. |

---

## 5. Data Requirements
- **Star Schema:**
  - `Dim_Customer` (`customer_id`, `country`, `first_order_date`, `last_order_date`, `segment`)
  - `Dim_Product` (`product_id`, `product_name`, `category`, `unit_price`)
  - `Dim_Date` (`date_key`, `full_date`, `year`, `quarter`, `month`, `month_name`)
  - `Fact_Transactions` (`transaction_key`, `invoice_no`, `customer_id`, `product_id`, `date_key`, `quantity`, `unit_price`, `net_amount`, `order_status`)

---

## 6. Acceptance Criteria
1. Every valid customer is assigned to one of at least 4 **non-empty** RFM segments.
2. Independent hand-check recalculation of **20 sample customers** matches automated Python RFM metrics and scores 100%.
3. Edge cases—single-order customers (`F = 1`), refund transactions, and score ties—are explicitly handled and documented.
4. Segment size (customer count) and net revenue contribution are accurately displayed in the dashboard and exported tables.
