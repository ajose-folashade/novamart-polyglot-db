"""
NovaMart Polyglot Persistence Database
File: mongo_setup.py

Description:
    Connects to MongoDB, drops and recreates the reviews and
    recommendations collections, then inserts realistic sample
    data covering 4 NovaMart products across multiple categories.

    Product IDs match NovaMart.Product.product_id in SQL Server:
        1  -> Sony WH-1000XM5         (Audio)
        2  -> Apple MacBook Air M3    (Laptops)
        3  -> Samsung Galaxy Watch 6  (Wearables)
        8  -> Apple AirPods Pro 2     (Audio)

Requirements:
    pip install pymongo
"""

import os
from pymongo import MongoClient, DESCENDING
from datetime import datetime
import pprint

os.chdir(os.path.dirname(os.path.abspath(__file__)))

# ------------------------------------------------------------------
# 1. Connect to MongoDB and initialise collections
# ------------------------------------------------------------------
client = MongoClient("mongodb://localhost:27017")
db = client["novamart_db"]
print(f"Connected: {db.name}")

# Drop existing collections so the script is idempotent
db["reviews"].drop()
db["recommendations"].drop()

reviews = db["reviews"]
recommendations = db["recommendations"]
print("Collections reset.\n")


# ------------------------------------------------------------------
# 2. Insert review documents
#    Each document uses nested sub-documents for attribute_ratings
#    (category-specific) and seller_reply (optional).
#    customer_id and product_id reference SQL Server records.
# ------------------------------------------------------------------

review_docs = [

    # ---- Sony WH-1000XM5 (product_id: 1, category: Audio) -------
    {
        "product_id":        1,
        "customer_id":       1,
        "verified_purchase": True,
        "rating":            5,
        "title":             "Best headphones I have ever owned",
        "body":              "The noise cancellation is genuinely impressive. "
                             "I use these on my commute every day and I can "
                             "barely hear the Tube. Battery easily lasts a week.",
        "review_date":       datetime(2024, 3, 10),
        "images":            [
            "https://cdn.novamart.co.uk/reviews/img_001.jpg"
        ],
        "tags":              ["noise-cancelling", "long-battery", "commute"],
        "helpful_votes":     54,
        "attribute_ratings": {
            "sound_quality":      5,
            "noise_cancellation": 5,
            "comfort":            4,
            "battery_life":       5
        },
        "seller_reply": None
    },
    {
        "product_id":        1,
        "customer_id":       5,
        "verified_purchase": True,
        "rating":            4,
        "title":             "Great but slightly tight on larger heads",
        "body":              "Sound quality is excellent and the app controls "
                             "are intuitive. My only complaint is that after "
                             "two hours they feel a bit tight.",
        "review_date":       datetime(2024, 9, 22),
        "images":            [],
        "tags":              ["sound-quality", "app-control", "comfort-issue"],
        "helpful_votes":     28,
        "attribute_ratings": {
            "sound_quality":      5,
            "noise_cancellation": 4,
            "comfort":            3,
            "battery_life":       5
        },
        "seller_reply": {
            "reply_text": "Thank you for your feedback! We recommend trying "
                          "the medium earcup padding for a more comfortable fit.",
            "reply_date": datetime(2024, 9, 25)
        }
    },
    {
        "product_id":        1,
        "customer_id":       7,
        "verified_purchase": True,
        "rating":            5,
        "title":             "Worth every penny",
        "body":              "I was hesitant at the price but after using them "
                             "for a month I cannot imagine going back. "
                             "Multipoint connection works flawlessly.",
        "review_date":       datetime(2024, 12, 5),
        "images":            [
            "https://cdn.novamart.co.uk/reviews/img_002.jpg",
            "https://cdn.novamart.co.uk/reviews/img_003.jpg"
        ],
        "tags":              ["premium", "multipoint", "value"],
        "helpful_votes":     41,
        "attribute_ratings": {
            "sound_quality":      5,
            "noise_cancellation": 5,
            "comfort":            5,
            "battery_life":       4
        },
        "seller_reply": None
    },

    # ---- Apple MacBook Air M3 (product_id: 2, category: Laptops) -
    {
        "product_id":        2,
        "customer_id":       2,
        "verified_purchase": True,
        "rating":            5,
        "title":             "Perfect for students and professionals",
        "body":              "Battery life is extraordinary - I get through a "
                             "full university day without a charger. The M3 "
                             "chip handles everything I throw at it.",
        "review_date":       datetime(2024, 4, 20),
        "images":            [],
        "tags":              ["battery", "performance", "student-friendly"],
        "helpful_votes":     67,
        "attribute_ratings": {
            "performance":  5,
            "battery_life": 5,
            "display":      5,
            "portability":  5
        },
        "seller_reply": None
    },
    {
        "product_id":        2,
        "customer_id":       6,
        "verified_purchase": True,
        "rating":            4,
        "title":             "Excellent machine, limited ports",
        "body":              "The performance is brilliant and the screen is "
                             "beautiful. However only two USB-C ports means "
                             "I need a hub, which is an extra expense.",
        "review_date":       datetime(2024, 12, 3),
        "images":            [
            "https://cdn.novamart.co.uk/reviews/img_004.jpg"
        ],
        "tags":              ["performance", "display", "ports-limited"],
        "helpful_votes":     35,
        "attribute_ratings": {
            "performance":  5,
            "battery_life": 5,
            "display":      5,
            "portability":  4
        },
        "seller_reply": {
            "reply_text": "Thanks for the review! A USB-C hub is available "
                          "in our accessories section at a discounted bundle price.",
            "reply_date": datetime(2024, 12, 6)
        }
    },

    # ---- Samsung Galaxy Watch 6 (product_id: 3, category: Wearables)
    {
        "product_id":        3,
        "customer_id":       4,
        "verified_purchase": True,
        "rating":            4,
        "title":             "Great health tracking, battery could be better",
        "body":              "The sleep and heart rate monitoring is very "
                             "accurate. I compared it to a medical device "
                             "and results were close. Battery lasts about "
                             "1.5 days which I wish was longer.",
        "review_date":       datetime(2024, 8, 30),
        "images":            [],
        "tags":              ["health-tracking", "accurate", "battery-life"],
        "helpful_votes":     22,
        "attribute_ratings": {
            "health_accuracy": 5,
            "battery_life":    3,
            "display":         4,
            "comfort":         4
        },
        "seller_reply": None
    },
    {
        "product_id":        3,
        "customer_id":       3,
        "verified_purchase": True,
        "rating":            5,
        "title":             "Transformed my fitness routine",
        "body":              "The running analysis and body composition "
                             "features are incredibly detailed. I have "
                             "lost 4kg in two months using the guided "
                             "workout programmes.",
        "review_date":       datetime(2025, 1, 14),
        "images":            [
            "https://cdn.novamart.co.uk/reviews/img_005.jpg"
        ],
        "tags":              ["fitness", "weight-loss", "guided-workouts"],
        "helpful_votes":     48,
        "attribute_ratings": {
            "health_accuracy": 5,
            "battery_life":    4,
            "display":         5,
            "comfort":         5
        },
        "seller_reply": None
    },
    {
        "product_id":        3,
        "customer_id":       8,
        "verified_purchase": False,
        "rating":            2,
        "title":             "Returned - not compatible with iPhone",
        "body":              "Only realised after purchase that full "
                             "functionality requires a Samsung phone. "
                             "Works partially with iPhone but you lose "
                             "most of the health features.",
        "review_date":       datetime(2025, 1, 20),
        "images":            [],
        "tags":              ["compatibility", "returned", "iphone-issue"],
        "helpful_votes":     89,
        "attribute_ratings": {
            "health_accuracy": 2,
            "battery_life":    3,
            "display":         4,
            "comfort":         4
        },
        "seller_reply": {
            "reply_text": "We are sorry for the inconvenience. Samsung "
                          "Galaxy Watch 6 is optimised for Samsung Android "
                          "devices. This is now clearly noted on our product page.",
            "reply_date": datetime(2025, 1, 22)
        }
    },

    # ---- Apple AirPods Pro 2 (product_id: 8, category: Audio) ----
    {
        "product_id":        8,
        "customer_id":       7,
        "verified_purchase": True,
        "rating":            5,
        "title":             "Exceptional with iPhone ecosystem",
        "body":              "Adaptive Audio is a game changer - they "
                             "automatically adjust depending on whether "
                             "I am in a quiet office or a noisy street. "
                             "Seamless switching between my iPhone and iPad.",
        "review_date":       datetime(2024, 12, 10),
        "images":            [
            "https://cdn.novamart.co.uk/reviews/img_006.jpg"
        ],
        "tags":              ["adaptive-audio", "apple-ecosystem", "seamless"],
        "helpful_votes":     61,
        "attribute_ratings": {
            "sound_quality":      5,
            "noise_cancellation": 5,
            "comfort":            5,
            "battery_life":       4
        },
        "seller_reply": None
    },
    {
        "product_id":        8,
        "customer_id":       1,
        "verified_purchase": True,
        "rating":            4,
        "title":             "Great but case scratches easily",
        "body":              "Sound quality and ANC are both superb. "
                             "My one frustration is that the white "
                             "charging case picks up scratches after "
                             "just a few weeks in a bag.",
        "review_date":       datetime(2025, 3, 5),
        "images":            [],
        "tags":              ["sound-quality", "case-durability", "anc"],
        "helpful_votes":     19,
        "attribute_ratings": {
            "sound_quality":      5,
            "noise_cancellation": 5,
            "comfort":            4,
            "battery_life":       4
        },
        "seller_reply": None
    },
    {
        "product_id":        8,
        "customer_id":       6,
        "verified_purchase": True,
        "rating":            5,
        "title":             "Best earbuds on the market in 2024",
        "body":              "I compared these directly against the Sony "
                             "LinkBuds S and the Bose QC Earbuds II. "
                             "The AirPods Pro 2 win on ANC and integration. "
                             "Transparency mode sounds completely natural.",
        "review_date":       datetime(2025, 2, 18),
        "images":            [
            "https://cdn.novamart.co.uk/reviews/img_007.jpg",
            "https://cdn.novamart.co.uk/reviews/img_008.jpg"
        ],
        "tags":              ["comparison", "transparency-mode", "best-in-class"],
        "helpful_votes":     73,
        "attribute_ratings": {
            "sound_quality":      5,
            "noise_cancellation": 5,
            "comfort":            5,
            "battery_life":       4
        },
        "seller_reply": None
    },
]

result = reviews.insert_many(review_docs)
print(f"Inserted {len(result.inserted_ids)} review documents.\n")


# ------------------------------------------------------------------
# 3. Insert recommendation documents
#    Pre-computed by the application layer using review similarity.
#    Stored in MongoDB for fast retrieval without recalculation.
# ------------------------------------------------------------------

recommendation_docs = [
    {
        "customer_id":   1,
        "generated_at":  datetime(2025, 3, 10),
        "based_on":      "review_similarity",
        "recommended_products": [
            {
                "product_id":       8,
                "product_name":     "Apple AirPods Pro 2",
                "predicted_rating": 4.9,
                "reason":           "Customers who rated Sony WH-1000XM5 5 stars "
                                    "also highly rated AirPods Pro 2."
            },
            {
                "product_id":       4,
                "product_name":     "Bose QuietComfort 45",
                "predicted_rating": 4.6,
                "reason":           "Frequently purchased alongside Sony "
                                    "noise-cancelling headphones."
            }
        ]
    },
    {
        "customer_id":   2,
        "generated_at":  datetime(2025, 4, 1),
        "based_on":      "purchase_history",
        "recommended_products": [
            {
                "product_id":       7,
                "product_name":     "Logitech MX Master 3S",
                "predicted_rating": 4.8,
                "reason":           "Top-rated accessory among MacBook Air buyers."
            },
            {
                "product_id":       8,
                "product_name":     "Apple AirPods Pro 2",
                "predicted_rating": 4.7,
                "reason":           "Popular bundle with MacBook Air M3."
            }
        ]
    },
    {
        "customer_id":   4,
        "generated_at":  datetime(2025, 2, 28),
        "based_on":      "review_similarity",
        "recommended_products": [
            {
                "product_id":       6,
                "product_name":     "Garmin Forerunner 265",
                "predicted_rating": 4.7,
                "reason":           "Customers interested in fitness tracking "
                                    "rated this wearable highly."
            }
        ]
    }
]

rec_result = recommendations.insert_many(recommendation_docs)
print(f"Inserted {len(rec_result.inserted_ids)} recommendation documents.\n")

# ------------------------------------------------------------------
# 4. Verify counts
# ------------------------------------------------------------------
print(f"Total reviews in collection:         {reviews.count_documents({})}")
print(f"Total recommendations in collection: {recommendations.count_documents({})}")
print("\nSetup complete.")
