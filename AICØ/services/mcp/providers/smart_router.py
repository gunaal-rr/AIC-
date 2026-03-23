from services.mcp.providers.model_router import (
    get_reasoning_models,
    get_fastest_fast_models
)

KEYWORDS = [
    "analysis",
    "financial",
    "strategy",
    "architecture",
    "investor",
    "risk",
]


def estimate_complexity(prompt: str):

    text = prompt.lower()
    words = len(text.split())

    if words > 1200:
        return "high"

    for kw in KEYWORDS:
        if kw in text:
            return "high"

    if words > 400:
        return "medium"

    return "low"


def choose_model(prompt: str):

    level = estimate_complexity(prompt)

    if level == "high":
        return get_reasoning_models()[0]

    if level == "medium":
        return get_fastest_fast_models()[0]

    return get_fastest_fast_models()[1]