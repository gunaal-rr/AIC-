# services/mcp/client.py

import time
from services.mcp.provider_router import get_fallback_chain
from services.mcp.schemas import MCPResponse
from services.mcp.logger import log_event
from services.mcp.metrics import record


def request(prompt: str, model: str = None, capability: str = "analysis"):
    providers = get_fallback_chain(capability)

    for provider in providers:
        start = time.time()

        try:
            if provider == "gemini":
                from services.mcp.providers.gemini import _call_model

                selected_model = model or "gemini-2.5-pro"

                model_name, text, latency = _call_model(selected_model, prompt)

                result = text

            elif provider == "groq":
                from services.mcp.providers.groq import ask_groq
                result = ask_groq(prompt)

            
            latency = time.time() - start

            log_event(provider, "success", latency)
            record(provider, True, latency)

            return MCPResponse(
                success=True,
                provider=provider,
                content=result
            )

        except Exception as e:
            latency = time.time() - start

            log_event(provider, "failure", latency, str(e))
            record(provider, False, latency)

            continue  # fallback to next provider

    return MCPResponse(
        success=False,
        provider="none",
        error="All MCP providers failed"
    )
