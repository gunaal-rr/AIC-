from services.llm_service import ask_llm


def generate_linkedin_post(data: dict):

    idea = data.get("idea", "")
    analysis = data.get("analysis", {})

    # -----------------------------
    # SAFE DATA EXTRACTION
    # -----------------------------

    validation = analysis.get("idea_validation", {}) or {}
    market = analysis.get("market_analysis", {}) or {}
    strategy = analysis.get("business_strategy", {}) or {}
    success = analysis.get("success_prediction", {}) or {}

    problem = validation.get("problem_statement", "")
    solution = validation.get("solution", "")

    target = market.get("target_customers", "")
    market_size = market.get("market_size", {}) or {}
    tam = market_size.get("TAM", "")

    revenue_model = strategy.get("revenue_model", "")
    success_prob = success.get("success_probability", "")

    # -----------------------------
    # ULTRA-OPTIMIZED PROMPT
    # -----------------------------

    prompt = f"""
You are a top 1% LinkedIn ghostwriter for startup founders.

Write a HIGH-ENGAGEMENT LinkedIn post.

STRICT RULES:
- DO NOT include any intro like "Here is the post"
- DO NOT include "***" or separators
- DO NOT explain anything
- Output ONLY the post
- Keep it SHORT (8–12 lines max)
- Each line must be short (mobile friendly)
- No long paragraphs

CONTEXT:
Startup Idea: {idea}

Problem:
{problem}

Solution:
{solution}

Target Users:
{target}

Market Size (TAM):
{tam}

Business Model:
{revenue_model}

Success Probability:
{success_prob}%

STYLE:
- Founder storytelling voice
- Emotional + sharp
- Simple English
- Natural emojis (max 4–5)
- Make it feel HUMAN (not AI)

STRUCTURE:
Hook (1–2 lines)
Problem (2–3 lines)
Solution (2–3 lines)
Impact (1–2 lines)
CTA (1 line)

END:
- Add 3–5 relevant hashtags

IMPORTANT:
This post represents a FOUNDER sharing their startup idea.
Never mention AI, system, or generator.
"""

    try:
        post = ask_llm(prompt)

        # -----------------------------
        # CLEAN OUTPUT (VERY IMPORTANT)
        # -----------------------------

        post = post.strip().replace('"', '')

        # Remove unwanted AI phrases
        unwanted_phrases = [
            "Here is",
            "Here’s",
            "LinkedIn post",
            "high-engagement",
            "***"
        ]

        for phrase in unwanted_phrases:
            post = post.replace(phrase, "")

        # Remove extra blank lines
        lines = [line.strip() for line in post.split("\n") if line.strip()]
        post = "\n\n".join(lines)

        # -----------------------------
        # ENSURE HASHTAGS
        # -----------------------------

        if "#" not in post:
            post += "\n\n#startup #entrepreneur #innovation #business"

        # Limit length (LinkedIn sweet spot)
        if len(post) > 1200:
            post = post[:1200].rsplit("\n", 1)[0]

        return post

    except Exception:
        return f"""🚀 Exploring a new startup idea: {idea}

Building something exciting in this space.

Would love your thoughts!

#startup #innovation"""