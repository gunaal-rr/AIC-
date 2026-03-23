import matplotlib.pyplot as plt
import numpy as np
import os

from services.pdf.gradient_theme import get_theme


def generate_risk_radar(data):

    os.makedirs("charts", exist_ok=True)

    idea = data.get("idea_validation", {}).get("executive_summary","")

    theme = get_theme(idea)

    color = theme["chart"]

    risk = data.get("risk_analysis", {})

    labels = [
        "Technical",
        "Market",
        "Financial",
        "Legal",
        "Operational"
    ]

    values = [
        risk.get("technical_risks",3),
        risk.get("market_risks",3),
        risk.get("financial_risks",3),
        risk.get("legal_risks",2),
        risk.get("operational_risks",3)
    ]

    angles = np.linspace(0,2*np.pi,len(labels),endpoint=False)

    values = np.concatenate((values,[values[0]]))
    angles = np.concatenate((angles,[angles[0]]))

    # Larger figure
    fig = plt.figure(figsize=(9,9))

    ax = fig.add_subplot(111, polar=True)

    ax.plot(
        angles,
        values,
        color=color,
        linewidth=3
    )

    ax.fill(
        angles,
        values,
        color=color,
        alpha=0.25
    )

    ax.set_thetagrids(
        angles[:-1]*180/np.pi,
        labels
    )

    ax.set_ylim(0,10)

    # remove excess margins manually
    fig.subplots_adjust(
        top=0.92,
        bottom=0.08,
        left=0.08,
        right=0.92
    )

    path = "charts/risk_radar.png"

    plt.savefig(
        path,
        dpi=300
    )

    plt.close()

    return path