# NovaMart Polyglot Persistence Database

A polyglot persistence system designed for NovaMart, a UK-based online electronics retailer. The architecture integrates Microsoft SQL Server and MongoDB, connected through a Python application layer, to handle both structured transactional data and flexible user-generated content within a single system.

---

## Architecture

| Component | Technology | Responsibility |
|---|---|---|
| Relational database | Microsoft SQL Server | Customers, products, orders, payments, discounts |
| Document store | MongoDB | Product reviews, personalised recommendations |
| Application layer | Python (pyodbc, pymongo) | Cross-database joins using shared identifier keys |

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

    BRAND      ||--o{ PRODUCT   : "one brand supplies many products"
    CATEGORY   ||--o{ PRODUCT   : "one category contains many products"
    CUSTOMER   ||--o{ ORDERS    : "one customer places many orders"
    CUSTOMER   ||--o{ DISCOUNT  : "one customer holds many discount codes"
    DISCOUNT   |o--o{ ORDERS    : "a discount code may optionally apply to an order"
    ORDERS     ||--o{ ORDERITEM : "one order contains many order items"
    PRODUCT    ||--o{ ORDERITEM : "one product appears in many order items"
    ORDERS     ||--o{ PAYMENT   : "one order can have many payment records"
```

---

## Repository Structure

```
novamart-polyglot-db/
├── README.md
├── NORMALISATION.md        -- 1NF to 3NF walkthrough with before/after examples
├── sql/
│   ├── ddl.sql             -- Schema definition: 8 tables under the NM schema
│   ├── dml.sql             -- Sample data across all entities
│   └── queries.sql         -- Five-phase scenario queries
├── mongodb/
│   ├── mongo_setup.py      -- Populates reviews and recommendations collections
│   └── mongo_queries.py    -- Query demonstrations: find, aggregate, update, delete
└── app.py                  -- Polyglot bridge: runtime join across SQL Server and MongoDB
```

---

## Key Design Decisions

**Payment modelled as one-to-many with Orders** to support failed payment retries and split payments. The sample data includes an order with a failed Credit Card attempt followed by a successful Debit Card transaction.

**Discount codes linked to Customer rather than Order** to support personalised voucher issuance based on purchase history, connecting the relational and document stores at the business logic level.

**MongoDB selected for reviews** because review attributes vary by product category. Audio reviews capture sound quality and noise cancellation; wearable reviews capture health accuracy and battery life. The document model accommodates this variation without schema changes.

**unit_price stored on OrderItem** rather than referenced from Product, preserving the price at the time of purchase independently of future product price changes.

---

## Running the Project

**Dependencies**
```bash
pip install pymongo pyodbc
```

**SQL Server** — run scripts in order: `ddl.sql`, `dml.sql`, `queries.sql`

**MongoDB**
```bash
python mongodb/mongo_setup.py
python mongodb/mongo_queries.py
```

**Polyglot bridge** — update `SQL_CONNECTION_STRING` in `app.py` to match your SQL Server instance, then:
```bash
python app.py
```

---

## Technologies

Microsoft SQL Server 2019 · MongoDB 6.0 · Python 3.11 · pyodbc · pymongo · Mermaid
