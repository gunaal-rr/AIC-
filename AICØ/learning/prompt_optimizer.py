from services.db import learning_collection
from learning.pattern_analyzer import analyze_patterns
from utils.id_utils import get_idea_identity


# -----------------------------
# BASE PROMPT (CORE SYSTEM PROMPT)
# -----------------------------
BASE_PROMPT = """
You are a world-class venture capital analyst.

Analyze the following startup idea in a structured, investor-grade format.

Focus on:
- Problem clarity
- Market size and opportunity
- Business model strength
- Scalability potential
- Risks and execution challenges

Startup Idea:
{idea}
"""


# -----------------------------
# FETCH LEARNED PROMPT (DB)
# -----------------------------
def get_learned_prompt(idea: str):
    try:
        idea, idea_hash = get_idea_identity(idea)

        data = learning_collection.find_one({"idea_hash": idea_hash})

        if data and "optimized_prompt" in data:
            return data["optimized_prompt"]

    except Exception as e:
        print(f"❌ Learning DB fetch failed: {e}")

    return None


# -----------------------------
# BUILD PATTERN-ENHANCED PROMPT
# -----------------------------
def build_pattern_prompt(idea: str):

    try:
        # normalize idea (important)
        idea, _ = get_idea_identity(idea)

        patterns = analyze_patterns()

        if not patterns:
            return None

        keywords = patterns.get("top_keywords", [])

        keyword_text = (
            ", ".join([k[0] for k in keywords])
            if keywords else "general technology startups"
        )

        return BASE_PROMPT + f"""

Historical high-performing startup analyses indicate strong traction in:

{keyword_text}

Incorporate these insights when evaluating this idea.
"""

    except Exception as e:
        print(f"❌ Pattern analysis failed: {e}")
        return None


# -----------------------------
# MAIN OPTIMIZER FUNCTION
# -----------------------------
def get_optimized_prompt(idea: str) -> str:

    try:
        # normalize once at entry point
        idea, _ = get_idea_identity(idea)

        # ---------------------------------
        # STEP 1 — TRY DB LEARNED PROMPT
        # ---------------------------------
        learned_prompt = get_learned_prompt(idea)

        if learned_prompt:
            return learned_prompt

        # ---------------------------------
        # STEP 2 — TRY PATTERN-BASED PROMPT
        # ---------------------------------
        pattern_prompt = build_pattern_prompt(idea)

        if pattern_prompt:
            return pattern_prompt.format(idea=idea)

        # ---------------------------------
        # STEP 3 — FALLBACK (SAFE DEFAULT)
        # ---------------------------------
        return BASE_PROMPT.format(idea=idea)

    except Exception as e:
        print(f"❌ Prompt optimizer failed: {e}")

        # ultimate fallback
        return BASE_PROMPT.format(idea=idea)