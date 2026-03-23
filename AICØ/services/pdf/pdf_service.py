from reportlab.platypus import *
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing, Line
from reportlab.lib.utils import ImageReader

import os
import uuid
import re

from services.pdf.cover_generator import generate_cover
from services.pdf.charts.chart_generator import generate_market_chart
from services.pdf.charts.competitive_matrix import generate_competitor_chart
from services.pdf.charts.revenue_projection_chart import generate_revenue_projection
from services.pdf.charts.unit_economics_chart import generate_unit_economics
from services.pdf.charts.market_growth_chart import generate_market_growth
from services.pdf.charts.risk_radar_chart import generate_risk_radar
from services.pdf.charts.architecture_diagram import generate_architecture_diagram
from services.pdf.qr_generator import generate_qr
from services.compressed_llm import (generate_skeleton, expand_all_sections, synthesize_report)

# ✅ PRODUCTION ADDITIONS
import logging
from datetime import datetime

from services.db import reports_collection
from utils.idea_utils import generate_idea_hash   # ✅ FIXED
from utils.time_utils import is_within_days

logger = logging.getLogger("pdf_service")


# -----------------------------
# DB HELPER (NEW)
# -----------------------------
def get_latest_report(idea_hash: str):
    return reports_collection.find_one(
        {"idea_hash": idea_hash},
        sort=[("created_at", -1)]
    )



# ------------------------------------------------
# COVER PAGE
# ------------------------------------------------

def draw_cover(canvas, doc, cover_path):

    canvas.drawImage(
        cover_path,
        0,
        0,
        width=A4[0],
        height=A4[1]
    )


# ------------------------------------------------
# WATERMARK
# ------------------------------------------------

def add_watermark(canvas, doc):

    canvas.saveState()

    watermark = "assets/logo2.png"

    img = ImageReader(watermark)

    iw, ih = img.getSize()

    scale = 3.5 * inch / iw

    width = iw * scale
    height = ih * scale

    canvas.setFillAlpha(0.18)

    canvas.drawImage(
        img,
        (doc.pagesize[0] - width) / 2,
        (doc.pagesize[1] - height) / 2,
        width=width,
        height=height,
        mask="auto"
    )

    canvas.restoreState()

    draw_footer(canvas, doc)


# ------------------------------------------------
# FOOTER
# ------------------------------------------------

def draw_footer(canvas, doc):

    footer_y = 18

    logo_path = "assets/logo2.png"

    img = ImageReader(logo_path)

    iw, ih = img.getSize()

    scale = 28 / ih

    width = iw * scale
    height = ih * scale

    canvas.drawImage(
        img,
        40,
        footer_y,
        width=width,
        height=height,
        mask="auto"
    )

    canvas.setFont("Helvetica", 9)

    canvas.drawString(
        40 + width + 8,
        footer_y + 8,
        "AI Startup Cofounder Agent - MCP | Confidential Report"
    )

    canvas.drawRightString(
        doc.pagesize[0] - 40,
        footer_y + 8,
        f"Page {canvas.getPageNumber()}"
    )


# ------------------------------------------------
# SECTION HEADER
# ------------------------------------------------

def draw_section_header(elements, title, styles):

    elements.append(Spacer(1, 24))

    elements.append(Paragraph(title, styles["Heading1"]))

    divider = Drawing(500, 10)

    divider.add(
        Line(
            0,
            5,
            500,
            5,
            strokeColor=colors.HexColor("#6B73FF"),
            strokeWidth=2
        )
    )

    elements.append(Spacer(1, 10))
    elements.append(divider)
    elements.append(Spacer(1, 24))


# ------------------------------------------------
# HELPERS
# ------------------------------------------------

def extract_number(text):

    numbers = re.findall(r'\d+', str(text))

    if not numbers:
        return 0

    return int(numbers[0])


# ------------------------------------------------
# CHART ADDER
# ------------------------------------------------

def add_chart(elements, chart_path, max_width=500, max_height=400):

    img = ImageReader(chart_path)
    iw, ih = img.getSize()

    scale = min(max_width / iw, max_height / ih)

    width = iw * scale
    height = ih * scale

    elements.append(Spacer(1, 40))

    chart = Image(chart_path, width=width, height=height)

    chart.hAlign = "CENTER"

    elements.append(chart)

    elements.append(Spacer(1, 30))

# ------------------------------------------------
# CONTENT SECTION
# ------------------------------------------------

def add_section(elements, title, content, styles, page_break=False):

    draw_section_header(elements, title, styles)

    if isinstance(content, dict):

        for key, value in content.items():

            key_title = key.replace("_", " ").capitalize()

            elements.append(
                Paragraph(f"<b>{key_title}</b>", styles["BodyText"])
            )

            elements.append(Spacer(1, 10))

            if isinstance(value, list):

                for item in value:

                    elements.append(
                        Paragraph("• " + str(item), styles["BodyText"])
                    )

                    elements.append(Spacer(1, 12))

            else:

                elements.append(
                    Paragraph(str(value), styles["BodyText"])
                )

            elements.append(Spacer(1, 16))

    elif isinstance(content, list):

        for item in content:

            elements.append(
                Paragraph("• " + str(item), styles["BodyText"])
            )

            elements.append(Spacer(1, 12))

    else:

        elements.append(
            Paragraph(str(content), styles["BodyText"])
        )

    if page_break:
        elements.append(PageBreak())


def safe_section(elements, title, content, styles):

    if not content:
        return

    add_section(elements, title, content, styles)


# ------------------------------------------------
# 🔥 NEW: CREATE PDF FILE (FULL LOGIC MOVED HERE)
# ------------------------------------------------

def create_pdf_file(data):

    os.makedirs("reports", exist_ok=True)

    filename = f"reports/startup_report_{uuid.uuid4().hex[:8]}.pdf"

    styles = getSampleStyleSheet()

    doc = SimpleDocTemplate(
        filename,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    elements = []

    # -----------------------------
    # METADATA
    # -----------------------------

    report_id = str(uuid.uuid4())[:8]

    dashboard_url = f"https://aico.ai/report/{report_id}"

    qr_path = generate_qr(dashboard_url)

    # -----------------------------
    # COVER
    # -----------------------------

    idea = data.get("idea_validation", {})

    startup_idea = idea.get(
        "executive_summary",
        "AI Startup Analysis Report"
    )

    cover = generate_cover(startup_idea)

    elements.append(PageBreak())

    # -----------------------------
    # EXECUTIVE SUMMARY
    # -----------------------------

    draw_section_header(elements, "Idea Validation", styles)

    elements.append(
        Paragraph(
            idea.get("executive_summary", "No summary available"),
            styles["BodyText"]
        )
    )

    elements.append(Spacer(1, 16))

    elements.append(
        Paragraph(
            "<b>Problem:</b> " + idea.get("problem_statement", ""),
            styles["BodyText"]
        )
    )

    elements.append(Spacer(1, 12))

    elements.append(
        Paragraph(
            "<b>Solution:</b> " + idea.get("solution", ""),
            styles["BodyText"]
        )
    )

    elements.append(PageBreak())

    # -----------------------------
    # PROBLEM ANALYSIS
    # -----------------------------

    add_section(
        elements,
        "Problem Analysis",
        data.get("problem_analysis", ""),
        styles
    )

    elements.append(PageBreak())

    # -----------------------------
    # MARKET
    # -----------------------------

    draw_section_header(elements, "Market Opportunity", styles)

    market = data.get("market_analysis", {})
    size = market.get("market_size", {})

    tam = extract_number(size.get("TAM", "0"))
    sam = extract_number(size.get("SAM", "0"))
    som = extract_number(size.get("SOM", "0"))

    try:
        chart = generate_market_chart(tam, sam, som)
        add_chart(elements, chart)
    except:
        elements.append(
            Paragraph("Market chart unavailable", styles["BodyText"])
        )

    elements.append(PageBreak())

    # -----------------------------
    # MARKET GROWTH
    # -----------------------------

    draw_section_header(elements, "Market Growth Forecast", styles)

    try:
        growth_chart = generate_market_growth(data)
        add_chart(elements, growth_chart)
    except:
        elements.append(
            Paragraph("Market growth chart unavailable", styles["BodyText"])
        )

    elements.append(PageBreak())

    # -----------------------------
    # REVENUE
    # -----------------------------

    draw_section_header(elements, "Revenue Projection", styles)

    try:
        rev_chart = generate_revenue_projection(data)
        add_chart(elements, rev_chart)
    except:
        elements.append(
            Paragraph("Revenue projection unavailable", styles["BodyText"])
        )

    elements.append(PageBreak())

    # -----------------------------
    # COMPETITION
    # -----------------------------

    draw_section_header(elements, "Competitive Landscape", styles)

    try:
        comp_chart = generate_competitor_chart(data)
        add_chart(elements, comp_chart)
    except:
        elements.append(
            Paragraph("Competitor chart unavailable", styles["BodyText"])
        )

    elements.append(PageBreak())

    # -----------------------------
    # BUSINESS STRATEGY
    # -----------------------------

    strategy = data.get("business_strategy", {})

    add_section(elements, "Value Proposition", strategy.get("value_proposition", ""), styles)

    add_section(elements, "Revenue Model", strategy.get("revenue_model", ""), styles)

    add_section(elements, "Go-To-Market Strategy", strategy.get("go_to_market_strategy", ""), styles)

    add_section(elements, "Customer Acquisition Channels", strategy.get("customer_acquisition_channels", []), styles)

    elements.append(PageBreak())

    # -----------------------------
    # UNIT ECONOMICS
    # -----------------------------

    unit = strategy.get("unit_economics", {})

    cac = extract_number(unit.get("CAC", "0")) / 1000000
    ltv = extract_number(unit.get("LTV", "0")) / 1000000

    draw_section_header(elements, "Unit Economics", styles)

    try:
        unit_chart = generate_unit_economics(cac, ltv, startup_idea)
        add_chart(elements, unit_chart)
    except:
        elements.append(
            Paragraph("Unit economics chart unavailable", styles["BodyText"])
        )

    elements.append(PageBreak())

    # -----------------------------
    # PRODUCT
    # -----------------------------

    safe_section(elements, "Product Roadmap", data.get("product_roadmap", ""), styles)

    # -----------------------------
    # FINANCIAL FORECAST
    # -----------------------------

    financial = data.get("financial_forecast", {})

    revenue = financial.get("revenue_projection", {})

    revenue_text = ""

    if isinstance(revenue, dict):

        revenue_text = (
            f"Year 1: {revenue.get('year1','')}\n\n"
            f"Year 2: {revenue.get('year2','')}\n\n"
            f"Year 3: {revenue.get('year3','')}"
        )

    financial_content = f"""
    <b>Revenue Projection</b>

    {revenue_text}

    <b>CAC</b>
    {financial.get("cac","")}

    <b>LTV</b>
    {financial.get("ltv","")}

    <b>Gross Margin</b>
    {financial.get("gross_margin","")}

    <b>Profitability Outlook</b>
    {financial.get("profitability_outlook","")}
    """

    safe_section(
        elements,
        "Financial Forecast",
        financial_content,
        styles
    )

    elements.append(PageBreak())

    # -----------------------------
    # RISK
    # -----------------------------

    draw_section_header(elements, "Startup Risk Analysis", styles)

    try:
        risk_chart = generate_risk_radar(data)
        add_chart(elements, risk_chart, 500, 460)
    except:
        elements.append(
            Paragraph("Risk radar chart unavailable", styles["BodyText"])
        )

    elements.append(PageBreak())

    # -----------------------------
    # TECH
    # -----------------------------

    tech = data.get("tech_architecture", {})

    tech_stack = {
        "frontend_stack": tech.get("frontend_stack", ""),
        "backend_stack": tech.get("backend_stack", ""),
        "database": tech.get("database", ""),
        "ai_models": tech.get("ai_models", ""),
        "cloud_infrastructure": tech.get("cloud_infrastructure", "")
    }

    tech_stack = {k: v for k, v in tech_stack.items() if v}

    safe_section(elements, "Technology Stack", tech_stack, styles)

    safe_section(elements, "Scalability Strategy", tech.get("scalability_strategy", ""), styles)

    elements.append(PageBreak())

    # -----------------------------
    # ARCHITECTURE
    # -----------------------------

    
    draw_section_header(elements, "Technical Architecture Diagram", styles)

    try:

        diagram = generate_architecture_diagram(data)

        # Full page friendly height
        add_chart(elements, diagram, 520, 650)

    except Exception:

        elements.append(
            Paragraph(
                "Architecture diagram unavailable",
                styles["BodyText"]
            )
        )

    elements.append(PageBreak())

    # -----------------------------
    # VC VIEW
    # -----------------------------

    vc = data.get("vc_evaluation", {})

    vc_content = f"""
Market Potential: {vc.get("market_potential","")}

Product Innovation: {vc.get("product_innovation","")}

Scalability: {vc.get("scalability","")}

Risk Level: {vc.get("risk_level","")}

Investment Recommendation:
{vc.get("investment_recommendation","")}
"""

    safe_section(elements, "VC Investment Perspective", vc_content, styles)

    success = data.get("success_prediction", {})

    prob = success.get("success_probability", 0)

    if prob <= 1:
        prob = round(prob * 100)

    success_text = f"""
Success Probability: {prob}%

Category: {success.get("category","")}
"""

    safe_section(elements, "Startup Success Prediction", success_text, styles)

    elements.append(PageBreak())

    # -----------------------------
    # QR DASHBOARD
    # -----------------------------

    draw_section_header(elements, "Startup Dashboard", styles)

    add_chart(elements, qr_path, 220, 220)

    elements.append(
        Paragraph(
            f"Scan this QR code to open the interactive dashboard:<br/>{dashboard_url}",
            styles["BodyText"]
        )
    )

    # -----------------------------
    # BUILD
    # -----------------------------

    try:
        doc.build(
            elements,
            onFirstPage=lambda canvas, doc: draw_cover(canvas, doc, cover),
            onLaterPages=add_watermark
        )
    except Exception as e:
        logger.exception("❌ PDF build failed")
        raise

    return filename

# ------------------------------------------------
# MAIN PDF GENERATOR (UPDATED)
# ------------------------------------------------
def generate_pdf(data, force=False):

    # ---------------------------------
    # EXTRACT IDEA
    # ---------------------------------
    idea = (
        data.get("idea")
        or data.get("idea_validation", {}).get("executive_summary")
        or "AI Startup Idea"
    )

    idea_hash = generate_idea_hash(idea)

    # ---------------------------------
    # CHECK EXISTING (7-DAY CACHE)
    # ---------------------------------
    if not force:
        latest = get_latest_report(idea_hash)

        if latest and is_within_days(latest.get("created_at"), 7):

            file_path = latest.get("file_path")

            if file_path and os.path.exists(file_path):
                logger.info("⚡ Returning cached report")
                return file_path

            else:
                logger.warning("⚠️ File missing → regenerating")

    # ---------------------------------
    # GENERATE PDF FROM EXISTING DATA
    # ---------------------------------
    logger.info("📄 Generating PDF from analyzed data (no re-processing)")

    from services.compressed_llm import normalize_report
    full_analysis = normalize_report(data)

    # ---------------------------------
    # GENERATE PDF FILE
    # ---------------------------------
    file_path = create_pdf_file(full_analysis)

    # ---------------------------------
    # STORE IN DB
    # ---------------------------------
    reports_collection.insert_one({
        "idea": idea,
        "idea_hash": idea_hash,
        "file_path": file_path,
        "created_at": datetime.utcnow()
    })

    logger.info("✅ New report stored")

    return file_path