from services.visual_engine import generate_visual_strategy, convert_to_image_prompt

import os
import uuid
from typing import Optional

import vertexai
from vertexai.preview.vision_models import ImageGenerationModel


# --------------------------------------------------
# 🔧 CONFIGURATION
# --------------------------------------------------

PROJECT_ID = os.getenv("GCP_PROJECT_ID", "gen-lang-client-0908807940")
LOCATION = os.getenv("GCP_LOCATION", "us-central1")

# Minimum valid image size (bytes)
MIN_IMAGE_SIZE = 5_000


# --------------------------------------------------
# 🚀 INITIALIZE VERTEX AI (ONCE)
# --------------------------------------------------

_vertex_initialized = False


def init_vertex():
    global _vertex_initialized

    if not _vertex_initialized:
        vertexai.init(project=PROJECT_ID, location=LOCATION)
        _vertex_initialized = True
        print("✅ Vertex AI initialized")


# --------------------------------------------------
# 🎨 LOAD MODEL (CACHED)
# --------------------------------------------------

_model = None


def get_model() -> ImageGenerationModel:
    global _model

    if _model is None:
        print("📦 Loading Imagen model...")
        _model = ImageGenerationModel.from_pretrained(
            "imagen-3.0-generate-002"
        )

    return _model


# --------------------------------------------------
# 🖼 IMAGE GENERATION FUNCTION
# --------------------------------------------------

def generate_image_from_prompt(prompt: str) -> Optional[str]:
    """
    Generate image using Google Vertex AI (Imagen)

    Args:
        prompt (str): Image generation prompt

    Returns:
        str | None: Path to saved image or None if failed
    """

    try:
        if not prompt or not isinstance(prompt, str):
            raise ValueError("Invalid prompt")

        os.makedirs("images", exist_ok=True)

        # Initialize Vertex
        init_vertex()

        # Load model
        model = get_model()

        print("🎨 Generating image with Imagen...")

        # Generate image
        images = model.generate_images(
            prompt=prompt,
            number_of_images=1,
            aspect_ratio="1:1",
        )

        if not images:
            raise RuntimeError("No images returned from model")

        # Save image
        filename = os.path.join(
            "images", f"{uuid.uuid4().hex}.png"
        )

        images[0].save(location=filename)

        # Validate output
        if not os.path.exists(filename):
            raise RuntimeError("Image file not created")

        size = os.path.getsize(filename)

        if size < MIN_IMAGE_SIZE:
            raise RuntimeError(f"Image too small ({size} bytes)")

        print(f"🖼 Image saved: {filename} ({size} bytes)")

        return filename

    except Exception as e:
        print(f"❌ Vertex AI image generation failed: {str(e)}")
        return None

# --------------------------------------------------
# 🎨 MAIN IMAGE PIPELINE (IMPROVED)
# --------------------------------------------------

def save_startup_brochure(data: dict):

    try:
        idea = data.get("idea", "")
        analysis = data.get("analysis", {})

        if not idea or not analysis:
            raise ValueError("Invalid data for image generation")

        print("🎨 Generating visual strategy...")

        # -----------------------------
        # STEP 1: VISUAL STRATEGY
        # -----------------------------
        strategy = generate_visual_strategy({
            "idea": idea,
            "analysis": analysis
        })

        if not strategy:
            raise Exception("Visual strategy generation failed")

        print("🧠 Strategy created")

        # -----------------------------
        # STEP 2: FINAL PROMPT
        # -----------------------------
        final_prompt = convert_to_image_prompt(strategy)

        if not final_prompt:
            raise Exception("Prompt conversion failed")

        print("📝 Image prompt ready")

        # -----------------------------
        # STEP 3: IMAGE GENERATION
        # -----------------------------
        image_path = generate_image_from_prompt(final_prompt)

        if not image_path or not os.path.exists(image_path):
            raise Exception("Image generation failed")

        print("🖼 Image generated:", image_path)

        return image_path

    except Exception as e:
        print("❌ Image generation pipeline failed:", str(e))
        return None