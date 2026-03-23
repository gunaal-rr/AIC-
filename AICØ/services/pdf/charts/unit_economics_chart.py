import matplotlib.pyplot as plt
import os

from services.pdf.gradient_theme import get_theme


def generate_unit_economics(cac, ltv, idea):

    os.makedirs("charts", exist_ok=True)

    theme = get_theme(idea)

    color = theme["chart"]

    labels = ["CAC","LTV"]

    values = [cac,ltv]

    plt.figure(figsize=(6,4))

    plt.bar(labels, values, color=color)

    plt.title("Unit Economics")

    path = "charts/unit_economics.png"

    plt.savefig(path, bbox_inches="tight")

    plt.close()

    return path