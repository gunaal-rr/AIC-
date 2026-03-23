from typing import Dict, List
from services.db import learning_collection


# -----------------------------
# ANALYZE CURRENT RESULT
# -----------------------------
def analyze_result_patterns(result: dict) -> Dict:

    patterns = []

    try:
        market = result.get("market_analysis", {})
        strategy = result.get("business_strategy", {})
        success = result.get("success_prediction", {}).get("success_probability", 0)

        if market:
            patterns.append("market_analysis")

        if strategy:
            patterns.append("business_strategy")

        if success > 70:
            patterns.append("high_success")

        return {
            "result_patterns": patterns,
            "success_score": success
        }

    except Exception:
        return {
            "result_patterns": [],
            "success_score": 0
        }


# -----------------------------
# ANALYZE HISTORICAL DATA (FIXED → MongoDB)
# -----------------------------
def analyze_historical_patterns() -> Dict:

    reports = list(
        learning_collection.find({}, {"idea": 1, "score": 1}).limit(100)
    )

    if not reports:
        return {
            "average_success": 0.0,
            "top_keywords": []
        }

    keyword_frequency: Dict[str, int] = {}
    scores: List[float] = []

    for r in reports:

        idea = r.get("idea", "")
        score = r.get("score", 0)

        try:
            scores.append(float(score))
        except:
            continue

        for word in idea.lower().split():

            if len(word) < 4:
                continue

            keyword_frequency[word] = keyword_frequency.get(word, 0) + 1

    avg_success = sum(scores) / len(scores) if scores else 0

    top_keywords = sorted(
        keyword_frequency.items(),
        key=lambda x: x[1],
        reverse=True
    )[:10]

    return {
        "average_success": avg_success,
        "top_keywords": top_keywords
    }


# -----------------------------
# MAIN PATTERN ANALYZER
# -----------------------------
def analyze_patterns(result: dict = None) -> Dict:
    """
    Unified pattern analyzer:
    Combines real-time + historical learning
    """

    try:
        historical = analyze_historical_patterns()

        if result:
            real_time = analyze_result_patterns(result)
        else:
            real_time = {
                "result_patterns": [],
                "success_score": 0
            }

        return {
            "average_success": historical.get("average_success", 0),
            "top_keywords": historical.get("top_keywords", []),
            "result_patterns": real_time.get("result_patterns", []),
            "success_score": real_time.get("success_score", 0)
        }

    except Exception as e:
        print("Pattern analysis failed:", e)

        return {
            "average_success": 0,
            "top_keywords": [],
            "result_patterns": [],
            "success_score": 0
        }