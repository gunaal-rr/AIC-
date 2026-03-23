from services.llm_service import ask_llm


def clean_headline(text: str) -> str:

    if not text:
        return ""

    text = text.replace('"', '').replace("'", "")
    text = text.replace("\n", " ").strip()

    words = text.split()
    return " ".join(words[:10]).strip()


def fallback_headline(idea: str) -> str:

    words = idea.split()

    if len(words) <= 8:
        return idea.capitalize()

    return " ".join(words[:8]).capitalize()


def generate_startup_headline(startup_idea: str) -> str:

    prompt = f"""
Create a powerful startup headline (5–10 words only).

Startup Idea:
{startup_idea}
"""

    try:
        response = ask_llm(prompt)
        headline = clean_headline(response)

        if not headline:
            return fallback_headline(startup_idea)

        return headline

    except Exception:
        return fallback_headline(startup_idea)