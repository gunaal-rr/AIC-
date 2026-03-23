providers = ["gemini", "groq"]

provider_latency = {
    "gemini": 9999.0,
    "groq": 9999.0
}


def get_fastest_providers():
    return sorted(providers, key=lambda p: provider_latency[p])


def update_provider_latency(provider, latency):

    old = provider_latency.get(provider, latency)

    provider_latency[provider] = (old * 0.7) + (latency * 0.3)

def get_fallback_chain(capability: str = "analysis"):
    """
    Standard fallback chain for providers
    Future: can vary by capability
    """
    return ["gemini", "groq"]