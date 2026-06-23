# Normalisation Walkthrough

This document demonstrates how the NovaMart relational database
schema was derived through the three normal forms. Each stage
identifies a specific data anomaly and shows how it is resolved
by restructuring the data.

---

## Starting Point: Unnormalised Form (UNF)

Imagine all NovaMart order data stored in a single flat table:

| order_id | customer_name | customer_email | order_date | products | brand | category | total |
|---|---|---|---|---|---|---|---|
| 101 | Amara Osei | amara@email.com | 2024-02-14 | Sony WH-1000XM5, Apple AirPods Pro 2 | Sony, Apple | Audio, Audio | £508.99 |
| 102 | James Whitfield | james@email.com | 2024-04-05 | Apple MacBook Air M3 | Apple | Laptops | £1099.00 |

**Problems:**
- The `products`, `brand`, and `category` columns contain multiple values in a single cell (repeating groups).
- There is no single-valued primary key that uniquely identifies each row when multiple products are present.

---

## First Normal Form (1NF)

**Rule:** Every column must contain atomic (single) values. No repeating groups.

**Action:** Each product in an order is given its own row. A composite key of `(order_id, product_id)` uniquely identifies each row.

| order_id | customer_name | customer_email | order_date | product_id | product_name | brand_name | category_name | unit_price | total_amount |
|---|---|---|---|---|---|---|---|---|---|
| 101 | Amara Osei | amara@email.com | 2024-02-14 | 1 | Sony WH-1000XM5 | Sony | Audio | £279.99 | £508.99 |
| 101 | Amara Osei | amara@email.com | 2024-02-14 | 8 | Apple AirPods Pro 2 | Apple | Audio | £229.00 | £508.99 |
| 102 | James Whitfield | james@email.com | 2024-04-05 | 2 | Apple MacBook Air M3 | Apple | Laptops | £1099.00 | £1099.00 |

**Result:** All values are atomic. The table is in 1NF.

**Remaining problem:** `customer_name` and `customer_email` depend only on `order_id`, not on the full composite key `(order_id, product_id)`. This is a partial dependency.

---

## Second Normal Form (2NF)

**Rule:** Every non-key attribute must depend on the **whole** primary key, not just part of it.

**Action:** Separate the data into three tables. Attributes that depend only on `order_id` move to an `Orders` table. Attributes that depend only on `product_id` move to a `Product` table. The junction table `OrderItem` retains only attributes that genuinely depend on both.

**Orders table** (key: `order_id`):

| order_id | customer_id | order_date | total_amount |
|---|---|---|---|
| 101 | 1 | 2024-02-14 | £508.99 |
| 102 | 2 | 2024-04-05 | £1099.00 |

**Product table** (key: `product_id`):

| product_id | product_name | brand_name | category_name | price |
|---|---|---|---|---|
| 1 | Sony WH-1000XM5 | Sony | Audio | £279.99 |
| 2 | Apple MacBook Air M3 | Apple | Laptops | £1099.00 |
| 8 | Apple AirPods Pro 2 | Apple | Audio | £229.00 |

**OrderItem table** (key: `order_id + product_id`):

| order_id | product_id | quantity | unit_price |
|---|---|---|---|
| 101 | 1 | 1 | £279.99 |
| 101 | 8 | 1 | £229.00 |
| 102 | 2 | 1 | £1099.00 |

**Result:** All partial dependencies are removed. The schema is in 2NF.

**Remaining problem:** In the Product table, `brand_name` and `category_name` depend on `brand_id` and `category_id` respectively — not directly on `product_id`. This is a transitive dependency. If Sony changes its name, every Sony product row must be updated individually, risking update anomalies.

---

## Third Normal Form (3NF)

**Rule:** No non-key attribute should depend on another non-key attribute (no transitive dependencies).

**Action:** Extract `Brand` and `Category` into their own lookup tables. The `Product` table stores only `brand_id` and `category_id` as foreign keys.

**Brand table** (key: `brand_id`):

| brand_id | brand_name | country_of_origin |
|---|---|---|
| 1 | Sony | Japan |
| 2 | Apple | United States |
| 3 | Samsung | South Korea |

**Category table** (key: `category_id`):

| category_id | category_name | description |
|---|---|---|
| 1 | Laptops | Portable personal computers |
| 2 | Audio | Headphones, earbuds, speakers |
| 3 | Wearables | Smartwatches and fitness trackers |

**Product table** (key: `product_id`):

| product_id | product_name | price | stock_qty | brand_id | category_id |
|---|---|---|---|---|---|
| 1 | Sony WH-1000XM5 | £279.99 | 85 | 1 | 2 |
| 2 | Apple MacBook Air M3 | £1099.00 | 40 | 2 | 1 |
| 8 | Apple AirPods Pro 2 | £229.00 | 95 | 2 | 2 |

**Result:** All transitive dependencies are removed. Any update to a brand name requires changing exactly one row in the Brand table. The schema is in 3NF.

---

## Summary

| Normal Form | Problem Addressed | Action Taken |
|---|---|---|
| 1NF | Repeating groups (multiple products per cell) | One product per row; composite key on OrderItem |
| 2NF | Partial dependencies (customer data depending only on order_id) | Separated Orders, Product, and OrderItem tables |
| 3NF | Transitive dependencies (brand_name depending on brand_id not product_id) | Extracted Brand and Category as separate lookup tables |

The final schema consists of eight tables: Brand, Category, Customer, Product, Discount, Orders, OrderItem, and Payment. This structure eliminates redundancy, prevents update anomalies, and supports consistent data across all NovaMart transactions.
