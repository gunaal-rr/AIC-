from pptx import Presentation
import os
import uuid


# -----------------------------
# SAFE TEXT FORMATTER
# -----------------------------
def format_content(content):
    """
    Convert dict/list into readable bullet text
    """

    if isinstance(content, dict):
        lines = []
        for k, v in content.items():
            key = k.replace("_", " ").capitalize()

            if isinstance(v, list):
                lines.append(f"{key}:")
                for item in v:
                    lines.append(f"• {item}")
            else:
                lines.append(f"{key}: {v}")

        return "\n".join(lines)

    elif isinstance(content, list):
        return "\n".join([f"• {item}" for item in content])

    return str(content)


# -----------------------------
# ADD SLIDE HELPER
# -----------------------------
def add_slide(prs, title, content):
    slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(slide_layout)

    slide.shapes.title.text = title

    text_frame = slide.placeholders[1].text_frame
    text_frame.clear()

    formatted = format_content(content)

    for i, line in enumerate(formatted.split("\n")):
        if i == 0:
            text_frame.text = line
        else:
            p = text_frame.add_paragraph()
            p.text = line
            p.level = 0


# -----------------------------
# MAIN FUNCTION
# -----------------------------
def generate_pitch_deck(data: dict):

    os.makedirs("reports", exist_ok=True)

    prs = Presentation()

    # -----------------------------
    # TITLE SLIDE
    # -----------------------------
    slide = prs.slides.add_slide(prs.slide_layouts[0])

    slide.shapes.title.text = "AI Cofounder Agent"
    slide.placeholders[1].text = "Startup Intelligence Deck"

    # -----------------------------
    # SAFE DATA EXTRACTION
    # -----------------------------
    idea = data.get("idea_validation", {})
    market = data.get("market_analysis", {})
    strategy = data.get("business_strategy", {})
    tech = data.get("tech_architecture", {})  # ✅ FIXED
    risk = data.get("risk_analysis", {})
    success = data.get("success_prediction", {})

    # -----------------------------
    # SLIDES
    # -----------------------------
    add_slide(prs, "Problem & Solution", idea)

    add_slide(prs, "Market Opportunity", market)

    add_slide(prs, "Business Strategy", strategy)

    add_slide(prs, "Technology Architecture", tech)

    add_slide(prs, "Risk Analysis", risk)

    add_slide(prs, "Success Prediction", success)

    # -----------------------------
    # UNIQUE FILE NAME
    # -----------------------------
    file_id = uuid.uuid4().hex[:8]
    path = f"reports/startup_pitch_deck_{file_id}.pptx"

    prs.save(path)

    return path