from services.llm_service import ask_llm
from typing import Dict
import json


def run_refiner_agent(results: Dict, critique: str) -> Dict:

    prompt = f"""
You are a senior venture capital analyst.

Improve the following startup analysis using the critique.

IMPORTANT RULES:
- Return ONLY valid JSON
- Do NOT include explanations
- Maintain the SAME JSON structure
- Improve weak sections
- Fix unrealistic assumptions
- Strengthen financial and market analysis

Original Analysis:
{json.dumps(results)}

Critique:
{critique}
"""

    improved = ask_llm(prompt)

    # ---------------------------------
    # TRY TO PARSE IMPROVED JSON
    # ---------------------------------

    try:
        improved_json = json.loads(improved)

        # If parsing works, return improved structure
        return improved_json

    except Exception:

        # If LLM fails to produce JSON, keep original results
        return results