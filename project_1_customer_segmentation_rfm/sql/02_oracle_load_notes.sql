-- Oracle SQL Data Load & Post-Load Verification Script
-- Load cleaned CSVs exported by scripts/02_clean_and_transform.py using SQL*Loader or External Tables.

/* Example SQL*Loader control reference:
LOAD DATA
INFILE 'data/cleaned/fact_transactions.csv'
INTO TABLE fact_transactions
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
(transaction_key, invoice_no, customer_id, product_id, date_key, invoice_date TIMESTAMP "YYYY-MM-DD HH24:MI:SS", quantity, unit_price, net_amount, order_status)
*/

-- Post-load row count reconciliation
SELECT 'dim_customer'      AS table_name, COUNT(*) AS row_cnt FROM dim_customer
UNION ALL
SELECT 'dim_product'       AS table_name, COUNT(*) AS row_cnt FROM dim_product
UNION ALL
SELECT 'dim_date'          AS table_name, COUNT(*) AS row_cnt FROM dim_date
UNION ALL
SELECT 'fact_transactions' AS table_name, COUNT(*) AS row_cnt FROM fact_transactions;
