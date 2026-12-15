# Data Quality Report — Market Basket Analysis

| Audit Check | Row / Basket Count | Action Taken |
| :--- | ---: | :--- |
| Raw Input Rows (`retail_baskets_raw.csv`) | 6,077 | Loaded for profiling |
| Inconsistent Channel/Category Casing Standardized | ~160 | Trimmed whitespace & mapped canonical names |
| Missing `Category` Imputed via `ProductID` | 40 | Imputed from SKU catalog |
| Exact Full-Row Duplicates Removed | 126 | Dropped exact duplicates |
| Missing `BasketID` Quarantined | 40 | Logged to `quarantined_rows.csv` |
| Missing `ProductID` Quarantined | 30 | Logged to `quarantined_rows.csv` |
| Invalid `Quantity <= 0` Quarantined | 30 | Logged to `quarantined_rows.csv` |
| Invalid `UnitPrice <= 0` Quarantined | 30 | Logged to `quarantined_rows.csv` |
| Duplicate `(BasketID, ProductID)` Lines Collapsed | 86 | Summed quantities per basket-item |
| **Final Deduplicated Basket Lines** | **5,735** | Loaded into `fact_basket_lines` |
| Distinct Valid Baskets ($N$) | 2,087 | Denominator for Support |
| Single-Item Baskets (`DistinctItems = 1`) | 449 | Included in $N$, 0 pairs generated |
| Multi-Item Baskets (`DistinctItems >= 2`) | 1,638 | Eligible for item-pair mining |
