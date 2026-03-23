from services.llm_service import ask_llm
from typing import Dict


def run_critic_agent(results: Dict) -> str:

    prompt = f"""
You are a venture capital analyst reviewing a startup report.

Identify weaknesses, risks, and unrealistic assumptions.

Startup Analysis:
{results}

Provide a structured critique covering:

• market assumptions
• competitive threats
• financial realism
• scalability risks
"""

    return ask_llm(prompt)