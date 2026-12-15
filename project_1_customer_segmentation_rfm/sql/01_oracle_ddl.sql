-- Oracle SQL DDL for Customer Segmentation using RFM Star Schema

CREATE TABLE dim_customer (
    customer_id      VARCHAR2(15) PRIMARY KEY,
    country          VARCHAR2(50) NOT NULL,
    first_order_date DATE         NOT NULL,
    last_order_date  DATE         NOT NULL
);

CREATE TABLE dim_product (
    product_id   VARCHAR2(15)  PRIMARY KEY,
    product_name VARCHAR2(100) NOT NULL,
    category     VARCHAR2(50)  NOT NULL,
    unit_price   NUMBER(10, 2) NOT NULL CHECK (unit_price > 0)
);

CREATE TABLE dim_date (
    date_key   NUMBER(8)    PRIMARY KEY,
    full_date  DATE         NOT NULL,
    year_num   NUMBER(4)    NOT NULL,
    quarter    NUMBER(1)    NOT NULL,
    month_num  NUMBER(2)    NOT NULL,
    month_name VARCHAR2(10) NOT NULL
);

CREATE TABLE fact_transactions (
    transaction_key NUMBER(10)    PRIMARY KEY,
    invoice_no      VARCHAR2(20)  NOT NULL,
    customer_id     VARCHAR2(15)  NOT NULL REFERENCES dim_customer(customer_id),
    product_id      VARCHAR2(15)  NOT NULL REFERENCES dim_product(product_id),
    date_key        NUMBER(8)     NOT NULL REFERENCES dim_date(date_key),
    invoice_date    TIMESTAMP     NOT NULL,
    quantity        NUMBER(10)    NOT NULL CHECK (quantity <> 0),
    unit_price      NUMBER(10, 2) NOT NULL CHECK (unit_price > 0),
    net_amount      NUMBER(12, 2) NOT NULL,
    order_status    VARCHAR2(20)  NOT NULL CHECK (order_status IN ('Completed', 'Cancelled'))
);

CREATE INDEX idx_fact_rfm_cust ON fact_transactions(customer_id, order_status, invoice_date);
CREATE INDEX idx_fact_rfm_prod ON fact_transactions(product_id);
