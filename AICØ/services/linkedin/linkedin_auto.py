from services.linkedin.linkedin_post import generate_linkedin_post
from orchestrator.agent_graph import run_agent_graph

from services.linkedin.linkedin_oauth import (
    get_user_urn,
    upload_image_to_linkedin,
    create_linkedin_post
)

from services.linkedin.user_service import get_user_token
from services.linkedin.image_prompt_generator import save_startup_brochure  # ✅ FIXED IMPORT


# ------------------------------------------------
# 🔐 TOKEN VALIDATION (IMPROVED)
# ------------------------------------------------

def validate_access_token(token: str):

    if not token:
        return False, "User not authenticated with LinkedIn"

    if not isinstance(token, str):
        return False, "Invalid token format"

    if len(token.strip()) < 50:
        return False, "Token seems invalid or corrupted"

    return True, None


# ------------------------------------------------
# 🧪 SAFE EXECUTION WRAPPER
# ------------------------------------------------

def safe_execute(step_name, func, *args, **kwargs):
    try:
        print(f"🔹 {step_name}")
        return func(*args, **kwargs), None
    except Exception as e:
        print(f"❌ {step_name} failed:", str(e))
        return None, str(e)


# ------------------------------------------------
# 🚀 MAIN AUTO POST FUNCTION (ENHANCED)
# ------------------------------------------------

def auto_linkedin_post(data: dict, user_id: str):

    try:
        # -----------------------------
        # STEP 0: VALIDATE INPUT
        # -----------------------------
        idea = data.get("idea")

        if not idea or not isinstance(idea, str):
            return {
                "status": "failed",
                "step": "input",
                "error": "Valid startup idea is required"
            }

        # -----------------------------
        # STEP 1: GET USER TOKEN
        # -----------------------------
        access_token = get_user_token(user_id)

        is_valid, error_msg = validate_access_token(access_token)

        if not is_valid:
            return {
                "status": "failed",
                "step": "authentication",
                "error": error_msg
            }

        # -----------------------------
        # STEP 2: RUN AI ANALYSIS
        # -----------------------------
        analysis, error = safe_execute(
            "STEP 2: Running AI analysis",
            run_agent_graph,
            idea
        )

        if error or not analysis:
            return {
                "status": "failed",
                "step": "analysis",
                "error": error or "AI analysis failed"
            }

        # -----------------------------
        # STEP 3: GENERATE LINKEDIN POST
        # -----------------------------
        post_text, error = safe_execute(
            "STEP 3: Generating LinkedIn post",
            generate_linkedin_post,
            {
                "idea": idea,
                "analysis": analysis
            }
        )

        if error or not post_text:
            return {
                "status": "failed",
                "step": "content_generation",
                "error": error or "Post generation failed"
            }

        print("📝 Post Preview:", post_text[:200])

        # -----------------------------
        # STEP 4: GENERATE IMAGE
        # -----------------------------
        image_file, error = safe_execute(
            "STEP 4: Generating image",
            save_startup_brochure,
            {
                "idea": idea,
                "analysis": analysis
            }
        )

        if error or not image_file:
            return {
                "status": "failed",
                "step": "image_generation",
                "error": error or "Image generation failed"
            }

        print("🖼 Image Generated:", image_file)

        # -----------------------------
        # STEP 5: GET LINKEDIN USER URN
        # -----------------------------
        author_urn, error = safe_execute(
            "STEP 5: Fetching LinkedIn user",
            get_user_urn,
            access_token
        )

        if error or not author_urn:
            return {
                "status": "failed",
                "step": "linkedin_auth",
                "error": error or "Failed to fetch LinkedIn user URN"
            }

        # -----------------------------
        # STEP 6: UPLOAD IMAGE
        # -----------------------------
        asset, error = safe_execute(
            "STEP 6: Uploading image",
            upload_image_to_linkedin,
            access_token,
            image_file,
            author_urn
        )

        if error or not asset:
            return {
                "status": "failed",
                "step": "image_upload",
                "error": error or "Image upload failed"
            }

        # -----------------------------
        # STEP 7: CREATE LINKEDIN POST
        # -----------------------------
        linkedin_response, error = safe_execute(
            "STEP 7: Creating LinkedIn post",
            create_linkedin_post,
            access_token,
            author_urn,
            post_text,
            asset
        )

        if error:
            return {
                "status": "failed",
                "step": "linkedin_post",
                "error": error
            }

        # -----------------------------
        # STEP 8: SUCCESS
        # -----------------------------
        print("✅ Successfully posted to LinkedIn")

        return {
            "status": "success",
            "idea": idea,
            "post_text": post_text,
            "image_file": image_file,
            "linkedin_response": linkedin_response
        }

    except Exception as e:
        print("❌ SYSTEM ERROR:", str(e))

        return {
            "status": "failed",
            "step": "system",
            "error": str(e)
        }