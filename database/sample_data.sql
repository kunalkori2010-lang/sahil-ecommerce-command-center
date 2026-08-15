-- ============================================================
-- E-Commerce Seller Command Center — Sample Data
-- Run AFTER schema.sql so the tables exist.
-- Status target: Delivered 21, Returned 3, RTO 4, Cancelled 2
-- ============================================================

INSERT INTO customers (name, email, phone) VALUES
('Rahul Sharma', 'rahul@gmail.com',  '9812345678'),
('Priya Patel',  'priya@gmail.com',   '9823456789'),
('Amit Verma',   'amit@gmail.com',    '9834567890'),
('Sneha Reddy',  'sneha@gmail.com',   '9845678901'),
('Vikram Singh', 'vikram@gmail.com',  '9856789012');

INSERT INTO products (name, sku, cost_price, selling_price) VALUES
('Nike Shoes',      'NIKE-SH-001', 1000.00, 2000.00),
('Levi''s Shirt',   'LEVI-SH-001',  700.00, 1500.00),
('Phone Case',      'CASE-001',      200.00,  500.00),
('Adidas T-Shirt',  'ADID-TS-001',   400.00,  800.00);

INSERT INTO orders (order_number, customer_id, product_id, quantity,
                    selling_price, shipping_cost, rto_cost, other_cost, status)
SELECT
    'ORD-' || LPAD(g::text, 4, '0'),
    (g % 5) + 1,
    (g % 4) + 1,
    1,
    p.selling_price,
    CASE WHEN g % 3 = 0 THEN 80 ELSE 50 END,
    CASE WHEN g % 4 = 0 THEN 100 ELSE 0 END,
    10,
    CASE
        WHEN g <= 21 THEN 'DELIVERED'
        WHEN g <= 24 THEN 'RETURNED'
        WHEN g <= 28 THEN 'RTO'
        ELSE 'CANCELLED'
    END
FROM generate_series(1, 30) AS g
JOIN products p ON p.id = (g % 4) + 1;

INSERT INTO order_events (order_id, status, reason, event_time)
SELECT o.id, 'ORDERED', 'Order created', o.created_at
FROM orders o;

INSERT INTO order_events (order_id, status, reason, event_time)
SELECT o.id, e.status, e.status, o.created_at + (e.hours * interval '1 hour')
FROM orders o
JOIN (
    SELECT 'PICKED_UP' AS status, 24 AS hours
    UNION ALL SELECT 'SHIPPED', 48
    UNION ALL SELECT 'DELIVERED', 72
    UNION ALL SELECT 'RETURNED', 120
) e ON e.status IN (
    CASE WHEN o.status IN ('DELIVERED','RETURNED','RTO') THEN 'PICKED_UP' END,
    CASE WHEN o.status IN ('DELIVERED','RETURNED') THEN 'SHIPPED' END,
    CASE WHEN o.status = 'DELIVERED' THEN 'DELIVERED' END,
    CASE WHEN o.status = 'RETURNED' THEN 'RETURNED' END
);

-- ========== CHECK YOUR DATA ==========

SELECT status, COUNT(*) FROM orders GROUP BY status ORDER BY status;
SELECT COUNT(*) AS total_orders FROM orders;
