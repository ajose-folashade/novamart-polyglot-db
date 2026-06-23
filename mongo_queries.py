"""
NovaMart Polyglot Persistence Database
File: mongo_queries.py

Description:
    Demonstrates MongoDB query capabilities on the NovaMart
    reviews and recommendations collections.

    Run mongo_setup.py first to populate the collections.

Requirements:
    pip install pymongo
"""

import os
from pymongo import MongoClient, DESCENDING
import pprint

os.chdir(os.path.dirname(os.path.abspath(__file__)))

client = MongoClient("mongodb://localhost:27017")
db = client["novamart_db"]
reviews = db["reviews"]
recommendations = db["recommendations"]

pp = pprint.PrettyPrinter(indent=2)

print("=" * 60)
print("NovaMart MongoDB Query Demonstration")
print("=" * 60)


# ------------------------------------------------------------------
# QUERY 1: Retrieve all reviews for a product, sorted by helpfulness
# ------------------------------------------------------------------
print("\n--- Q1: Reviews for Sony WH-1000XM5 (product_id=1), "
      "most helpful first ---")

cursor = reviews.find(
    {"product_id": 1},
    {"title": 1, "rating": 1, "helpful_votes": 1, "_id": 0}
).sort("helpful_votes", DESCENDING)

for doc in cursor:
    print(f"  [rating: {doc['rating']}] {doc['title']} "
          f"| {doc['helpful_votes']} helpful votes")


# ------------------------------------------------------------------
# QUERY 2: Filter verified reviews rated 4+ sorted by helpfulness
# ------------------------------------------------------------------
print("\n--- Q2: Verified reviews rated 4 or above, all products ---")

cursor = reviews.find(
    {"verified_purchase": True, "rating": {"$gte": 4}},
    {"title": 1, "rating": 1, "helpful_votes": 1,
     "product_id": 1, "_id": 0}
).sort("helpful_votes", DESCENDING)

for doc in cursor:
    print(f"  Product {doc['product_id']} | "
          f"[rating: {doc['rating']}] {doc['title']} "
          f"| {doc['helpful_votes']} helpful votes")


# ------------------------------------------------------------------
# QUERY 3: Average rating and review count per product (aggregation)
# ------------------------------------------------------------------
print("\n--- Q3: Average rating per product ---")

pipeline = [
    {"$group": {
        "_id":            "$product_id",
        "average_rating": {"$avg": "$rating"},
        "review_count":   {"$sum": 1}
    }},
    {"$sort": {"average_rating": DESCENDING}}
]

for stat in reviews.aggregate(pipeline):
    print(f"  product_id={stat['_id']} | "
          f"avg_rating={round(stat['average_rating'], 2)} | "
          f"reviews={stat['review_count']}")


# ------------------------------------------------------------------
# QUERY 4: Top-rated products with at least 2 reviews
#           and average rating above 4.0
# ------------------------------------------------------------------
print("\n--- Q4: Top-rated products (avg > 4.0, min 2 reviews) ---")

pipeline = [
    {"$group": {
        "_id":              "$product_id",
        "average_rating":   {"$avg": "$rating"},
        "review_count":     {"$sum": 1},
        "total_helpful":    {"$sum": "$helpful_votes"}
    }},
    {"$match": {
        "average_rating": {"$gt": 4.0},
        "review_count":   {"$gte": 2}
    }},
    {"$sort": {"average_rating": DESCENDING}}
]

for stat in reviews.aggregate(pipeline):
    print(f"  product_id={stat['_id']} | "
          f"avg={round(stat['average_rating'], 2)} | "
          f"reviews={stat['review_count']} | "
          f"total helpful votes={stat['total_helpful']}")


# ------------------------------------------------------------------
# QUERY 5: Reviews that include images (media-rich feedback)
# ------------------------------------------------------------------
print("\n--- Q5: Reviews containing images ---")

cursor = reviews.find(
    {"images": {"$exists": True, "$not": {"$size": 0}}},
    {"product_id": 1, "title": 1, "images": 1, "_id": 0}
)

for doc in cursor:
    print(f"  Product {doc['product_id']} | {doc['title']} "
          f"| {len(doc['images'])} image(s)")


# ------------------------------------------------------------------
# QUERY 6: Products with strong engagement
#           (verified reviews, high avg rating, and high helpful votes)
# ------------------------------------------------------------------
print("\n--- Q6: Products with strong customer engagement ---")

pipeline = [
    {"$match": {"verified_purchase": True}},
    {"$group": {
        "_id":              "$product_id",
        "avg_rating":       {"$avg": "$rating"},
        "verified_count":   {"$sum": 1},
        "avg_helpful":      {"$avg": "$helpful_votes"}
    }},
    {"$match": {
        "avg_rating":     {"$gte": 4.0},
        "verified_count": {"$gte": 2}
    }},
    {"$sort": {"avg_helpful": DESCENDING}}
]

for stat in reviews.aggregate(pipeline):
    print(f"  product_id={stat['_id']} | "
          f"avg_rating={round(stat['avg_rating'], 2)} | "
          f"verified_reviews={stat['verified_count']} | "
          f"avg_helpful_votes={round(stat['avg_helpful'], 1)}")


# ------------------------------------------------------------------
# QUERY 7: Update - add a seller reply to an unanswered review
# ------------------------------------------------------------------
print("\n--- Q7: Add seller reply to an unanswered Sony review ---")

from datetime import datetime

update_result = reviews.update_one(
    {
        "product_id":  1,
        "customer_id": 7,
        "seller_reply": None
    },
    {
        "$set": {
            "seller_reply": {
                "reply_text": "Thank you so much for your kind words! "
                              "We are delighted the multipoint connection "
                              "is working well for you.",
                "reply_date": datetime(2024, 12, 8)
            }
        }
    }
)
print(f"  Modified {update_result.modified_count} document(s).")


# ------------------------------------------------------------------
# QUERY 8: Delete - remove unverified low-rated reviews
# ------------------------------------------------------------------
print("\n--- Q8: Remove unverified reviews rated 2 or below ---")

delete_result = reviews.delete_many(
    {"verified_purchase": False, "rating": {"$lte": 2}}
)
print(f"  Deleted {delete_result.deleted_count} document(s).")


# ------------------------------------------------------------------
# QUERY 9: Retrieve recommendations for a customer
# ------------------------------------------------------------------
print("\n--- Q9: Personalised recommendations for customer_id=1 ---")

rec = recommendations.find_one({"customer_id": 1})
if rec:
    print(f"  Based on: {rec['based_on']}")
    for item in rec["recommended_products"]:
        print(f"  -> {item['product_name']} "
              f"(predicted rating: {item['predicted_rating']}) "
              f"| {item['reason']}")

print("\n" + "=" * 60)
print("All queries complete.")
print("=" * 60)
