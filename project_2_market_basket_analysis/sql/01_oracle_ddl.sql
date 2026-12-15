-- Oracle SQL DDL for Market Basket Analysis Star Schema

CREATE TABLE dim_product (
    product_id   VARCHAR2(15)  PRIMARY KEY,
    product_name VARCHAR2(100) NOT NULL,
    category     VARCHAR2(50)  NOT NULL,
    unit_price   NUMBER(10, 2) NOT NULL CHECK (unit_price > 0)
);

CREATE TABLE dim_basket (
    basket_id        VARCHAR2(20)  PRIMARY KEY,
    customer_id      VARCHAR2(15)  NOT NULL,
    transaction_date TIMESTAMP     NOT NULL,
    store_channel    VARCHAR2(20)  NOT NULL CHECK (store_channel IN ('Online', 'In-Store')),
    distinct_items   NUMBER(5)     NOT NULL CHECK (distinct_items >= 1),
    basket_total     NUMBER(12, 2) NOT NULL
);

CREATE TABLE dim_date (
    date_key   NUMBER(8)    PRIMARY KEY,
    full_date  DATE         NOT NULL,
    year_num   NUMBER(4)    NOT NULL,
    quarter    NUMBER(1)    NOT NULL,
    month_num  NUMBER(2)    NOT NULL,
    month_name VARCHAR2(10) NOT NULL
);

CREATE TABLE fact_basket_lines (
    line_key   NUMBER(10)    PRIMARY KEY,
    basket_id  VARCHAR2(20)  NOT NULL REFERENCES dim_basket(basket_id),
    product_id VARCHAR2(15)  NOT NULL REFERENCES dim_product(product_id),
    date_key   NUMBER(8)     NOT NULL REFERENCES dim_date(date_key),
    quantity   NUMBER(10)    NOT NULL CHECK (quantity > 0),
    unit_price NUMBER(10, 2) NOT NULL CHECK (unit_price > 0),
    line_total NUMBER(12, 2) NOT NULL,
    CONSTRAINT uq_basket_product UNIQUE (basket_id, product_id)
);

CREATE INDEX idx_fact_mba_basket_prod ON fact_basket_lines(basket_id, product_id);
