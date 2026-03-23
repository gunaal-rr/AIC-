import time

from services.mcp.providers.gemini import ask_gemini, _call_model
from services.mcp.providers.groq import ask_groq

from services.mcp.metrics import record
from services.mcp.logger import log_event

from services.mcp.provider_router import (
    get_fastest_providers,
    update_provider_latency
)


# ------------------------------------------------
# FORCE MODEL EXECUTION (Gemini specific)
# ------------------------------------------------

def ask_gemini_with_model(model: str, prompt: str):
    """
    Directly call a specific Gemini model
    Used by compressed_llm pipeline
    """

    model_name, text, latency = _call_model(model, prompt)

    return text


# ------------------------------------------------
# MAIN LLM ROUTER
# ------------------------------------------------

def ask_llm(prompt: str, force_model: str = None) -> str:

    """
    Main entry point for all LLM calls.

    Supports:
    - normal provider routing
    - forced model execution
    """

    # ------------------------------------------------
    # Forced model mode (used by compressed_llm)
    # ------------------------------------------------

    if force_model:
        try:
            return ask_gemini_with_model(force_model, prompt)
        except Exception as e:
            raise Exception(f"Forced model {force_model} failed → {str(e)}")

    # ------------------------------------------------
    # Normal provider routing
    # ------------------------------------------------

    last_error = None

    for provider in get_fastest_providers():

        start = time.time()

        try:

            if provider == "gemini":
                response = ask_gemini(prompt)

            elif provider == "groq":
                response = ask_groq(prompt)

            else:
                continue

            latency = time.time() - start

            # metrics
            record(provider, True, latency)

            # logging
            log_event(provider, "success", latency)

            # latency tracker
            update_provider_latency(provider, latency)

            return response

        except Exception as e:

            latency = time.time() - start

            record(provider, False, latency)

            log_event(provider, "failure", latency, str(e))

            last_error = str(e)

            continue

    raise Exception(f"All LLM providers failed → {last_error}")