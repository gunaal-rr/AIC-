import matplotlib.pyplot as plt
import os

def generate_market_growth(data):

    os.makedirs("charts", exist_ok=True)

    growth = data.get("market_analysis", {}).get("growth_projection", [10,15,20,30,40])

    years = ["Year 1","Year 2","Year 3","Year 4","Year 5"]

    plt.figure(figsize=(6,4))

    plt.bar(years, growth)

    plt.title("Market Growth Projection")
    plt.xlabel("Year")
    plt.ylabel("Market Size ($B)")

    path = "charts/market_growth.png"

    plt.savefig(path, bbox_inches="tight")
    plt.close()

    return path