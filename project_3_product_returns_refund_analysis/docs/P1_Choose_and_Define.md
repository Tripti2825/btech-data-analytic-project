# P1: Choose & Define — Product Returns and Refund Analysis

## Project Title
**Product Returns and Refund Analysis (Orders-to-Returns Reconciliation & KPIs)**  
**Domain:** Retail and E-Commerce

---

## Problem Statement (3 Sentences)
E-commerce profitability is heavily eroded by product returns and refund processing costs, yet our operations team lacks visibility into which products, categories, and return reasons drive the highest refund leakage. Furthermore, raw orders and returns tables arrive from separate systems containing duplicate entries, inconsistent reason labels, partial returns, repeated returns on the same order, and orphan return records lacking a valid matching order. This project merges and cleans orders and returns data in Python and Oracle SQL, isolates orphan return rows, verifies return rates for 5 sample products manually, and delivers an executive return KPI dashboard.

---

## 4 Measurable Objectives
1. **Clean & Reconcile Orders and Returns Tables (100% Audit Coverage):** Remove duplicates, standardize return reason and category casing, quarantine invalid prices/quantities, and explicitly isolate **orphan return rows** (returns without a matching `OrderID` + `ProductID`) into an exception report.
2. **Calculate Accurate Product & Category Return Rates (100% SQL-vs-Python Parity):** Compute Unit Return Rate, Order Return Rate, and Net Refund Leakage across all products and categories in both Python and Oracle SQL, ensuring partial and repeated returns are aggregated without over-counting.
3. **Verify 5 Sample Products Manually (100% Hand-Check Match):** Independently recompute sold units, returned units, net refund amount, and return rate for 5 distinct products row-by-row and assert 100% agreement with SQL and Python outputs.
4. **Surface Top 5 Return Reasons & Interactive KPI Dashboard:** Rank the Top 5 return reasons by return volume and refund impact and present interactive slicers in a Streamlit dashboard (with Excel/Power BI star-schema exports).

---

## 5 Business Questions
1. **Which products and categories suffer the highest unit return rates and total refund dollars?**
2. **What are the Top 5 return reasons across the business, and how much refund value does each reason cause?**
3. **How many orphan return records exist without a matching valid order, and what is their total unlinked refund exposure?**
4. **How prevalent are partial returns and repeated multi-stage returns on the same order?**
5. **Do Python `pandas` merged return rates match Oracle SQL `LEFT JOIN` return-rate queries and the 5-product manual audit?**

---

## Core KPI Definitions
| KPI | Formula / Definition | Business Purpose |
| :--- | :--- | :--- |
| **Unit Return Rate (%)** | $\frac{\text{Valid Returned Units}}{\text{Total Sold Units}} \times 100$ | Standard measure of product quality/fit issues |
| **Refund Leakage Rate (%)** | $\frac{\text{Total Valid Refund Amount}}{\text{Gross Sales Revenue}} \times 100$ | Measures financial margin erosion |
| **Orphan Return Count** | Returns with no matching `(OrderID, ProductID)` in Orders | Flags data-sync failures or fraudulent refund claims |
| **Partial Return Share (%)** | `(Partial Return Orders / Total Returned Orders) * 100` | Tracks multi-item or partial-quantity returns |
| **Repeated Return Orders** | Orders with `>= 2` separate return events | Identifies split-shipment or recurring return defects |
