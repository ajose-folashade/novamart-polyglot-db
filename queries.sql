-- ============================================================
-- NovaMart Polyglot Persistence Database
-- File: queries.sql
-- Description: Scenario-based SQL queries simulating NovaMart
--              operations across five phases of a promotional
--              sales event (Black Friday).
-- ============================================================

/* ============================================================
   PHASE 1: PRE-SALE PREPARATION
   SQL features: UPDATE, DELETE, JOIN, SUM, GROUP BY, HAVING
   ============================================================ */

-- 1.1 Apply a Black Friday 15% discount to all Audio products
--     priced above £100
UPDATE NM.Product
SET    price = ROUND(price * 0.85, 2)
WHERE  category_id = (SELECT category_id FROM NM.Category WHERE category_name = 'Audio')
AND    price > 100.00;

-- 1.2 Identify VIP customers who have spent more than £500 in total
--     (excluding cancelled orders) for early access notifications
SELECT
    c.full_name                      AS CustomerName,
    c.email                          AS ContactEmail,
    SUM(o.total_amount)              AS TotalSpent
FROM  NM.Customer AS c
JOIN  NM.Orders   AS o ON c.customer_id = o.customer_id
WHERE o.order_status != 'Cancelled'
GROUP BY c.full_name, c.email
HAVING SUM(o.total_amount) > 500.00
ORDER BY TotalSpent DESC;

-- 1.3 Remove expired, unused discount codes before the new
--     promotional codes are issued
DELETE FROM NM.Discount
WHERE  is_used   = 0
AND    valid_to  < CAST(GETDATE() AS DATE);


/* ============================================================
   PHASE 2: CUSTOMER DISCOVERY
   SQL features: SELECT DISTINCT, TOP, WHERE, BETWEEN, LIKE, IN
   ============================================================ */

-- 2.1 Find the top 5 distinct Audio and Wearable products
--     priced between £80 and £300 (budget-conscious customers)
SELECT DISTINCT TOP 5
    p.product_name,
    p.price,
    c.category_name
FROM  NM.Product  AS p
JOIN  NM.Category AS c ON p.category_id = c.category_id
WHERE c.category_name IN ('Audio', 'Wearables')
AND   p.price BETWEEN 80.00 AND 300.00
ORDER BY p.price ASC;

-- 2.2 Search for laptop products matching a keyword
--     (simulates a customer using the search bar)
SELECT
    p.product_name,
    b.brand_name,
    p.price,
    p.stock_qty
FROM  NM.Product AS p
JOIN  NM.Brand   AS b ON p.brand_id = b.brand_id
WHERE p.product_name LIKE '%MacBook%'
   OR p.product_name LIKE '%ThinkPad%';

-- 2.3 Find all customers who joined in 2024 and have not yet
--     placed an order (potential re-engagement targets)
SELECT
    c.full_name,
    c.email,
    c.join_date
FROM  NM.Customer AS c
WHERE YEAR(c.join_date) = 2024
AND   c.customer_id NOT IN (
          SELECT DISTINCT customer_id FROM NM.Orders
      );


/* ============================================================
   PHASE 3: ORDER PROCESSING
   SQL features: INSERT, subqueries, referential integrity
   ============================================================ */

-- 3.1 A new customer places an order for a Sony WH-1000XM5
--     and an Apple AirPods Pro 2 on Black Friday
INSERT INTO NM.Orders (customer_id, discount_id, order_date, order_status, total_amount)
VALUES (5, NULL, '2025-11-28', 'Completed', 508.99);

INSERT INTO NM.OrderItem (order_id, product_id, quantity, unit_price)
VALUES
    (SCOPE_IDENTITY(), 1, 1, 279.99),
    (SCOPE_IDENTITY(), 8, 1, 229.00);

-- 3.2 Record payment for the new order
INSERT INTO NM.Payment (order_id, payment_method, payment_status, payment_amount, payment_date)
VALUES (SCOPE_IDENTITY(), 'Credit Card', 'Paid', 508.99, '2025-11-28 09:15:00');

-- 3.3 Verify the order was correctly recorded with full details
SELECT
    o.order_id                        AS OrderID,
    c.full_name                       AS CustomerName,
    p.product_name                    AS Product,
    oi.quantity                       AS Qty,
    oi.unit_price                     AS UnitPrice,
    o.order_status                    AS Status,
    pay.payment_method                AS PaymentMethod,
    pay.payment_status                AS PaymentStatus
FROM  NM.Orders    AS o
JOIN  NM.Customer  AS c   ON o.customer_id   = c.customer_id
JOIN  NM.OrderItem AS oi  ON o.order_id      = oi.order_id
JOIN  NM.Product   AS p   ON oi.product_id   = p.product_id
JOIN  NM.Payment   AS pay ON o.order_id      = pay.order_id
WHERE o.order_date = '2025-11-28'
AND   pay.payment_status = 'Paid';


/* ============================================================
   PHASE 4: INVENTORY AND STOCK MANAGEMENT
   SQL features: UPDATE, subquery, CASE
   ============================================================ */

-- 4.1 Reduce stock for all products sold during Black Friday
UPDATE NM.Product
SET    stock_qty = stock_qty - oi.quantity
FROM   NM.Product   AS p
JOIN   NM.OrderItem AS oi ON p.product_id   = oi.product_id
JOIN   NM.Orders    AS o  ON oi.order_id    = o.order_id
WHERE  o.order_date = '2025-11-28';

-- 4.2 Flag products that are running low on stock (under 20 units)
SELECT
    p.product_name,
    b.brand_name,
    p.stock_qty,
    CASE
        WHEN p.stock_qty = 0  THEN 'Out of Stock'
        WHEN p.stock_qty < 10 THEN 'Critical'
        WHEN p.stock_qty < 20 THEN 'Low'
        ELSE                       'OK'
    END AS StockStatus
FROM  NM.Product AS p
JOIN  NM.Brand   AS b ON p.brand_id = b.brand_id
WHERE p.stock_qty < 20
ORDER BY p.stock_qty ASC;


/* ============================================================
   PHASE 5: POST-SALE ANALYTICS
   SQL features: COUNT, AVG, MIN, MAX, ROUND, CAST, GROUP BY
   ============================================================ */

-- 5.1 Black Friday performance summary: total orders, revenue,
--     average order value, largest and smallest orders
SELECT
    COUNT(order_id)                          AS TotalOrders,
    CAST(SUM(total_amount)  AS DECIMAL(10,2)) AS TotalRevenue,
    CAST(AVG(total_amount)  AS DECIMAL(10,2)) AS AverageOrderValue,
    CAST(MIN(total_amount)  AS DECIMAL(10,2)) AS SmallestOrder,
    CAST(MAX(total_amount)  AS DECIMAL(10,2)) AS LargestOrder
FROM  NM.Orders
WHERE order_date = '2025-11-28';

-- 5.2 Best-selling products by total units sold across all orders
SELECT
    p.product_name,
    b.brand_name,
    c.category_name,
    SUM(oi.quantity)                        AS UnitsSold,
    CAST(SUM(oi.quantity * oi.unit_price) AS DECIMAL(10,2)) AS TotalRevenue
FROM  NM.OrderItem AS oi
JOIN  NM.Product   AS p ON oi.product_id  = p.product_id
JOIN  NM.Brand     AS b ON p.brand_id     = b.brand_id
JOIN  NM.Category  AS c ON p.category_id  = c.category_id
GROUP BY p.product_name, b.brand_name, c.category_name
ORDER BY UnitsSold DESC, TotalRevenue DESC;

-- 5.3 Payment method breakdown: how customers prefer to pay
SELECT
    payment_method,
    COUNT(*)                                   AS TotalTransactions,
    CAST(SUM(payment_amount) AS DECIMAL(10,2)) AS TotalProcessed,
    CAST(AVG(payment_amount) AS DECIMAL(10,2)) AS AverageTransaction
FROM  NM.Payment
WHERE payment_status = 'Paid'
GROUP BY payment_method
ORDER BY TotalProcessed DESC;

-- 5.4 Discount code effectiveness: compare average spend
--     between customers who used a code vs those who did not
SELECT
    CASE
        WHEN o.discount_id IS NOT NULL THEN 'Used Discount Code'
        ELSE                                'No Discount Code'
    END                                            AS CustomerType,
    COUNT(o.order_id)                              AS TotalOrders,
    CAST(AVG(o.total_amount) AS DECIMAL(10,2))     AS AvgOrderValue,
    CAST(SUM(o.total_amount) AS DECIMAL(10,2))     AS TotalRevenue
FROM  NM.Orders AS o
WHERE o.order_status != 'Cancelled'
GROUP BY
    CASE
        WHEN o.discount_id IS NOT NULL THEN 'Used Discount Code'
        ELSE                                'No Discount Code'
    END;
