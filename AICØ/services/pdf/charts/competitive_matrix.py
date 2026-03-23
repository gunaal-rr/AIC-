import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import os


def generate_competitor_chart(data):

    os.makedirs("charts", exist_ok=True)

    competitors = data.get("market_analysis", {}).get("competition_matrix", [])

    names = ["Your Startup"]
    scores = [9]

    for comp in competitors[:3]:
        names.append(comp.get("name", "Competitor"))
        scores.append(7)

    plt.figure(figsize=(6,4))

    plt.bar(names, scores)

    plt.title("Competitive Landscape")

    plt.ylabel("Competitive Score")

    path = "charts/competition_chart.png"

    plt.savefig(path, bbox_inches="tight")

    plt.close()

    return path