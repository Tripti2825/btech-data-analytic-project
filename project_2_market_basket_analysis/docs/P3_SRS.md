# P3: Software Requirements Specification (SRS) — Market Basket Analysis

## 1. Introduction
### 1.1 Purpose
This SRS defines the requirements for the **Market Basket Analysis** analytics pipeline that discovers high-affinity retail product pairs and cross-validates SQL and Python co-occurrence calculations.

### 1.2 Intended Audience
Retail merchandising analysts, category managers, database developers, and academic reviewers.

---

## 2. Overall Description
### 2.1 User Classes
- **Merchandising Analyst:** Inspects Top 10 product pairs, Lift/Confidence thresholds, and category heatmaps.
- **Data Engineer:** Runs cleaning, basket deduplication, and SQL self-join parity tests.

### 2.2 Assumptions
- Presence-based basket mining is used: multiple units or duplicate scan lines of the same `ProductID` within a single `BasketID` count as **1 item presence** for support/pair calculation.
- Single-item baskets (`distinct_items = 1`) remain in the denominator $N$ (total valid baskets) for true Support calculation, while contributing 0 pairs.

### 2.3 Constraints
- Rare items appearing in fewer than `min_item_baskets` (e.g., `< 15` baskets) are flagged in the rare-item audit and excluded from final Top 10 actionable rules to avoid spurious Lift spikes.

---

## 3. Functional Requirements
| ID | Requirement | Priority |
| :--- | :--- | :--- |
| **FR1** | Generate synthetic grocery/retail basket data (`data/raw/retail_baskets_raw.csv`) with `SEED = 42`, including co-purchase clusters, single-item baskets, rare items, and duplicate basket lines. | High |
| **FR2** | Clean missing/invalid records, standardize text casing, collapse duplicate `(BasketID, ProductID)` lines within a basket, and log all anomalies in a Data Quality Report. | High |
| **FR3** | Compute Support, Confidence, and Lift for all valid item pairs in Python. | High |
| **FR4** | Compute exact item-pair co-occurrence counts using an Oracle SQL self-join (`a.product_id < b.product_id`) and verify locally via SQLite. | High |
| **FR5** | Assert 100% count agreement between SQL self-join pair counts and Python pair counts across every pair. | High |
| **FR6** | Rank and export the **Top 10 item pairs** (with Support, Confidence, Lift) satisfying rare-item filtering. | High |
| **FR7** | Generate a visual Pair Co-Occurrence Heatmap / Lift chart and Star Schema diagram. | Medium |
| **FR8** | Provide an interactive Streamlit dashboard with category filters, minimum Support/Lift sliders, and pair matrix view. | Medium |

---

## 4. Non-Functional Requirements
| ID | Category | Requirement | How Measured |
| :--- | :--- | :--- | :--- |
| **NFR1** | Reproducibility | Fixed seed guarantees identical raw baskets, pair counts, and Top 10 rules on every run. | `SEED = 42` deterministic verification. |
| **NFR2** | Accuracy | Zero discrepancy between SQL self-join counts and Python pair counts. | Automated `assert` over full outer join of SQL and Python pair tables. |
| **NFR3** | Performance | Basket deduplication and pair mining complete cleanly in seconds. | Pipeline wall-clock runtime `< 10 seconds`. |
| **NFR4** | Maintainability | Modular scripts separated by data generation, cleaning, mining/validation, SQL, and visualization. | Single-purpose scripts with docstrings. |

---

## 5. Data Requirements
- `Dim_Product` (`product_id`, `product_name`, `category`, `unit_price`)
- `Dim_Basket` (`basket_id`, `customer_id`, `transaction_date`, `store_channel`, `distinct_items`)
- `Dim_Date` (`date_key`, `full_date`, `year`, `quarter`, `month`, `month_name`)
- `Fact_Basket_Lines` (`line_key`, `basket_id`, `product_id`, `date_key`, `quantity`, `unit_price`, `line_total`)

---

## 6. Acceptance Criteria
1. **Top 10 item pairs** with **Support, Confidence, and Lift** are reported clearly.
2. **SQL and Python pair counts agree 100%** across all pairs.
3. Edge cases—**single-item baskets**, **rare items**, and **duplicate lines in a basket**—are explicitly handled and quantified.
