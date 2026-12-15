# P4: Dataset Design — Market Basket Analysis

## Dataset Strategy
We generate a synthetic **Grocery & Retail Basket Transactions** dataset (`data/raw/retail_baskets_raw.csv`) using fixed seed `SEED = 42` via `scripts/01_generate_raw_data.py`.

---

## Tables, Columns, Types, and Row Counts

### 1. Raw Table: `retail_baskets_raw.csv` (~6,000+ raw rows across ~2,100 baskets)
| Column | Data Type | Description |
| :--- | :--- | :--- |
| `BasketID` | `VARCHAR2(20)` | Unique shopping basket / receipt ID (e.g., `BSK20001`) |
| `TransactionDate` | `VARCHAR2(30)` | Checkout timestamp |
| `CustomerID` | `VARCHAR2(15)` | Customer identifier |
| `ProductID` | `VARCHAR2(15)` | Product SKU (`SKU201`–`SKU228`) |
| `ProductName` | `VARCHAR2(100)` | Item name (e.g., `Artisan Bread`, `Organic Butter`, `Arabica Coffee`) |
| `Category` | `VARCHAR2(50)` | Category (`Bakery & Dairy`, `Beverages`, `Snacks`, `Pantry`, `Fresh Produce`, `Specialty`) |
| `StoreChannel` | `VARCHAR2(20)` | `Online` or `In-Store` |
| `Quantity` | `NUMBER(10)` | Units in basket line |
| `UnitPrice` | `NUMBER(10,2)` | Price per unit in USD |

### 2. Star Schema Target Tables
- `Dim_Product`: 28 distinct retail/grocery SKUs (including 4 intentional rare specialty SKUs)
- `Dim_Basket`: ~2,000 valid baskets
- `Dim_Date`: ~365 calendar days
- `Fact_Basket_Lines`: Deduplicated `(BasketID, ProductID)` basket-item lines

---

## Injected Data-Quality Problems & Edge Cases
1. **Duplicate Lines Within a Basket (~180 rows):** Same `(BasketID, ProductID)` scanned/logged multiple times inside one basket (plus ~80 exact full-row duplicates).
2. **Missing Values (~110 rows):** Null `BasketID` (~40), null `Category` (~40), null `ProductID` (~30).
3. **Invalid Values (~60 rows):** `Quantity <= 0` (~30) and `UnitPrice <= 0` (~30).
4. **Inconsistent Text (~150 rows):** Mixed casing/whitespace in `Category` and `StoreChannel` (`"  online "`, `"IN-STORE"`, `"snacks"`).
5. **Topic-Specific Edge Cases:**
   - **Single-Item Baskets:** ~20% of baskets contain only 1 item (`distinct_items = 1`), testing denominator $N$ vs. pair generation.
   - **Rare Items:** 4 specialty items (`Truffle Oil`, `Saffron Tin`, `Matcha Ceremonial`, `Kombucha Reserve`) appear in `< 12` baskets (`< 0.6%` support), testing minimum-support filtering so noisy rare pairs don't dominate Lift rankings.
   - **Co-Purchase Affinity Bundles:** Realistic retail patterns (e.g., *Artisan Bread + Organic Butter*, *Arabica Coffee + Oat Milk*, *Pasta Penne + Marinara Sauce*, *Tortilla Chips + Salsa Dip*).
