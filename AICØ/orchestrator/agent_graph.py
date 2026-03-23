from typing import Dict, Optional
import logging
from fastapi import HTTPException

from services.compressed_llm import compressed_analysis
from services.response_validator import validate_structure, validate_content

from agents.critic_agent import run_critic_agent
from agents.refiner_agent import run_refiner_agent

from services.cache_db import load_cache, save_cache
from services.db import save_idea, ideas_collection
from services.llm_safe import safe_llm_call

from utils.lock_manager import get_lock, release_lock
from utils.id_utils import get_idea_identity


from learning.learning_manager import update_learning

logger = logging.getLogger("agent_graph")


def run_agent_graph(startup_idea: str, user_id: Optional[str] = None) -> Dict:

    try:
        # STEP 0 — Normalize
        startup_idea, idea_hash = get_idea_identity(startup_idea)

        # STEP 1 — Lock
        lock = get_lock(idea_hash)

        if not lock.acquire(timeout=30):
            raise HTTPException(status_code=429, detail="System busy")

        try:
            # STEP 2 — Existing DB check
            existing = ideas_collection.find_one({"idea_hash": idea_hash})

            if existing and "analysis" in existing:
                logger.info("⚡ Existing result")
                return existing["analysis"]

            # STEP 3 — Cache (first)
            cached = load_cache(startup_idea)

            if cached:
                logger.info("⚡ Cache hit")

                if user_id:
                    save_idea(user_id, startup_idea, cached)

                return cached

            # STEP 4 — Cache (second check)
            cached = load_cache(startup_idea)

            if cached:
                logger.info("⚡ Cache hit after lock")
                return cached

            # STEP 5 — LLM
            logger.info("🚀 Running SAFE LLM")

            try:
                results = compressed_analysis(startup_idea)

            except Exception as e:
                logger.error(f"LLM failed completely: {e}")

                return {
                    "status": "fallback",
                    "message": "AI is busy, try again later",
                    "idea": startup_idea
                }
                

            # STEP 7 — Critic + Refiner
            critique = run_critic_agent(results)
            results = run_refiner_agent(results, critique)

            # STEP 8 — Content validation
            if not validate_content(results):
                critique = run_critic_agent(results)
                results = run_refiner_agent(results, critique)

            # STEP 9 — Cache save
            try:
                save_cache(startup_idea, results)
            except Exception:
                logger.exception("Cache save failed")

            # STEP 10 — DB save
            if user_id:
                try:
                    save_idea(user_id, startup_idea, results)
                except Exception:
                    logger.exception("Idea save failed")

            # STEP 11 — Learning
            try:
                update_learning(startup_idea, results)
            except Exception:
                logger.warning("Learning failed")

            return results

        finally:
            lock.release()
            release_lock(idea_hash)

    except HTTPException:
        raise

    except Exception as e:
        logger.exception("Pipeline failed")

        return {
            "error": "Pipeline failed",
            "details": str(e)
        }