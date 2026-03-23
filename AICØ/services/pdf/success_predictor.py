import random

def calculate_startup_success(data):

    idea_score = data.get("innovation_score", 7)
    market_score = data.get("market_score", 7)
    tech_score = data.get("tech_score", 7)
    risk_score = data.get("risk_score", 5)

    score = (
        idea_score * 0.3 +
        market_score * 0.3 +
        tech_score * 0.25 -
        risk_score * 0.15
    )

    probability = max(min(score * 10, 95), 5)

    return {
        "success_probability": round(probability,2),
        "category": categorize(probability)
    }


def categorize(prob):

    if prob > 75:
        return "High Potential Startup"

    elif prob > 55:
        return "Moderate Potential"

    else:
        return "High Risk Startup"