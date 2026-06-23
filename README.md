# NovaMart Polyglot Persistence Database

A portfolio project demonstrating a **polyglot persistence** architecture
for NovaMart, a fictional UK-based online electronics retailer. The system
combines **Microsoft SQL Server** for structured transactional data and
**MongoDB** for flexible customer reviews and personalised recommendations,
with a **Python application layer** bridging the two databases using shared
identifier keys.

---

## Project Overview

NovaMart sells electronics products (laptops, headphones, smartwatches,
gaming peripherals) to customers worldwide. During high-traffic events
such as Black Friday, a single-database architecture struggles to serve
both reliable financial transactions and high-volume, semi-structured
review content simultaneously. This project addresses that limitation
through polyglot persistence.

| Database | Role |
|---|---|
| Microsoft SQL Server | Customers, products, orders, payments, discounts (ACID-compliant) |
| MongoDB | Product reviews, personalised recommendations (flexible schema) |
| Python (`app.py`) | Application layer joining both databases at runtime |

---

## Entity Relationship Diagram

```mermaid
erDiagram
    BRAND {
        int brand_id PK
        varchar brand_name
        varchar country_of_origin
    }

    CATEGORY {
        int category_id PK
        varchar category_name
        varchar description
    }

    CUSTOMER {
        int customer_id PK
        varchar full_name
        varchar email
        varchar phone
        date join_date
    }

    PRODUCT {
        int product_id PK
        varchar product_name
        varchar description
        decimal price
        int stock_qty
        int brand_id FK
        int category_id FK
    }

    DISCOUNT {
        int discount_id PK
        int customer_id FK
        varchar code
        decimal percentage_off
        date valid_from
        date valid_to
        bit is_used
    }

    ORDERS {
        int order_id PK
        int customer_id FK
        int discount_id FK
        date order_date
        varchar order_status
        decimal total_amount
    }

    ORDERITEM {
        int order_item_id PK
        int order_id FK
        int product_id FK
        int quantity
        decimal unit_price
    }

    PAYMENT {
        int payment_id PK
        int order_id FK
        varchar payment_method
        varchar payment_status
        decimal payment_amount
        datetime payment_date
    }

    BRAND      ||--o{ PRODUCT    : "one brand supplies many products"
    CATEGORY   ||--o{ PRODUCT    : "one category contains many products"
    CUSTOMER   ||--o{ ORDERS     : "one customer places many orders"
    CUSTOMER   ||--o{ DISCOUNT   : "one customer holds many discount codes"
    DISCOUNT   |o--o{ ORDERS     : "a discount code may optionally apply to an order"
    ORDERS     ||--o{ ORDERITEM  : "one order contains many order items"
    PRODUCT    ||--o{ ORDERITEM  : "one product appears in many order items"
    ORDERS     ||--o{ PAYMENT    : "one order can have many payment records"
```

> Payment is modelled as one-to-many with Orders to support retried and
> split payments, reflecting real-world transaction behaviour.

---

## Polyglot Data Flow

```
Customer
   |
   | submits review / requests recommendations / places order
   v
Python Application Layer  (pyodbc + pymongo)
   |                    |
   | reads/writes        | reads/writes
   v                    v
SQL Server             MongoDB
(customers,            (reviews,
 products,              recommendations)
 orders,
 payments,
 discounts)
```

The application layer joins data across both databases using shared
`customer_id` and `product_id` keys. For example, when a customer views
a product page, SQL Server supplies the price and stock level while
MongoDB supplies the reviews — merged in Python before being returned.

---

## Repository Structure

```
novamart-polyglot-db/
├── README.md             ← This file: ERD, overview, setup instructions
├── NORMALISATION.md      ← Full 1NF → 3NF walkthrough with examples
├── sql/
│   ├── ddl.sql           ← CREATE TABLE statements (8 tables, NM schema)
│   ├── dml.sql           ← Sample data: 7 brands, 5 categories, 8 customers,
│   │                        10 products, 6 discounts, 10 orders, 12 order
│   │                        items, 11 payment records
│   └── queries.sql       ← 5-phase scenario queries (pre-sale → analytics)
├── mongodb/
│   ├── mongo_setup.py    ← Insert 12 reviews across 4 products + 3 recommendations
│   └── mongo_queries.py  ← 9 query demonstrations (find, aggregate, update, delete)
└── app.py                ← Polyglot bridge: SQL + MongoDB cross-database join
```

---

## Setup Instructions

### Prerequisites

- Microsoft SQL Server (2019 or later) with SSMS
- MongoDB Community Edition (6.0 or later)
- Python 3.9+
- ODBC Driver 17 for SQL Server

### Install Python dependencies

```bash
pip install pymongo pyodbc
```

### 1. Set up SQL Server

Open SSMS and run the SQL scripts in order:

```sql
-- Step 1: Create schema and tables
-- Run: sql/ddl.sql

-- Step 2: Insert sample data
-- Run: sql/dml.sql

-- Step 3: Run scenario queries (optional, for exploration)
-- Run: sql/queries.sql
```

### 2. Set up MongoDB

Start MongoDB, then run:

```bash
python mongodb/mongo_setup.py
```

This inserts 12 review documents across 4 products and 3 recommendation
documents. It is idempotent — safe to run multiple times.

To explore the MongoDB queries:

```bash
python mongodb/mongo_queries.py
```

### 3. Run the polyglot bridge

Update the `SQL_CONNECTION_STRING` variable in `app.py` to match your
SQL Server instance, then run:

```bash
python app.py
```

This demonstrates three cross-database scenarios:
1. **Product page view** — SQL product details + MongoDB reviews merged
2. **Customer profile** — SQL order history + MongoDB recommendations merged
3. **Post-purchase review** — SQL purchase verification + MongoDB review write

---

## Design Decisions

**Why SQL Server for transactional data?**
Orders, payments, and inventory require ACID guarantees. A failed payment
must not leave the database in a partial state. SQL Server enforces
referential integrity through primary and foreign key constraints, and
supports complex multi-table joins for analytical reporting.

**Why MongoDB for reviews and recommendations?**
Customer reviews vary significantly by product category. An audio product
review captures sound quality and noise cancellation ratings; a wearable
review captures health accuracy and battery life. MongoDB's document model
stores each review with its category-specific nested attributes without
requiring schema changes. It also scales horizontally to handle review
volumes during peak traffic without affecting the transactional database.

**Why one-to-many for Payment?**
Real e-commerce systems encounter failed payment attempts, retried
transactions, and split payments. Modelling Payment as one-to-many with
Orders (rather than one-to-one) accurately reflects this behaviour. Order 6
in the sample data illustrates a failed Credit Card attempt followed by a
successful Debit Card retry.

**Why personalised Discount codes?**
Linking Discount to Customer (rather than applying codes at the basket
level only) allows NovaMart to issue targeted vouchers to specific
customers based on their purchase history and review behaviour — connecting
the SQL and MongoDB data meaningfully at the business logic level.

---

## Normalisation

See [NORMALISATION.md](NORMALISATION.md) for a full walkthrough showing
how the schema was derived from an unnormalised flat table through 1NF,
2NF, and 3NF, with before-and-after examples at each stage.

---

## Technologies Used

- Microsoft SQL Server 2019
- MongoDB 6.0
- Python 3.11 (`pymongo`, `pyodbc`)
- Mermaid (ERD diagram)
