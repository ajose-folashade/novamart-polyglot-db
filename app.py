"""
NovaMart Polyglot Persistence Database
File: app.py

Description:
    Demonstrates polyglot persistence by connecting to both
    Microsoft SQL Server (via pyodbc) and MongoDB (via pymongo)
    simultaneously. The Python application layer acts as the
    bridge between the two databases, joining structured
    transactional data with flexible review data using shared
    customer_id and product_id keys.

    Three scenarios are demonstrated:
        1. Product page view: fetch product details from SQL,
           retrieve its reviews from MongoDB, merge and display.
        2. Customer profile: fetch order history from SQL,
           retrieve personalised recommendations from MongoDB.
        3. Post-purchase: write a new review to MongoDB and
           verify_purchase flag using SQL order data.

Requirements:
    pip install pymongo pyodbc

    Update SQL_CONNECTION_STRING below to match your SQL Server
    instance before running.
"""

import os
import pyodbc
from pymongo import MongoClient
from datetime import datetime
import pprint

os.chdir(os.path.dirname(os.path.abspath(__file__)))

pp = pprint.PrettyPrinter(indent=2)

# ------------------------------------------------------------------
# Configuration - update SQL_CONNECTION_STRING for your environment
# ------------------------------------------------------------------
SQL_CONNECTION_STRING = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=NovaMart;"
    "Trusted_Connection=yes;"
    # For SQL Server Authentication, replace the line above with:
    # "UID=your_username;"
    # "PWD=your_password;"
)

MONGO_URI = "mongodb://localhost:27017"


# ------------------------------------------------------------------
# Helper: connect to both databases
# ------------------------------------------------------------------
def connect():
    sql_conn = pyodbc.connect(SQL_CONNECTION_STRING)
    mongo_client = MongoClient(MONGO_URI)
    mongo_db = mongo_client["novamart_db"]
    print("Connected to SQL Server and MongoDB.\n")
    return sql_conn, mongo_db


# ------------------------------------------------------------------
# SCENARIO 1: Product Page View
#
# A customer opens a product page. The application fetches:
#   - Product name, price, stock (SQL Server)
#   - Reviews sorted by helpfulness (MongoDB)
# The results are merged into a single response object.
# ------------------------------------------------------------------
def get_product_page(sql_conn, mongo_db, product_id: int) -> dict:
    print("=" * 60)
    print(f"SCENARIO 1: Product page view — product_id={product_id}")
    print("=" * 60)

    # Step 1: Fetch product details from SQL Server
    cursor = sql_conn.cursor()
    cursor.execute("""
        SELECT
            p.product_id,
            p.product_name,
            p.description,
            p.price,
            p.stock_qty,
            b.brand_name,
            c.category_name
        FROM  NM.Product  AS p
        JOIN  NM.Brand    AS b ON p.brand_id    = b.brand_id
        JOIN  NM.Category AS c ON p.category_id = c.category_id
        WHERE p.product_id = ?
    """, product_id)

    row = cursor.fetchone()
    if not row:
        print(f"  Product {product_id} not found in SQL Server.")
        return {}

    product_data = {
        "product_id":    row.product_id,
        "product_name":  row.product_name,
        "description":   row.description,
        "price":         float(row.price),
        "stock_qty":     row.stock_qty,
        "brand":         row.brand_name,
        "category":      row.category_name
    }

    print(f"\n  [SQL] {product_data['product_name']} "
          f"| £{product_data['price']:.2f} "
          f"| {product_data['stock_qty']} in stock")

    # Step 2: Fetch reviews from MongoDB
    reviews_col = mongo_db["reviews"]
    mongo_reviews = list(
        reviews_col.find(
            {"product_id": product_id},
            {"title": 1, "rating": 1, "helpful_votes": 1,
             "verified_purchase": 1, "body": 1, "_id": 0}
        ).sort("helpful_votes", -1).limit(3)
    )

    print(f"\n  [MongoDB] Top {len(mongo_reviews)} review(s):")
    for r in mongo_reviews:
        verified = "Verified" if r["verified_purchase"] else "Unverified"
        print(f"    [rating: {r['rating']}] {r['title']} "
              f"| {r['helpful_votes']} helpful votes | {verified}")

    # Step 3: Merge into a single response (polyglot join)
    page_response = {**product_data, "top_reviews": mongo_reviews}
    return page_response


# ------------------------------------------------------------------
# SCENARIO 2: Customer Profile
#
# A customer views their account. The application fetches:
#   - Order history and total spend (SQL Server)
#   - Personalised recommendations (MongoDB)
# ------------------------------------------------------------------
def get_customer_profile(sql_conn, mongo_db, customer_id: int) -> dict:
    print("\n" + "=" * 60)
    print(f"SCENARIO 2: Customer profile — customer_id={customer_id}")
    print("=" * 60)

    # Step 1: Fetch customer and order history from SQL Server
    cursor = sql_conn.cursor()
    cursor.execute("""
        SELECT
            c.full_name,
            c.email,
            COUNT(o.order_id)       AS total_orders,
            SUM(o.total_amount)     AS total_spent
        FROM  NM.Customer AS c
        LEFT JOIN NM.Orders AS o
               ON c.customer_id = o.customer_id
              AND o.order_status != 'Cancelled'
        WHERE c.customer_id = ?
        GROUP BY c.full_name, c.email
    """, customer_id)

    row = cursor.fetchone()
    if not row:
        print(f"  Customer {customer_id} not found.")
        return {}

    customer_data = {
        "full_name":    row.full_name,
        "email":        row.email,
        "total_orders": row.total_orders,
        "total_spent":  float(row.total_spent) if row.total_spent else 0.0
    }

    print(f"\n  [SQL] {customer_data['full_name']} "
          f"| {customer_data['total_orders']} order(s) "
          f"| £{customer_data['total_spent']:.2f} total spent")

    # Step 2: Fetch recommendations from MongoDB
    recs_col = mongo_db["recommendations"]
    rec_doc = recs_col.find_one({"customer_id": customer_id})

    recommendations_data = []
    if rec_doc:
        print(f"\n  [MongoDB] Recommendations "
              f"(based on: {rec_doc['based_on']}):")
        for item in rec_doc["recommended_products"]:
            print(f"    -> {item['product_name']} "
                  f"| predicted rating: {item['predicted_rating']} "
                  f"| {item['reason']}")
            recommendations_data.append(item)
    else:
        print("  [MongoDB] No recommendations found yet.")

    profile = {**customer_data, "recommendations": recommendations_data}
    return profile


# ------------------------------------------------------------------
# SCENARIO 3: Post-Purchase Review Submission
#
# After delivery, a customer submits a review. The application:
#   1. Checks SQL Server to confirm the customer purchased the product
#   2. Sets verified_purchase=True if confirmed
#   3. Writes the review document to MongoDB
# ------------------------------------------------------------------
def submit_review(sql_conn, mongo_db,
                  customer_id: int, product_id: int,
                  rating: int, title: str, body: str,
                  tags: list) -> None:
    print("\n" + "=" * 60)
    print(f"SCENARIO 3: Review submission — "
          f"customer_id={customer_id}, product_id={product_id}")
    print("=" * 60)

    # Step 1: Verify purchase in SQL Server
    cursor = sql_conn.cursor()
    cursor.execute("""
        SELECT COUNT(*) AS purchase_count
        FROM  NM.OrderItem AS oi
        JOIN  NM.Orders    AS o ON oi.order_id    = o.order_id
        WHERE o.customer_id  = ?
        AND   oi.product_id  = ?
        AND   o.order_status = 'Completed'
    """, customer_id, product_id)

    row = cursor.fetchone()
    verified = (row.purchase_count > 0) if row else False

    print(f"\n  [SQL] Purchase verified: {verified}")

    # Step 2: Write review to MongoDB with verified flag
    reviews_col = mongo_db["reviews"]
    new_review = {
        "product_id":        product_id,
        "customer_id":       customer_id,
        "verified_purchase": verified,
        "rating":            rating,
        "title":             title,
        "body":              body,
        "review_date":       datetime.utcnow(),
        "images":            [],
        "tags":              tags,
        "helpful_votes":     0,
        "attribute_ratings": {},
        "seller_reply":      None
    }

    result = reviews_col.insert_one(new_review)
    print(f"  [MongoDB] Review inserted | _id={result.inserted_id} "
          f"| verified_purchase={verified}")


# ------------------------------------------------------------------
# Main: run all three scenarios
# ------------------------------------------------------------------
if __name__ == "__main__":
    sql_conn, mongo_db = connect()

    try:
        # Scenario 1: product page for Sony WH-1000XM5
        get_product_page(sql_conn, mongo_db, product_id=1)

        # Scenario 2: customer profile for Amara Osei
        get_customer_profile(sql_conn, mongo_db, customer_id=1)

        # Scenario 3: submit a new review
        submit_review(
            sql_conn, mongo_db,
            customer_id=2,
            product_id=1,
            rating=4,
            title="Solid headphones, great for working from home",
            body="I use these during long video calls and they "
                 "block out background noise very effectively.",
            tags=["work-from-home", "calls", "noise-cancelling"]
        )

    finally:
        sql_conn.close()
        print("\nConnections closed.")
