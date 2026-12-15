# P1: Choose & Define — Customer Segmentation using RFM

## Project Title
**Customer Segmentation using RFM (Recency, Frequency, Monetary) Analysis**  
**Domain:** Retail and E-Commerce

---

## Problem Statement (3 Sentences)
Our retail e-commerce business processes thousands of online transactions each month, yet treats all customers identically with generic marketing campaigns, leading to wasted promotional spend and declining repeat purchases. Without a structured method to quantify customer purchase recency, order frequency, and monetary contribution, the marketing and retention teams cannot distinguish high-value loyal buyers from one-time shoppers or customers at risk of churning. This project applies RFM (Recency, Frequency, Monetary) scoring across cleaned transactional data using Python, Oracle SQL, and an interactive dashboard to segment every customer into actionable tiers and guide targeted retention strategies.

---

## 4 Measurable Objectives
1. **Clean & Standardize Transactional Data (100% Audit Coverage):** Identify, log, and remediate injected data-quality anomalies—including duplicate invoice lines, missing customer IDs, invalid/negative quantities from refunds, and inconsistent category/country casing—producing an auditable Data Quality Report with 100% of raw rows accounted for.
2. **Compute & Cross-Validate RFM Metrics (100% Hand-Check Agreement):** Calculate Recency (days since last purchase), Frequency (distinct valid invoices), and Monetary (net spend after refunds) in both Python (`pandas`) and Oracle SQL (`NTILE(5)`), and validate exact metric/score agreement across a 20-customer manual audit sample.
3. **Assign All Active Customers into Non-Empty Actionable Segments (>= 4 Segments):** Segment 100% of valid customers into at least 4 distinct, non-empty business segments (*Champions*, *Loyal Customers*, *Potential Loyalists*, *At Risk*, and *Hibernating*) while properly handling single-order customers, score ties, and refund adjustments.
4. **Deliver Executive Dashboard & Quantified Insights:** Build an interactive dashboard (Streamlit + Power BI/Excel-ready model) displaying segment headcount, revenue share, average order value, and retention recommendations with interactive slicers and drill-down.

---

## 5 Business Questions
1. **How is total net revenue distributed across RFM customer segments?** (Which segments generate the top 60–80% of revenue vs. total customer count?)
2. **What proportion of the customer base consists of one-time buyers (`Frequency = 1`) versus repeat buyers, and how much revenue do they contribute?**
3. **How do product refunds/cancellations affect net monetary value across segments, and which segments show elevated refund rates?**
4. **Which high-monetary customers have high Recency (not purchased recently) and therefore belong to the *At Risk* segment requiring immediate win-back campaigns?**
5. **Do Python quantile/rank-based RFM scores and Oracle SQL `NTILE(5)` scores agree on segment assignments across edge cases like score ties and single-order customers?**

---

## Core KPI Definitions
| KPI | Formula / Definition | Business Purpose |
| :--- | :--- | :--- |
| **Recency ($R_{\text{days}}$)** | `Reference_Date - MAX(Order_Date)` (in days) | Measures how recently a customer made a valid purchase |
| **Frequency ($F$)** | `COUNT(DISTINCT Valid_Order_ID)` | Measures repeat purchasing engagement |
| **Monetary ($M$)** | `SUM(Net_Amount)` where `Net_Amount = Quantity * Unit_Price` (including refund adjustments, floored or tracked separately) | Measures net financial value contributed by the customer |
| **RFM Score** | Concatenated or weighted 1–5 scores for `R`, `F`, `M` (`5` = best) | Standardizes customer value on a 1–5 scale |
| **Segment Revenue Share (%)** | `(Segment_Monetary / Total_Net_Monetary) * 100` | Identifies revenue concentration by segment |
| **One-Order Customer Share (%)** | `(Customers with F = 1 / Total Valid Customers) * 100` | Tracks acquisition-to-retention conversion gap |
