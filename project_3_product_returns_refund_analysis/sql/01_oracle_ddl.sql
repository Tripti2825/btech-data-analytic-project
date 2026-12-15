-- Oracle SQL DDL for Product Returns & Refund Analysis Star Schema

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

CREATE TABLE fact_orders (
    order_line_id VARCHAR2(20)  PRIMARY KEY,
    order_id      VARCHAR2(20)  NOT NULL,
    customer_id   VARCHAR2(15)  NOT NULL,
    product_id    VARCHAR2(15)  NOT NULL REFERENCES dim_product(product_id),
    date_key      NUMBER(8)     NOT NULL REFERENCES dim_date(date_key),
    sold_qty      NUMBER(10)    NOT NULL CHECK (sold_qty > 0),
    unit_price    NUMBER(10, 2) NOT NULL CHECK (unit_price > 0),
    gross_revenue NUMBER(12, 2) NOT NULL
);

CREATE TABLE fact_returns (
    return_id     VARCHAR2(20)  PRIMARY KEY,
    order_id      VARCHAR2(20)  NOT NULL,
    product_id    VARCHAR2(15)  NOT NULL REFERENCES dim_product(product_id),
    date_key      NUMBER(8)     NOT NULL REFERENCES dim_date(date_key),
    return_qty    NUMBER(10)    NOT NULL CHECK (return_qty > 0),
    refund_amount NUMBER(12, 2) NOT NULL,
    return_reason VARCHAR2(60)  NOT NULL,
    return_type   VARCHAR2(25)  NOT NULL
);

CREATE TABLE fact_orphan_returns (
    return_id     VARCHAR2(20)  PRIMARY KEY,
    order_id      VARCHAR2(20)  NOT NULL,
    product_id    VARCHAR2(15)  NOT NULL,
    return_date   DATE          NOT NULL,
    return_qty    NUMBER(10)    NOT NULL,
    refund_amount NUMBER(12, 2) NOT NULL,
    return_reason VARCHAR2(60)  NOT NULL,
    orphan_reason VARCHAR2(40)  NOT NULL
);

CREATE INDEX idx_orders_order_prod  ON fact_orders(order_id, product_id);
CREATE INDEX idx_returns_order_prod ON fact_returns(order_id, product_id);
