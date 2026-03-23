import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from services.llm_safe import safe_llm_call

# NEW — Prompt optimizer (learning system)
from learning.prompt_optimizer import get_optimized_prompt


def compress_sections(data, max_chars=60000):  # increased limit
    result = {}
    total = 0

    for key, value in data.items():
        text = str(value)

        # Only trim extremely large content
        if len(text) > 8000:
            text = text[:8000]

        result[key] = text
        total += len(text)

    return result

# ------------------------------------------------
# CLEAN JSON RESPONSE
# ------------------------------------------------

def clean_json_response(response: str):

    try:
        return json.loads(response)

    except Exception:

        start = response.find("{")
        end = response.rfind("}") + 1

        if start == -1 or end == -1:
            return None

        try:
            return json.loads(response[start:end])
        except Exception:
            return None


# ------------------------------------------------
# JSON REPAIR LAYER
# ------------------------------------------------

def parse_llm_json(response: str):

    data = clean_json_response(response)
    

    if data:
        return data

    # 🔥 STRONGER REPAIR PROMPT
    repair_prompt = f"""
You MUST fix this into STRICT VALID JSON.

Rules:
- ONLY return JSON
- NO explanation
- NO markdown
- FIX all syntax errors
- ENSURE valid structure

Text:
{response}
"""

    repaired = safe_llm_call(repair_prompt,
    model="gemini-2.5-flash-lite")

    data = clean_json_response(repaired)

    if data:
        return data

    # 🔥 FINAL FALLBACK
    return {
        "error": "invalid_json",
        "raw_response": response[:1000]
    }


def normalize_report(data: dict):

    template = {
        "idea_validation": {},
        "problem_analysis": {},
        "market_analysis": {},
        "business_strategy": {},
        "product_roadmap": {},
        "financial_forecast": {},
        "risk_analysis": {},
        "tech_architecture": {},
        "vc_evaluation": {},
        "success_prediction": {
            "success_probability": 50,
            "category": "Moderate"
        }
    }

    if not isinstance(data, dict):
        return template

    for key, default in template.items():
        if key not in data or not isinstance(data[key], dict):
            data[key] = default

    return data

# ------------------------------------------------
# STEP 1 — GENERATE ANALYSIS SKELETON
# ------------------------------------------------

def generate_skeleton(startup_idea: str):

    optimized_prompt = get_optimized_prompt(startup_idea)

    prompt = f"""
{optimized_prompt}

Create a structured OUTLINE for analyzing this startup.

Return JSON only.

{{
"problem_analysis": "",
"market_analysis": "",
"business_strategy": "",
"product_roadmap": "",
"financial_forecast": "",
"risk_analysis": "",
"tech_architecture": "",
"vc_evaluation": ""
}}
"""

    response = safe_llm_call(prompt,
    model="gemini-2.5-flash")

    return parse_llm_json(response)


# ------------------------------------------------
# STEP 2 — EXPAND SINGLE SECTION
# ------------------------------------------------

def expand_section(startup_idea: str, section_name: str, outline: str):

    prompt = f"""
You are a senior venture capital analyst.

Startup Idea:
{startup_idea}

Section:
{section_name}

Outline:
{outline}

Write a VERY DETAILED startup analysis.

Requirements:
•500-800 words
• Clear structured paragraphs
• Real-world examples
• bullet points when useful
• include realistic numbers if relevant
• Actionable insights
• venture capital style insights
• avoid generic startup advice
"""

    return safe_llm_call(prompt,
    model="gemini-2.5-flash")


# ------------------------------------------------
# STEP 3 — PARALLEL EXPANSION
# ------------------------------------------------

def expand_all_sections(startup_idea: str, skeleton: dict, depth="full"):

    expanded = {}

    with ThreadPoolExecutor(max_workers=4) as executor:

        futures = {
            executor.submit(
                expand_section,
                startup_idea,
                section,
                outline
            ): section
            for section, outline in skeleton.items()
        }

        for future in as_completed(futures):

            section = futures[future]

            try:
                expanded[section] = future.result()

            except Exception:
                expanded[section] = skeleton[section]

    return expanded


# ------------------------------------------------
# STEP 4 — FINAL REPORT SYNTHESIS
# ------------------------------------------------

def synthesize_report(startup_idea: str, expanded_sections: dict):
    compressed = compress_sections(expanded_sections)

    prompt = f"""
You are an elite AI startup accelerator used by top venture capital firms.

CRITICAL INSTRUCTION:

Use the expanded sections as the PRIMARY content source.

DO NOT summarize or reduce detail.
DO NOT rewrite into generic content.
You MUST return STRICT VALID JSON.

Instead:
- Extract and structure the content into JSON
- Preserve depth, examples, and insights
- Keep explanations detailed and meaningful

FAILURE CONDITIONS:
- If output is not valid JSON → system will reject it
- If missing fields → system will reject it

Rules:
- No explanations
- No markdown
- JSON only
- No text outside JSON
- Output must start with {{
- Output must end with }}

Startup Idea:
{startup_idea}

Expanded Sections:
{json.dumps(compressed)}

IMPORTANT RULES

• VC scores must be integers between 1 and 10
• Success probability must be between 40 and 90
• Provide detailed explanations for each section
• Each section should contain meaningful insights

Return JSON using the schema below.

{{
"idea_validation": {{
"executive_summary": "",
"problem_statement": "",
"solution": "",
"feasibility_analysis": "",
"innovation_score": 0,
"strengths": [],
"weaknesses": [],
"final_verdict": ""
}},

"problem_analysis": {{
"problem_severity": "",
"who_experiences_it": "",
"current_solutions": [],
"why_current_solutions_fail": "",
"why_now_is_the_right_time": ""
}},

"market_analysis": {{
"target_customers": "",
"market_size": {{
"TAM": "",
"SAM": "",
"SOM": ""
}},
"competition_matrix": [],
"market_trends": [],
"growth_projection": [10,15,22,30,40]
}},

"business_strategy": {{
"value_proposition": "",
"revenue_model": "",
"pricing_strategy": "",
"go_to_market_strategy": "",
"customer_acquisition_channels": [],
"unit_economics": {{
"CAC": "",
"LTV": "",
"payback_period": ""
}},
"kpis": []
}},

"product_roadmap": {{
"phase_1_mvp": "",
"phase_2_product_market_fit": "",
"phase_3_growth": "",
"phase_4_scale": ""
}},

"financial_forecast": {{
"revenue_projection": {{
"year1": "",
"year2": "",
"year3": ""
}},
"cac": "",
"ltv": "",
"gross_margin": "",
"cost_drivers": [],
"profitability_outlook": ""
}},

"risk_analysis": {{
"technical_risks": "",
"market_risks": "",
"financial_risks": "",
"legal_risks": "",
"operational_risks": "",
"mitigation_plan": ""
}},

"tech_architecture": {{
"frontend_stack": "",
"backend_stack": "",
"database": "",
"ai_models": "",
"cloud_infrastructure": "",
"data_pipeline": "",
"security": "",
"scalability_strategy": "",
"architecture_diagram_description": ""
}},

"vc_evaluation": {{
"market_potential": 0,
"product_innovation": 0,
"scalability": 0,
"risk_level": 0,
"investment_recommendation": ""
}},

"success_prediction": {{
"success_probability": 0,
"category": ""
}}
}}
"""

    response = safe_llm_call(prompt,
    model="gemini-2.5-pro")

    data = parse_llm_json(response)
    
    if not data or "error" in data:
        data = {}

    # ✅ ALWAYS FIX STRUCTURE
    data = normalize_report(data)

    # fallback safeguards
    data.setdefault("success_prediction", {})
    data["success_prediction"].setdefault("success_probability", 60)
    data["success_prediction"].setdefault("category", "Moderate")

    return data


# ------------------------------------------------
# MAIN ANALYSIS ENGINE
# ------------------------------------------------

def compressed_analysis(startup_idea: str):

    # ❌ CACHE REMOVED — handled in orchestrator

    # STEP 1 — skeleton
    skeleton = generate_skeleton(startup_idea)

    if not skeleton:
        return {"error": "Skeleton generation failed"}

    # STEP 2 — expand sections
    expanded_sections = expand_all_sections(startup_idea, skeleton)

    # STEP 3 — synthesis
    data = synthesize_report(startup_idea, expanded_sections)


    return data