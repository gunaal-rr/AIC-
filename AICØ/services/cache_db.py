from datetime import datetime, timedelta
from services.db import cache_collection
from utils.id_utils import get_idea_identity

CACHE_TTL = timedelta(minutes=30)

def load_cache(idea: str):
    idea, idea_hash = get_idea_identity(idea)

    data = cache_collection.find_one({"idea_hash": idea_hash})

    if not data:
        return None

    if datetime.utcnow() - data["created_at"] > CACHE_TTL:
        return None

    return data.get("analysis")


def save_cache(idea: str, analysis: dict):
    idea, idea_hash = get_idea_identity(idea)

    cache_collection.update_one(
        {"idea_hash": idea_hash},
        {
            "$set": {
                "idea": idea,
                "idea_hash": idea_hash,
                "analysis": analysis,
                "created_at": datetime.utcnow()
            }
        },
        upsert=True
    )