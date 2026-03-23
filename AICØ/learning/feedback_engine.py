from typing import Dict
from datetime import datetime
import logging

from learning.knowledge_base import save_report
from utils.idea_utils import generate_idea_hash

logger = logging.getLogger("feedback_engine")


def record_analysis_feedback(idea: str, report: Dict) -> None:
    """
    Stores startup analysis into learning dataset
    (time-aware, non-duplicate-safe handled in knowledge_base)
    """

    if not isinstance(report, dict):
        logger.warning("Invalid report format")
        return

    try:
        success_data = report.get("success_prediction", {})
        score = success_data.get("success_probability", 50)

        try:
            score = float(score)
        except Exception:
            score = 50.0

        idea_hash = generate_idea_hash(idea)

        save_report(
            idea=idea,
            report=report,
            score=score,
            metadata={
                "idea_hash": idea_hash,
                "timestamp": datetime.utcnow().isoformat()
            }
        )

        logger.info("✅ Feedback stored in learning dataset")

    except Exception as e:
        logger.error(f"Feedback engine failed: {e}")