import matplotlib.pyplot as plt
import os
import re

from services.pdf.gradient_theme import get_theme


def extract_number(value):
    """
    Convert values like '$2,500,000' into numbers
    """
    numbers = re.findall(r'\d+', str(value))
    if not numbers:
        return 0
    return int("".join(numbers))


def generate_revenue_projection(data):

    os.makedirs("charts", exist_ok=True)

    # get startup idea for theme detection
    idea = data.get("idea_validation", {}).get("executive_summary", "")

    theme = get_theme(idea)

    color = theme["chart"]

    financial = data.get("financial_forecast", {})

    revenue_data = financial.get("revenue_projection", {})

    years = ["Year 1", "Year 2", "Year 3"]

    revenue = [
        extract_number(revenue_data.get("year1", 0)),
        extract_number(revenue_data.get("year2", 0)),
        extract_number(revenue_data.get("year3", 0))
    ]

    # High quality figure for PDF
    plt.figure(figsize=(9,5))

    plt.plot(
        years,
        revenue,
        marker="o",
        linewidth=3,
        color=color
    )

    # Fill under the curve
    plt.fill_between(
        years,
        revenue,
        color=color,
        alpha=0.2
    )

    plt.title("Revenue Growth Projection", fontsize=14)

    plt.xlabel("Years")

    plt.ylabel("Revenue ($)")

    plt.grid(True, linestyle="--", alpha=0.4)

    plt.ticklabel_format(style='plain', axis='y')

    path = "charts/revenue_projection.png"

    plt.savefig(
        path,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    return path