-- ============================================================
-- E-Commerce Seller Command Center — PostgreSQL Schema
-- Marketplaces: Amazon, Flipkart, Meesho, Zepto
-- Run BEFORE sample_data.sql (pgAdmin Query Tool or psql).
-- Tables match the FastAPI backend models (backend/app/models.py).
-- ============================================================

-- ========== 1. TABLES ==========

CREATE TABLE customers (
    id          SERIAL PRIMARY KEY,
    name        TEXT NOT NULL,
    email       TEXT UNIQUE,
    phone       TEXT,
    created_at  TIMESTAMP DEFAULT NOW()
);

CREATE TABLE products (
    id             SERIAL PRIMARY KEY,
    name           TEXT NOT NULL,
    sku            TEXT UNIQUE,
    cost_price     NUMERIC(10,2) NOT NULL,
    selling_price  NUMERIC(10,2) NOT NULL,
    created_at     TIMESTAMP DEFAULT NOW()
);

CREATE TABLE orders (
    id            SERIAL PRIMARY KEY,
    order_number  TEXT UNIQUE NOT NULL,
    customer_id   INT NOT NULL REFERENCES customers(id),
    product_id    INT NOT NULL REFERENCES products(id),
    quantity      INT DEFAULT 1,
    selling_price NUMERIC(10,2) NOT NULL,
    shipping_cost NUMERIC(10,2) DEFAULT 0,
    rto_cost      NUMERIC(10,2) DEFAULT 0,
    other_cost    NUMERIC(10,2) DEFAULT 0,
    status        TEXT NOT NULL DEFAULT 'ORDERED',
    created_at    TIMESTAMP DEFAULT NOW(),
    updated_at    TIMESTAMP DEFAULT NOW(),
    CONSTRAINT orders_status_check CHECK (status IN
        ('ORDERED','PICKED_UP','SHIPPED','DELIVERED','RETURNED','RTO','CANCELLED'))
);

CREATE TABLE order_events (
    id         SERIAL PRIMARY KEY,
    order_id   INT NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    status     TEXT NOT NULL,
    reason     TEXT,
    event_time TIMESTAMP DEFAULT NOW()
);

-- ========== 2. INDEXES ==========

CREATE INDEX idx_orders_status       ON orders(status);
CREATE INDEX idx_orders_customer     ON orders(customer_id);
CREATE INDEX idx_orders_product      ON orders(product_id);
CREATE INDEX idx_events_order        ON order_events(order_id);

-- ========== 3. ANALYTICS VIEW (dashboard / order list) ==========

CREATE OR REPLACE VIEW v_orders AS
SELECT
    o.id, o.order_number, o.status, o.quantity, o.selling_price,
    o.shipping_cost, o.rto_cost, o.other_cost, o.created_at,
    c.name AS customer_name, c.phone,
    p.name AS product_name, p.cost_price
FROM orders o
JOIN customers c ON c.id = o.customer_id
JOIN products p ON p.id = o.product_id
ORDER BY o.created_at DESC;
