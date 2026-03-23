from services.llm_service import ask_llm
from services.pdf.idea_title_generator import generate_startup_headline

import json
import re


# --------------------------------------------------
# 🎯 LAYOUT SELECTOR
# --------------------------------------------------

def choose_layout(idea: str) -> str:

    idea_lower = idea.lower()

    if any(x in idea_lower for x in ["marketplace", "platform"]):
        return "workflow"

    if any(x in idea_lower for x in ["ai", "app", "saas", "tool"]):
        return "product_focus"

    if any(x in idea_lower for x in ["health", "climate", "farmer", "education"]):
        return "emotional_story"

    if any(x in idea_lower for x in ["data", "analytics", "dashboard"]):
        return "data_visual"

    return "split_screen"


# --------------------------------------------------
# 🧠 JSON SAFE PARSER (CRITICAL)
# --------------------------------------------------

def safe_parse_json(response: str):

        if not response:
            raise Exception("Empty response from LLM")

        # -----------------------------
        # STEP 1: Direct parse
        # -----------------------------
        try:
            return json.loads(response)
        except:
            pass

        # -----------------------------
        # STEP 2: Extract JSON block
        # -----------------------------
        try:
            start = response.find("{")
            end = response.rfind("}") + 1

            if start != -1 and end != -1:
                json_str = response[start:end]
                return json.loads(json_str)
        except:
            pass

        # -----------------------------
        # STEP 3: Regex extraction
        # -----------------------------
        try:
            match = re.search(r"\{.*\}", response, re.DOTALL)
            if match:
                return json.loads(match.group())
        except:
            pass

        # -----------------------------
        # STEP 4: LLM repair fallback
        # -----------------------------
        repair_prompt = f"""
    Fix this into VALID JSON only.

    Rules:
    - No explanation
    - Only JSON
    - Must be parseable

    Text:
    {response}
    """

        try:
            repaired = ask_llm(repair_prompt)
            return json.loads(repaired)
        except:
            raise Exception("Invalid JSON from visual strategy")


# --------------------------------------------------
# 🧠 VISUAL STRATEGY GENERATION (IMPROVED)
# --------------------------------------------------

def generate_visual_strategy(data: dict):

    idea = data.get("idea", "")
    analysis = data.get("analysis", {})

    problem = analysis.get("idea_validation", {}).get("problem_statement", "")
    solution = analysis.get("idea_validation", {}).get("solution", "")
    market = analysis.get("market_analysis", {}).get("target_customers", "")

    headline = generate_startup_headline(idea)
    layout = choose_layout(idea)

    prompt = f"""
You are a world-class creative director.

Create a VISUAL STRATEGY for a LinkedIn infographic.

Startup Idea:
{idea}

Problem:
{problem}

Solution:
{solution}

Target Users:
{market}

Headline:
{headline}

Layout Type:
{layout}

---

Return STRICT JSON:

{{
"layout": "{layout}",
"headline": "{headline}",
"main_visual": "",
"supporting_elements": "",
"product_visual": "",
"background": "",
"design_style": "cinematic, premium, startup-style"
}}

---

Rules:
- Fill all fields properly
- Be specific and visual
- No explanations
- JSON only
"""

    response = ask_llm(prompt)

    return safe_parse_json(response)


# --------------------------------------------------
# 🎨 STRATEGY → IMAGE PROMPT (IMPROVED)
# --------------------------------------------------

def convert_to_image_prompt(strategy_json):

    # Ensure string format
    if isinstance(strategy_json, dict):
        strategy_text = json.dumps(strategy_json, indent=2)
    else:
        strategy_text = str(strategy_json)

    prompt = f"""
Convert this VISUAL STRATEGY into a HIGH-END image generation prompt.

Rules:
- 1:1 ratio
- ultra realistic
- cinematic lighting
- minimal text (headline only)
- no clutter
- strong focal point

Strategy:
{strategy_text}

Return ONLY the prompt.
"""

    return ask_llm(prompt)