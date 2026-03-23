from pymongo import MongoClient
import os
from datetime import datetime
import logging

from utils.id_utils import get_idea_identity

logger = logging.getLogger("db")

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")

client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000,
    maxPoolSize=50
)

# ✅ Connection check
try:
    client.admin.command("ping")
    logger.info("✅ MongoDB connected successfully")
except Exception as e:
    logger.critical(f"❌ MongoDB connection failed: {e}")
    raise

db = client["ai_startup_saas"]

# Collections
users_collection = db["users"]
ideas_collection = db["ideas"]
cache_collection = db["cache"]
reports_collection = db["reports"]
learning_collection = db["learning"]
feedback_collection = db["feedback"]

# -----------------------------
# INDEXES
# -----------------------------

ideas_collection.create_index("idea_hash", unique=True)
ideas_collection.create_index("user_id")

reports_collection.create_index([
    ("idea_hash", 1),
    ("created_at", -1)
])


def ensure_partial_index(collection, field="idea_hash"):
    indexes = collection.index_information()
    name = f"{field}_1"

    if name in indexes:
        existing = indexes[name]

        if "partialFilterExpression" in existing:
            return

        try:
            collection.drop_index(name)
            logger.info(f"Dropped old index: {name}")
        except Exception as e:
            logger.warning(f"Index drop failed: {e}")

    collection.create_index(
        [(field, 1)],
        name=name,
        unique=True,
        partialFilterExpression={field: {"$exists": True}}
    )


ensure_partial_index(learning_collection)
ensure_partial_index(cache_collection)

feedback_collection.create_index("idea_hash")

# -----------------------------
# IDEAS
# -----------------------------

def save_idea(user_id: str, idea: str, analysis: dict):
    try:
        idea, idea_hash = get_idea_identity(idea)

        ideas_collection.update_one(
            {"idea_hash": idea_hash},
            {
                "$setOnInsert": {
                    "user_id": user_id,
                    "idea": idea,
                    "idea_hash": idea_hash,
                    "analysis": analysis,
                    "created_at": datetime.utcnow()
                },
                "$set": {
                    "updated_at": datetime.utcnow()
                }
            },
            upsert=True
        )

    except Exception:
        logger.exception("save_idea failed")
        raise


def get_user_ideas(user_id: str, limit=20, skip=0):
    try:
        cursor = ideas_collection.find(
            {"user_id": user_id},
            {
                "_id": 0,
                "idea": 1,
                "idea_hash": 1,
                "created_at": 1
            },
            max_time_ms=2000
        ).sort("created_at", -1).skip(skip).limit(limit)

        return list(cursor)

    except Exception:
        logger.exception("get_user_ideas failed")
        return []