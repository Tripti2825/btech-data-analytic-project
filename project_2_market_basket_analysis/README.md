# Project 2: Market Basket Analysis

**Domain:** Retail and E-Commerce  
**Tools:** Python (`pandas`, `numpy`, `itertools`, `matplotlib`, `seaborn`, `openpyxl`), Oracle SQL (self-joins + SQLite parity runner), Streamlit

## Overview
This project implements an end-to-end **Market Basket Analysis** pipeline following stages **P1–P5** and **P11 (Streamlit)**. It cleans noisy retail basket transactions, collapses duplicate SKU lines within the same basket, isolates rare items and single-item baskets, verifies **100% SQL self-join vs. Python pair count agreement**, and ranks the **Top 10 item pairs** by Support, Confidence, and Lift.

## Quick Start
```bash
python scripts/01_generate_raw_data.py
python scripts/02_clean_and_transform.py
python scripts/03_analysis_and_validation.py
python scripts/04_generate_charts.py
streamlit run app.py
```

## Validation Results
- **Top 10 item pairs** reported with exact Support, Confidence, and Lift.
- **SQL self-join pair counts** and **Python pair counts** agree **100%** (zero mismatches across all pairs).
- Edge cases verified: single-item baskets, rare specialty items (`< 15` baskets), and duplicate `(BasketID, ProductID)` lines within a basket.
