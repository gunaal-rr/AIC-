from graphviz import Digraph
import os
import textwrap


def wrap_text(text, width=35):
    """
    Wrap long node text so Graphviz nodes don't become extremely wide
    """
    if not text:
        return ""
    return "\n".join(textwrap.wrap(str(text), width))


def generate_architecture_diagram(data):

    os.makedirs("charts", exist_ok=True)

    tech = data.get("tech_architecture", {})

    # ------------------------------------
    # CREATE GRAPH
    # ------------------------------------

    dot = Digraph(
        graph_attr={
            "rankdir": "TB",          # Top → Bottom flow
            "dpi": "300",             # High resolution
            "size": "8,11",           # Fit A4 page nicely
            "nodesep": "0.7",         # Horizontal spacing
            "ranksep": "0.9",         # Vertical spacing
            "splines": "ortho",       # Clean architecture edges
            "fontname": "Helvetica"
        }
    )

    # ------------------------------------
    # NODE STYLE
    # ------------------------------------

    dot.attr(
        "node",
        shape="box",
        style="rounded,filled",
        color="#6B73FF",
        fillcolor="#EEF1FF",
        fontname="Helvetica",
        fontsize="12",
        width="2.5"
    )

    # ------------------------------------
    # NODES
    # ------------------------------------

    dot.node("U", "Users")

    dot.node(
        "FE",
        wrap_text(
            tech.get("frontend_stack", "Frontend Layer")
        )
    )

    dot.node(
        "API",
        "API Gateway\nAPI Layer"
    )

    dot.node(
        "BE",
        wrap_text(
            tech.get("backend_stack", "Backend Services")
        )
    )

    dot.node(
        "AI",
        wrap_text(
            tech.get("ai_models", "AI / ML Models")
        )
    )

    dot.node(
        "DB",
        wrap_text(
            tech.get("database", "Database")
        )
    )

    dot.node(
        "PIPE",
        wrap_text(
            tech.get("data_pipeline", "Data Pipeline")
        )
    )

    # ------------------------------------
    # EDGES
    # ------------------------------------

    dot.edge("U", "FE")
    dot.edge("FE", "API")
    dot.edge("API", "BE")
    dot.edge("BE", "AI")
    dot.edge("AI", "DB")
    dot.edge("DB", "PIPE")

    # ------------------------------------
    # RENDER
    # ------------------------------------

    path = "charts/architecture"

    dot.render(
        path,
        format="png",
        cleanup=True
    )

    return path + ".png"