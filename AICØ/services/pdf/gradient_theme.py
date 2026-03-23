import re

THEMES = {

    "fintech": {
        "gradient": ["#0f2027", "#203a43", "#2c5364"],
        "chart": "#00c6ff"
    },

    "healthcare": {
        "gradient": ["#0f9b8e", "#36d1dc", "#2af598"],
        "chart": "#00d2ff"
    },

    "ai": {
        "gradient": ["#6a11cb", "#2575fc", "#8e2de2"],
        "chart": "#8e2de2"
    },

    "saas": {
        "gradient": ["#667eea", "#764ba2", "#6B73FF"],
        "chart": "#667eea"
    },

    "blockchain": {
        "gradient": ["#141E30", "#243B55", "#3a7bd5"],
        "chart": "#3a7bd5"
    },

    "edtech": {
        "gradient": ["#ff9966", "#ff5e62", "#f12711"],
        "chart": "#ff5e62"
    },

    "default": {
        "gradient": ["#432371", "#faae7b", "#ff1b6b"],
        "chart": "#ff1b6b"
    }
}


def get_theme(idea: str):

    idea = idea.lower()

    for key in THEMES:

        if re.search(key, idea):
            return THEMES[key]

    return THEMES["default"]