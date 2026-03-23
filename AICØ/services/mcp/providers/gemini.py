from google import genai
import os
import time

from services.mcp.providers.model_router import update_latency
from services.mcp.providers.smart_router import choose_model

# --------------------------------------------------
# Initialize Gemini client once
# --------------------------------------------------

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY not set")

client = genai.Client(
    api_key=GEMINI_API_KEY,
    http_options={"api_version": "v1"}
)

# --------------------------------------------------
# Single model call
# --------------------------------------------------

def _call_model(model_name: str, prompt: str):

    start = time.time()

    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config={
            "temperature": 0.8,
            "max_output_tokens": 7000,
            "top_p": 0.99
        }
    )

    latency = time.time() - start

    if hasattr(response, "text") and response.text:
        return model_name, response.text.strip(), latency

    raise RuntimeError("Empty Gemini response")


# --------------------------------------------------
# Public Gemini API
# --------------------------------------------------

def ask_gemini(prompt: str) -> str:

    model = choose_model(prompt)

    print(f"🧠 Smart Router Selected: {model}")

    try:

        model_name, text, latency = _call_model(model, prompt)

        update_latency(model_name, latency)

        return text

    except Exception as e:

        print(f"❌ {model} failed → {str(e)}")

        # fallback to flash if pro fails
        fallback_model = "gemini-2.5-flash"

        print(f"⚠ Fallback to {fallback_model}")

        model_name, text, latency = _call_model(fallback_model, prompt)

        update_latency(model_name, latency)

        return text