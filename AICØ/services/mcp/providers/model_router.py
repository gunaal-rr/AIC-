# services/mcp/providers/model_router.py

# Supported Gemini models
REASONING_MODELS = [
    "gemini-2.5-pro"
]

FAST_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
]

ALL_MODELS = REASONING_MODELS + FAST_MODELS

# Runtime latency tracking
model_latency = {m: 9999.0 for m in ALL_MODELS}


def get_reasoning_models():
    return REASONING_MODELS


def get_fast_models():
    return FAST_MODELS


def get_fastest_fast_models():
    """
    Return fast models sorted by observed latency
    """
    return sorted(FAST_MODELS, key=lambda m: model_latency[m])


def update_latency(model: str, latency: float):

    old = model_latency.get(model, latency)

    new_latency = (old * 0.7) + (latency * 0.3)

    model_latency[model] = new_latency