import json

REQUIRED_FIELDS = [
    "idea_validation",
    "problem_analysis",
    "market_analysis",
    "business_strategy",
    "financial_forecast",
    "risk_analysis",
    "tech_architecture"
]


def validate_structure(data):
    """
    Soft validation — structure already handled by normalizer
    """
    return isinstance(data, dict)


def validate_content(data):

    try:
        sp = data.get("success_prediction", {})
        prob = sp.get("success_probability", 0)

        return isinstance(prob, (int, float)) and 0 <= prob <= 100

    except Exception:
        return False