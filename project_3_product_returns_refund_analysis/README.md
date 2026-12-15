# Project 3: Product Returns and Refund Analysis

**Domain:** Retail and E-Commerce  
**Tools:** Python (`pandas`, `numpy`, `matplotlib`, `seaborn`, `openpyxl`), Oracle SQL (`LEFT JOIN` & orphan detection + SQLite parity runner), Streamlit

## Overview
This project implements an end-to-end **Product Returns and Refund Analysis** pipeline following stages **P1–P5** and **P11 (Streamlit)**. It reconciles separate `orders` and `returns` datasets, isolates **orphan returns** (returns without a matching order), handles **partial** and **repeated** returns without double-counting, reports the **Top 5 return reasons**, and verifies **100% SQL, Python, and 5-product manual audit agreement**.

## Quick Start
```bash
python scripts/01_generate_raw_data.py
python scripts/02_clean_and_transform.py
python scripts/03_analysis_and_validation.py
python scripts/04_generate_charts.py
streamlit run app.py
```

## Validation Results
- **Product & Category Return Rates:** 100% match between Python and SQL.
- **5-Product Manual Verification:** **5 / 5** products independently verified with exact sold, returned, and return-rate match.
- **Orphan Returns & Edge Cases:** Unmatched orphan return rows, partial returns, and repeated returns explicitly tagged and reported.
