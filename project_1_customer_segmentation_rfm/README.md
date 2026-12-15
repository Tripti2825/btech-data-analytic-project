# Project 1: Customer Segmentation using RFM

**Domain:** Retail and E-Commerce  
**Tools:** Python (`pandas`, `numpy`, `matplotlib`, `seaborn`, `openpyxl`), Oracle SQL (`NTILE(5)` + SQLite parity runner), Streamlit

## Overview
This project implements an end-to-end **Customer Segmentation using RFM (Recency, Frequency, Monetary)** pipeline following stages **P1–P5** and **P11 (Streamlit)**. It handles real-world retail edge cases including single-order customers (`F = 1`), partial/cancelled refunds, score ties, duplicates, missing values, and inconsistent text casing.

## Repository Structure
- `docs/` — P1 Problem & KPIs, P2 Synopsis, P3 SRS, P4 Dataset Design, P5 Data Dictionary (`.md` & `.xlsx`), Data Quality Report, Insights Summary.
- `scripts/` — `01_generate_raw_data.py` (`SEED=42`), `02_clean_and_transform.py`, `03_analysis_and_validation.py`, `04_generate_charts.py`.
- `sql/` — Oracle SQL DDL, load notes, `NTILE(5)` analysis query, and reporting views.
- `data/raw/` & `data/cleaned/` — Raw noisy CSV, cleaned Star Schema CSVs, quarantined rows, and SQLite verification DB.
- `outputs/` — Charts (`er_star_schema.png`, segment/scatter/country charts) and Excel/CSV summary tables.
- `app.py` — Interactive Streamlit dashboard (`streamlit run app.py`).

## Quick Start
```bash
python scripts/01_generate_raw_data.py
python scripts/02_clean_and_transform.py
python scripts/03_analysis_and_validation.py
python scripts/04_generate_charts.py
streamlit run app.py
```

## Validation Results
- Every valid customer assigned into **5 non-empty segments** (*Champions*, *Loyal Customers*, *Potential Loyalists*, *At Risk*, *Hibernating*).
- **100% agreement** between Python `pandas` RFM scores and SQL `NTILE(5)` window functions.
- **20 / 20 sample customers** independently recomputed row-by-row ("by hand") with exact match.
