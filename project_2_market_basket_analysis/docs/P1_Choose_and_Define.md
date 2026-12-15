# P1: Choose & Define — Market Basket Analysis

## Project Title
**Market Basket Analysis (Association Rule Mining & SQL Pair Matrix)**  
**Domain:** Retail and E-Commerce

---

## Problem Statement (3 Sentences)
Retail e-commerce stores offer hundreds of grocery and consumer products, yet product recommendations, checkout cross-sells, and promotional bundles are currently selected by guesswork rather than actual co-purchase behavior. Because raw basket logs contain single-item checkouts, duplicate item scans within the same basket, and rare long-tail SKUs, naive pair counting produces distorted rankings and missed bundling opportunities. This project builds an end-to-end Market Basket Analysis pipeline in Python and Oracle SQL that cleans basket transactions, verifies 100% SQL-vs-Python item-pair parity, and ranks the top 10 product pairs by support, confidence, and lift.

---

## 4 Measurable Objectives
1. **Clean & Deduplicate Basket Transactions (100% Audit Coverage):** Detect and remove exact duplicate rows, standardize inconsistent item/category text, quarantine missing IDs/invalid quantities, and deduplicate repeated SKUs within the same basket (`(BasketID, ProductID)`).
2. **Compute & Cross-Validate Pair Co-Occurrence Counts (100% SQL-vs-Python Parity):** Calculate co-occurring item-pair frequencies using Python (`itertools.combinations`) and Oracle SQL self-joins (`a.product_id < b.product_id`), asserting zero count discrepancies across all pairs.
3. **Rank Top 10 Association Rules with Edge-Case Handling:** Compute Support, Confidence, and Lift across multi-item baskets while explicitly handling single-item baskets, rare items (`support < min_support`), and duplicate basket lines.
4. **Deliver Interactive Pair Matrix Dashboard & Merchandising Insights:** Provide an interactive Streamlit dashboard (plus Excel/Power BI star-schema exports) featuring a pair co-occurrence matrix, top-10 rules table, and bundle recommendations.

---

## 5 Business Questions
1. **Which top 10 product pairs exhibit the strongest true co-purchase affinity (Lift > 1.0 and meaningful Support)?**
2. **If a customer adds Product A to their cart, what is the conditional probability (Confidence) they also purchase Product B?**
3. **What percentage of baskets are single-item checkouts (`basket_size = 1`), and how does excluding them affect pair calculation accuracy?**
4. **How do duplicate product lines inside the same basket inflate naive pair counts if not deduplicated before SQL self-joins?**
5. **Do Oracle SQL self-join pair counts agree 100% with Python `pandas`/combinatorial pair counts across the entire cleaned catalog?**

---

## Core KPI Definitions
| KPI | Formula / Definition | Business Purpose |
| :--- | :--- | :--- |
| **Support ($A \cup B$)** | $\frac{\text{Baskets containing both } A \text{ and } B}{\text{Total valid baskets } (N)}$ | Measures how frequently an item pair appears overall |
| **Confidence ($A \rightarrow B$)** | $\frac{\text{Support}(A \cup B)}{\text{Support}(A)}$ | Measures conditional likelihood of buying $B$ given $A$ |
| **Lift ($A \rightarrow B$)** | $\frac{\text{Confidence}(A \rightarrow B)}{\text{Support}(B)}$ | Measures strength of association above random chance ($>1$ = positive affinity) |
| **Pair Co-Occurrence Count** | Distinct baskets containing both $A$ and $B$ | Exact integer count verified identically in SQL and Python |
| **Avg Basket Size** | Mean distinct SKUs per valid basket | Tracks cross-sell opportunity |
