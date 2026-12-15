# P5: Data Dictionary — Market Basket Analysis

## Sample Raw CSV Preview (First 5 Rows)

| BasketID   | TransactionDate     | CustomerID   | ProductID   | ProductName      | Category   | StoreChannel   |   Quantity |   UnitPrice |
|:-----------|:--------------------|:-------------|:------------|:-----------------|:-----------|:---------------|-----------:|------------:|
| BSK21198   | 2025-06-14 21:00:00 | CUST3112     | SKU215      | Raw Honey        | Pantry     | In-Store       |          1 |        7.8  |
| BSK20101   | 2025-12-13 15:00:00 | CUST3376     | SKU201      | Artisan Bread    | nan        | Online         |          3 |        4.5  |
| BSK20118   | 2025-01-15 21:00:00 | CUST3281     | SKU211      | Marinara Sauce   | Pantry     | In-Store       |          2 |        4.75 |
| BSK21329   | 2025-02-08 11:00:00 | CUST3120     | SKU213      | Basmati Rice 2kg | Pantry     | In-Store       |          3 |        8.5  |
| BSK20192   | 2025-06-08 14:00:00 | CUST3197     | SKU216      | Tortilla Chips   | Snacks     | In-Store       |          3 |        3.9  |

## Star Schema Data Dictionary

| Table             | Column        | Type          | Description                                       | Example / Rule   |
|:------------------|:--------------|:--------------|:--------------------------------------------------|:-----------------|
| fact_basket_lines | LineKey       | NUMBER(10)    | Surrogate PK for deduplicated basket-product line | 1..N             |
| fact_basket_lines | BasketID      | VARCHAR2(20)  | Foreign key to dim_basket                         | BSK20001         |
| fact_basket_lines | ProductID     | VARCHAR2(15)  | Foreign key to dim_product (unique per basket)    | SKU201           |
| fact_basket_lines | DateKey       | NUMBER(8)     | Foreign key to dim_date (YYYYMMDD)                | 20250615         |
| fact_basket_lines | Quantity      | NUMBER(10)    | Aggregated positive units of SKU in basket        | 2                |
| fact_basket_lines | UnitPrice     | NUMBER(10,2)  | Unit price in USD (> 0)                           | 4.50             |
| fact_basket_lines | LineTotal     | NUMBER(12,2)  | Quantity * UnitPrice                              | 9.00             |
| dim_basket        | BasketID      | VARCHAR2(20)  | Primary key identifying checkout basket           | BSK20001         |
| dim_basket        | CustomerID    | VARCHAR2(15)  | Customer identifier                               | CUST3001         |
| dim_basket        | StoreChannel  | VARCHAR2(20)  | Standardized channel (Online / In-Store)          | Online           |
| dim_basket        | DistinctItems | NUMBER(5)     | Count of unique SKUs in basket (1 = single-item)  | 3                |
| dim_product       | ProductID     | VARCHAR2(15)  | Primary key SKU                                   | SKU201           |
| dim_product       | ProductName   | VARCHAR2(100) | Item display name                                 | Artisan Bread    |
| dim_product       | Category      | VARCHAR2(50)  | Standardized product category                     | Bakery & Dairy   |
| dim_date          | DateKey       | NUMBER(8)     | Primary key YYYYMMDD                              | 20250615         |