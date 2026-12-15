-- Oracle SQL Load Reference & Post-Load Verification for Market Basket Analysis

/* SQL*Loader reference for fact_basket_lines.csv:
LOAD DATA
INFILE 'data/cleaned/fact_basket_lines.csv'
INTO TABLE fact_basket_lines
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
(line_key, basket_id, product_id, date_key, quantity, unit_price, line_total)
*/

SELECT 'dim_product'       AS table_name, COUNT(*) AS row_cnt FROM dim_product
UNION ALL
SELECT 'dim_basket'        AS table_name, COUNT(*) AS row_cnt FROM dim_basket
UNION ALL
SELECT 'dim_date'          AS table_name, COUNT(*) AS row_cnt FROM dim_date
UNION ALL
SELECT 'fact_basket_lines' AS table_name, COUNT(*) AS row_cnt FROM fact_basket_lines;
