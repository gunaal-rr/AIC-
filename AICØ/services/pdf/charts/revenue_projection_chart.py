import matplotlib.pyplot as plt
import os

from services.pdf.gradient_theme import get_theme


def generate_revenue_projection(data):

    os.makedirs("charts", exist_ok=True)

    idea = data.get("idea_validation", {}).get("executive_summary","")

    theme = get_theme(idea)

    color = theme["chart"]

    years = ["Year 1","Year 2","Year 3"]

    forecast = data.get("financial_forecast", {}).get("revenue_projection", {})

    revenue = [
        forecast.get("year1", 1),
        forecast.get("year2", 3),
        forecast.get("year3", 8)
    ]

    plt.figure(figsize=(6,4))

    plt.plot(
        years,
        revenue,
        marker="o",
        linewidth=3,
        color=color
    )

    plt.title("Revenue Growth Projection")

    plt.xlabel("Years")

    plt.ylabel("Revenue ($ Millions)")

    plt.grid(True)

    path = "charts/revenue_projection.png"

    plt.savefig(path, bbox_inches="tight")

    plt.close()

    return path