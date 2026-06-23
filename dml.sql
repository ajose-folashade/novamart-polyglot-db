-- ============================================================
-- NovaMart Polyglot Persistence Database
-- File: dml.sql
-- Description: Sample data insertion using a parent-first
--              approach to satisfy all foreign key constraints.
-- ============================================================

-- ============================================================
-- BRAND (independent - insert first)
-- ============================================================
INSERT INTO NM.Brand (brand_name, country_of_origin) VALUES
    ('Sony',        'Japan'),
    ('Apple',       'United States'),
    ('Samsung',     'South Korea'),
    ('Bose',        'United States'),
    ('Lenovo',      'China'),
    ('Garmin',      'United States'),
    ('Logitech',    'Switzerland');
GO

-- ============================================================
-- CATEGORY (independent - insert first)
-- ============================================================
INSERT INTO NM.Category (category_name, description) VALUES
    ('Laptops',        'Portable personal computers for work and study'),
    ('Audio',          'Headphones, earbuds, and speakers'),
    ('Wearables',      'Smartwatches and fitness trackers'),
    ('Gaming',         'Gaming peripherals including mice, keyboards, and headsets'),
    ('Smartphones',    'Mobile phones and accessories');
GO

-- ============================================================
-- CUSTOMER (independent - insert before Orders and Discount)
-- ============================================================
INSERT INTO NM.Customer (full_name, email, phone, join_date) VALUES
    ('Amara Osei',       'amara.osei@email.com',      '07700900001', '2023-01-15'),
    ('James Whitfield',  'james.whitfield@email.com', '07700900002', '2023-03-22'),
    ('Priya Sharma',     'priya.sharma@email.com',    '07700900003', '2023-06-10'),
    ('Lucas Ferreira',   'lucas.ferreira@email.com',  NULL,          '2023-08-05'),
    ('Chloe Dupont',     'chloe.dupont@email.com',    '07700900005', '2024-01-20'),
    ('Tariq Hassan',     'tariq.hassan@email.com',    '07700900006', '2024-03-11'),
    ('Nina Petrov',      'nina.petrov@email.com',     NULL,          '2024-05-30'),
    ('Ben Adeyemi',      'ben.adeyemi@email.com',     '07700900008', '2024-09-14');
GO

-- ============================================================
-- PRODUCT (depends on Brand and Category)
-- ============================================================
INSERT INTO NM.Product (product_name, description, price, stock_qty, brand_id, category_id) VALUES
    ('Sony WH-1000XM5',          'Industry-leading noise cancelling wireless headphones', 279.99,  85,  1, 2),
    ('Apple MacBook Air M3',     '13-inch laptop with Apple M3 chip, 8GB RAM, 256GB SSD',  1099.00, 40,  2, 1),
    ('Samsung Galaxy Watch 6',   'Advanced health monitoring smartwatch with GPS',           249.99, 110,  3, 3),
    ('Bose QuietComfort 45',     'Wireless Bluetooth headphones with world-class noise cancellation', 249.00, 60, 4, 2),
    ('Lenovo ThinkPad X1 Carbon','14-inch ultralight business laptop, Intel Core i7, 16GB RAM', 1349.00, 25, 5, 1),
    ('Garmin Forerunner 265',    'Running smartwatch with AMOLED display and advanced training metrics', 329.99, 55, 6, 3),
    ('Logitech MX Master 3S',    'High-performance wireless mouse with ultra-fast scroll', 79.99,  200, 7, 4),
    ('Apple AirPods Pro 2',      'Active noise cancellation earbuds with Adaptive Audio',  229.00,  95,  2, 2),
    ('Samsung Galaxy S24',       '6.2-inch smartphone with 50MP camera and Galaxy AI',     799.00,  70,  3, 5),
    ('Sony LinkBuds S',          'Truly wireless noise cancelling earbuds, 20hr battery',   99.99, 130,  1, 2);
GO

-- ============================================================
-- DISCOUNT (depends on Customer)
-- Personalised voucher codes issued to customers
-- ============================================================
INSERT INTO NM.Discount (customer_id, code, percentage_off, valid_from, valid_to, is_used) VALUES
    (1, 'AMARA10',   10.00, '2024-01-01', '2024-12-31', 1),
    (2, 'JAMES15',   15.00, '2024-03-01', '2024-12-31', 0),
    (3, 'PRIYA20',   20.00, '2024-06-01', '2024-12-31', 1),
    (5, 'CHLOE10',   10.00, '2024-06-01', '2024-12-31', 0),
    (6, 'TARIQ25',   25.00, '2024-11-01', '2024-11-30', 1),
    (8, 'BEN10',     10.00, '2025-01-01', '2025-06-30', 0);
GO

-- ============================================================
-- ORDERS (depends on Customer and Discount)
-- ============================================================
INSERT INTO NM.Orders (customer_id, discount_id, order_date, order_status, total_amount) VALUES
    (1, 1,    '2024-02-14', 'Completed', 251.99),  -- Amara used AMARA10 on headphones
    (2, NULL, '2024-04-05', 'Completed', 1099.00), -- James, no discount
    (3, 3,    '2024-07-20', 'Completed', 879.20),  -- Priya used PRIYA20 on laptop
    (4, NULL, '2024-08-11', 'Completed', 249.99),  -- Lucas, no discount
    (5, NULL, '2024-09-03', 'Completed', 309.98),  -- Chloe, did not use code
    (6, 5,    '2024-11-29', 'Completed', 599.25),  -- Tariq used TARIQ25 (Black Friday)
    (7, NULL, '2024-12-01', 'Completed', 229.00),  -- Nina, no discount
    (8, NULL, '2025-01-10', 'Processing', 79.99),  -- Ben, no discount
    (1, NULL, '2025-02-28', 'Completed', 99.99),   -- Amara second order
    (3, NULL, '2025-03-15', 'Pending',   799.00);  -- Priya second order
GO

-- ============================================================
-- ORDER ITEM (depends on Orders and Product)
-- ============================================================
INSERT INTO NM.OrderItem (order_id, product_id, quantity, unit_price) VALUES
    (1,  1, 1, 279.99),   -- Amara: Sony WH-1000XM5
    (2,  2, 1, 1099.00),  -- James: MacBook Air M3
    (3,  5, 1, 1099.00),  -- Priya: ThinkPad X1 Carbon (discounted at order level)
    (4,  3, 1, 249.99),   -- Lucas: Galaxy Watch 6
    (5,  4, 1, 249.00),   -- Chloe: Bose QC45
    (5,  7, 1, 79.99),    -- Chloe: Logitech MX Master 3S (same order, 2 items)
    (6,  2, 1, 1099.00),  -- Tariq: MacBook Air M3 (discounted at order level)
    (6,  7, 1, 79.99),    -- Tariq: Logitech MX Master 3S
    (7,  8, 1, 229.00),   -- Nina: AirPods Pro 2
    (8,  7, 1, 79.99),    -- Ben: Logitech MX Master 3S
    (9,  10, 1, 99.99),   -- Amara second order: Sony LinkBuds S
    (10, 9, 1, 799.00);   -- Priya second order: Samsung Galaxy S24
GO

-- ============================================================
-- PAYMENT (depends on Orders)
-- One order can have multiple payment records.
-- Order 6 shows a real-world failed-then-succeeded pattern.
-- ============================================================
INSERT INTO NM.Payment (order_id, payment_method, payment_status, payment_amount, payment_date) VALUES
    (1,  'Credit Card', 'Paid',   251.99,  '2024-02-14 10:23:00'),
    (2,  'PayPal',      'Paid',   1099.00, '2024-04-05 14:05:00'),
    (3,  'Credit Card', 'Paid',   879.20,  '2024-07-20 09:11:00'),
    (4,  'Debit Card',  'Paid',   249.99,  '2024-08-11 16:40:00'),
    (5,  'PayPal',      'Paid',   309.98,  '2024-09-03 11:55:00'),
    (6,  'Credit Card', 'Failed', 599.25,  '2024-11-29 08:01:00'),  -- First attempt failed
    (6,  'Debit Card',  'Paid',   599.25,  '2024-11-29 08:07:00'),  -- Retried successfully
    (7,  'Credit Card', 'Paid',   229.00,  '2024-12-01 20:30:00'),
    (8,  'PayPal',      'Paid',   79.99,   '2025-01-10 13:15:00'),
    (9,  'Credit Card', 'Paid',   99.99,   '2025-02-28 17:45:00'),
    (10, 'Credit Card', 'Pending', 799.00, '2025-03-15 10:00:00');
GO
