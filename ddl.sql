-- ============================================================
-- NovaMart Polyglot Persistence Database
-- File: ddl.sql
-- Description: Schema definition for the NovaMart RDBMS
--              (Microsoft SQL Server)
-- ============================================================

-- Create schema
IF NOT EXISTS (SELECT * FROM sys.schemas WHERE name = 'NM')
BEGIN
    EXEC('CREATE SCHEMA NM');
END
GO

-- ============================================================
-- Drop tables in reverse dependency order (if they exist)
-- ============================================================
IF OBJECT_ID('NM.Payment',   'U') IS NOT NULL DROP TABLE NM.Payment;
IF OBJECT_ID('NM.OrderItem', 'U') IS NOT NULL DROP TABLE NM.OrderItem;
IF OBJECT_ID('NM.Orders',    'U') IS NOT NULL DROP TABLE NM.Orders;
IF OBJECT_ID('NM.Discount',  'U') IS NOT NULL DROP TABLE NM.Discount;
IF OBJECT_ID('NM.Product',   'U') IS NOT NULL DROP TABLE NM.Product;
IF OBJECT_ID('NM.Customer',  'U') IS NOT NULL DROP TABLE NM.Customer;
IF OBJECT_ID('NM.Category',  'U') IS NOT NULL DROP TABLE NM.Category;
IF OBJECT_ID('NM.Brand',     'U') IS NOT NULL DROP TABLE NM.Brand;
GO

-- ============================================================
-- BRAND
-- Stores electronics manufacturer information.
-- One brand can have many products (one-to-many with Product).
-- ============================================================
CREATE TABLE NM.Brand (
    brand_id         INT           IDENTITY(1,1) PRIMARY KEY,
    brand_name       VARCHAR(80)   NOT NULL,
    country_of_origin VARCHAR(60)  NOT NULL
);
GO

-- ============================================================
-- CATEGORY
-- Product classification (e.g. Laptops, Audio, Wearables).
-- One category can have many products (one-to-many with Product).
-- ============================================================
CREATE TABLE NM.Category (
    category_id   INT          IDENTITY(1,1) PRIMARY KEY,
    category_name VARCHAR(60)  NOT NULL,
    description   VARCHAR(255) NOT NULL
);
GO

-- ============================================================
-- CUSTOMER
-- Registered NovaMart user accounts.
-- One customer can place many orders (one-to-many with Orders).
-- One customer can hold many discount codes (one-to-many with Discount).
-- ============================================================
CREATE TABLE NM.Customer (
    customer_id INT           IDENTITY(1,1) PRIMARY KEY,
    full_name   VARCHAR(100)  NOT NULL,
    email       VARCHAR(100)  NOT NULL UNIQUE,
    phone       VARCHAR(20)   NULL,
    join_date   DATE          NOT NULL DEFAULT GETDATE()
);
GO

-- ============================================================
-- PRODUCT
-- Individual electronics items available for purchase.
-- Many-to-many with Orders (resolved via OrderItem).
-- ============================================================
CREATE TABLE NM.Product (
    product_id   INT            IDENTITY(1,1) PRIMARY KEY,
    product_name VARCHAR(150)   NOT NULL,
    description  VARCHAR(500)   NOT NULL,
    price        DECIMAL(10,2)  NOT NULL,
    stock_qty    INT            NOT NULL DEFAULT 0,
    brand_id     INT            NULL,
    category_id  INT            NULL,
    CONSTRAINT FK_Product_Brand    FOREIGN KEY (brand_id)
        REFERENCES NM.Brand(brand_id)
        ON UPDATE CASCADE
        ON DELETE SET NULL,
    CONSTRAINT FK_Product_Category FOREIGN KEY (category_id)
        REFERENCES NM.Category(category_id)
        ON UPDATE CASCADE
        ON DELETE SET NULL
);
GO

-- ============================================================
-- DISCOUNT
-- Personalised promotional codes issued per customer.
-- One customer can have many discount codes (one-to-many).
-- ============================================================
CREATE TABLE NM.Discount (
    discount_id     INT           IDENTITY(1,1) PRIMARY KEY,
    customer_id     INT           NOT NULL,
    code            VARCHAR(20)   NOT NULL UNIQUE,
    percentage_off  DECIMAL(5,2)  NOT NULL,
    valid_from      DATE          NOT NULL,
    valid_to        DATE          NOT NULL,
    is_used         BIT           NOT NULL DEFAULT 0,
    CONSTRAINT FK_Discount_Customer FOREIGN KEY (customer_id)
        REFERENCES NM.Customer(customer_id)
        ON UPDATE CASCADE
        ON DELETE NO ACTION
);
GO

-- ============================================================
-- ORDERS
-- Customer purchase transactions.
-- discount_id is nullable - a customer may checkout without a code.
-- One customer can have many orders (one-to-many).
-- ============================================================
CREATE TABLE NM.Orders (
    order_id      INT            IDENTITY(1,1) PRIMARY KEY,
    customer_id   INT            NOT NULL,
    discount_id   INT            NULL,
    order_date    DATE           NOT NULL DEFAULT GETDATE(),
    order_status  VARCHAR(20)    NOT NULL DEFAULT 'Pending',
    total_amount  DECIMAL(10,2)  NOT NULL,
    CONSTRAINT FK_Orders_Customer FOREIGN KEY (customer_id)
        REFERENCES NM.Customer(customer_id)
        ON UPDATE CASCADE
        ON DELETE NO ACTION,
    CONSTRAINT FK_Orders_Discount FOREIGN KEY (discount_id)
        REFERENCES NM.Discount(discount_id)
        ON UPDATE NO ACTION
        ON DELETE SET NULL
);
GO

-- ============================================================
-- ORDER ITEM
-- Junction table resolving the many-to-many relationship
-- between Orders and Product.
-- One order can contain many products; one product can appear
-- in many orders.
-- unit_price is stored at time of purchase to preserve
-- historical pricing even if Product.price changes later.
-- ============================================================
CREATE TABLE NM.OrderItem (
    order_item_id INT           IDENTITY(1,1) PRIMARY KEY,
    order_id      INT           NOT NULL,
    product_id    INT           NOT NULL,
    quantity      INT           NOT NULL DEFAULT 1,
    unit_price    DECIMAL(10,2) NOT NULL,
    CONSTRAINT FK_OrderItem_Order   FOREIGN KEY (order_id)
        REFERENCES NM.Orders(order_id)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    CONSTRAINT FK_OrderItem_Product FOREIGN KEY (product_id)
        REFERENCES NM.Product(product_id)
        ON UPDATE CASCADE
        ON DELETE NO ACTION,
    CONSTRAINT UQ_OrderItem UNIQUE (order_id, product_id)
);
GO

-- ============================================================
-- PAYMENT
-- Payment records linked to orders.
-- One order can have many payment records to support retried
-- and split payments, reflecting real-world transaction behaviour.
-- ============================================================
CREATE TABLE NM.Payment (
    payment_id      INT            IDENTITY(1,1) PRIMARY KEY,
    order_id        INT            NOT NULL,
    payment_method  VARCHAR(30)    NOT NULL,
    payment_status  VARCHAR(20)    NOT NULL DEFAULT 'Pending',
    payment_amount  DECIMAL(10,2)  NOT NULL,
    payment_date    DATETIME       NOT NULL DEFAULT GETDATE(),
    CONSTRAINT FK_Payment_Order FOREIGN KEY (order_id)
        REFERENCES NM.Orders(order_id)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);
GO
