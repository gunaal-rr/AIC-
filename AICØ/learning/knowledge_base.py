from typing import Dict
from datetime import datetime
import logging

from services.db import learning_collection
from utils.idea_utils import generate_idea_hash

logger = logging.getLogger("knowledge_base")


def save_report(idea: str, report: Dict, score: float, metadata: Dict = None) -> None:

    try:
        idea_hash = generate_idea_hash(idea)

        learning_collection.update_one(
            {"idea_hash": idea_hash},
            {
                "$set": {
                    "idea": idea,
                    "report": report,
                    "score": score,
                    "metadata": metadata or {},
                    "updated_at": datetime.utcnow()
                },
                "$setOnInsert": {
                    "created_at": datetime.utcnow()
                }
            },
            upsert=True
        )

        logger.info("✅ Learning DB updated")

    except Exception as e:
        logger.error(f"Failed to save report: {e}")