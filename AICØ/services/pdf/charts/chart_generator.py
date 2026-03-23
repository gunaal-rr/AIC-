import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import os

def generate_market_chart(tam, sam, som):

    os.makedirs("charts", exist_ok=True)

    labels = ["TAM", "SAM", "SOM"]
    values = [tam, sam, som]

    plt.figure()

    plt.bar(labels, values)

    plt.title("Market Opportunity")

    path = "charts/market_chart.png"

    plt.savefig(path)

    plt.close()

    return path