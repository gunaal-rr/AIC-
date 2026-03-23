from typing import Dict
from datetime import datetime
import logging

from services.db import learning_collection
from learning.pattern_analyzer import analyze_patterns
from learning.feedback_engine import record_analysis_feedback
from utils.id_utils import get_idea_identity

logger = logging.getLogger("learning_manager")


def update_learning(idea: str, report: Dict) -> Dict:
    """
    Production-grade learning system.

    Responsibilities:
    1. Extract patterns from AI output
    2. Store patterns in MongoDB
    3. Store feedback dataset (optional)
    """

    try:
        # ---------------------------------
        # STEP 0 — VALIDATION
        # ---------------------------------
        if not idea or not idea.strip():
            logger.warning("Invalid idea input")
            return {}

        if not isinstance(report, dict):
            logger.warning("Invalid report format")
            return {}

        # ---------------------------------
        # STEP 1 — NORMALIZE + HASH
        # ---------------------------------
        idea, idea_hash = get_idea_identity(idea)

        # ---------------------------------
        # STEP 2 — PATTERN ANALYSIS
        # ---------------------------------
        try:
            patterns = analyze_patterns(report)
        except Exception as e:
            logger.warning(f"Pattern analysis failed: {e}")
            return {}

        if not patterns:
            logger.warning("No patterns extracted")
            return {}

        # ---------------------------------
        # STEP 3 — STORE LEARNING (SAFE UPSERT)
        # ---------------------------------
        result = learning_collection.update_one(
            {"idea_hash": idea_hash},
            {
                "$set": {
                    "idea": idea,
                    "idea_hash": idea_hash,
                    "patterns": patterns,
                    "updated_at": datetime.utcnow()
                },
                "$setOnInsert": {
                    "created_at": datetime.utcnow()
                }
            },
            upsert=True
        )

        logger.info(
            f"🧠 Learning updated | matched={result.matched_count} "
            f"modified={result.modified_count}"
        )

        # ---------------------------------
        # STEP 4 — OPTIONAL DATASET STORAGE
        # ---------------------------------
        try:
            record_analysis_feedback(
                idea=idea,
                report=report
            )
        except Exception as e:
            logger.warning(f"Feedback storage failed: {e}")

        return {"patterns": patterns}

    except Exception as e:
        logger.exception("Learning system failed")
        return {}