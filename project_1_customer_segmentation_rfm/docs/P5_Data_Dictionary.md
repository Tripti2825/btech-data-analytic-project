# P5: Data Dictionary — Customer Segmentation using RFM

## Sample Raw CSV Preview (First 5 Rows)

| InvoiceNo   | CustomerID   | InvoiceDate         | ProductID   | ProductName        | Category    | Country        |   Quantity |   UnitPrice | OrderStatus   |
|:------------|:-------------|:--------------------|:------------|:-------------------|:------------|:---------------|-----------:|------------:|:--------------|
| INV500207   | CUST1047     | 2025-11-12 14:37:00 | SKU106      | Portable SSD 500GB | Electronics | USA            |          2 |       74.99 | Completed     |
| INV501657   | CUST1355     | 2025-02-19 16:03:00 | SKU120      | Hydrating Cleanser | Beauty      | USA            |          1 |       16.5  | Completed     |
| INV501500   | CUST1326     | 2025-12-04 17:31:00 | SKU123      | Hair Repair Mask   | Beauty      | India          |          2 |       24    | Completed     |
| INV500586   | CUST1129     | 2025-12-27 12:48:00 | SKU124      | Aloe Gel           | Beauty      | United Kingdom |          5 |       13.5  | Completed     |
| INV501190   | CUST1256     | 2025-09-15 20:24:00 | SKU123      | Hair Repair Mask   | Beauty      | India          |          4 |       24    | Completed     |

## Star Schema Data Dictionary (Excel-Ready)

| Table             | Column         | Type          | Description                                 | Example / Rule                 |
|:------------------|:---------------|:--------------|:--------------------------------------------|:-------------------------------|
| fact_transactions | TransactionKey | NUMBER(10)    | Surrogate primary key for each order line   | 1..N; unique not null          |
| fact_transactions | InvoiceNo      | VARCHAR2(20)  | Invoice identifier; C-prefix denotes refund | INV500001 / CINV500001         |
| fact_transactions | CustomerID     | VARCHAR2(15)  | Foreign key to dim_customer                 | CUST1001; not null after clean |
| fact_transactions | ProductID      | VARCHAR2(15)  | Foreign key to dim_product                  | SKU101..SKU130                 |
| fact_transactions | DateKey        | NUMBER(8)     | Foreign key to dim_date (YYYYMMDD)          | 20250418                       |
| fact_transactions | InvoiceDate    | TIMESTAMP     | Order timestamp                             | 2025-04-18 14:22:00            |
| fact_transactions | Quantity       | NUMBER(10)    | Units purchased (negative on refunds)       | 3 (or -1 for refund)           |
| fact_transactions | UnitPrice      | NUMBER(10,2)  | Unit price in USD (> 0)                     | 24.99                          |
| fact_transactions | NetAmount      | NUMBER(12,2)  | Quantity * UnitPrice                        | 74.97                          |
| fact_transactions | OrderStatus    | VARCHAR2(20)  | Completed or Cancelled                      | Completed                      |
| dim_customer      | CustomerID     | VARCHAR2(15)  | Primary key identifying each customer       | CUST1001                       |
| dim_customer      | Country        | VARCHAR2(50)  | Standardized customer country               | United Kingdom, USA, India     |
| dim_customer      | FirstOrderDate | DATE          | Earliest completed order date               | 2025-01-12                     |
| dim_customer      | LastOrderDate  | DATE          | Most recent completed order date            | 2025-12-28                     |
| dim_product       | ProductID      | VARCHAR2(15)  | Primary key SKU                             | SKU101                         |
| dim_product       | ProductName    | VARCHAR2(100) | Product display name                        | Wireless Mouse                 |
| dim_product       | Category       | VARCHAR2(50)  | Standardized retail category                | Electronics                    |
| dim_product       | UnitPrice      | NUMBER(10,2)  | Catalog unit price in USD                   | 24.99                          |
| dim_date          | DateKey        | NUMBER(8)     | Primary key YYYYMMDD                        | 20251228                       |
| dim_date          | FullDate       | DATE          | Calendar date                               | 2025-12-28                     |
| dim_date          | MonthName      | VARCHAR2(10)  | 3-letter month name                         | Dec                            |