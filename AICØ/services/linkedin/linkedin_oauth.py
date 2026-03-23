import requests
import os

# --------------------------------------------------
# ENV VARIABLES
# --------------------------------------------------

LINKEDIN_CLIENT_ID = os.getenv("LINKEDIN_CLIENT_ID")
LINKEDIN_CLIENT_SECRET = os.getenv("LINKEDIN_CLIENT_SECRET")
REDIRECT_URI = os.getenv("LINKEDIN_REDIRECT_URI")


# --------------------------------------------------
# STEP 1: Generate LinkedIn Login URL
# --------------------------------------------------

def get_linkedin_auth_url():

    scope = "openid profile email w_member_social"

    return (
        "https://www.linkedin.com/oauth/v2/authorization"
        f"?response_type=code"
        f"&client_id={LINKEDIN_CLIENT_ID}"
        f"&redirect_uri={REDIRECT_URI}"
        f"&scope={scope}"
    )


# --------------------------------------------------
# STEP 2: Exchange Code → Access Token (FIXED)
# --------------------------------------------------

def get_access_token(code: str):

    url = "https://www.linkedin.com/oauth/v2/accessToken"

    payload = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": REDIRECT_URI,
        "client_id": LINKEDIN_CLIENT_ID,
        "client_secret": LINKEDIN_CLIENT_SECRET,
    }

    headers = {
        "Content-Type": "application/x-www-form-urlencoded"
    }

    response = requests.post(url, data=payload, headers=headers)

    # 🔥 DEBUG LOG (VERY IMPORTANT)
    print("LinkedIn Token Response:", response.status_code)
    print("Response Body:", response.text)

    if response.status_code != 200:
        raise Exception(f"LinkedIn OAuth Error: {response.text}")

    return response.json().get("access_token")


# --------------------------------------------------
# STEP 3: Get User URN (PROFILE ID)
# --------------------------------------------------

def get_user_urn(access_token):

    url = "https://api.linkedin.com/v2/userinfo"

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    res = requests.get(url, headers=headers)

    if res.status_code != 200:
        raise Exception(f"User Info Error: {res.text}")

    data = res.json()

    # LinkedIn returns "sub" → user id
    return f"urn:li:person:{data['sub']}"


# --------------------------------------------------
# STEP 4: Upload Image to LinkedIn
# --------------------------------------------------

def upload_image_to_linkedin(access_token, image_path, author_urn):

    register_url = "https://api.linkedin.com/v2/assets?action=registerUpload"

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    payload = {
        "registerUploadRequest": {
            "owner": author_urn,
            "recipes": ["urn:li:digitalmediaRecipe:feedshare-image"],
            "serviceRelationships": [{
                "relationshipType": "OWNER",
                "identifier": "urn:li:userGeneratedContent"
            }]
        }
    }

    reg = requests.post(register_url, headers=headers, json=payload)

    if reg.status_code != 200:
        raise Exception(f"Image Register Error: {reg.text}")

    upload_info = reg.json()

    upload_url = upload_info["value"]["uploadMechanism"][
        "com.linkedin.digitalmedia.uploading.MediaUploadHttpRequest"
    ]["uploadUrl"]

    asset = upload_info["value"]["asset"]

    # Upload image binary
    with open(image_path, "rb") as f:
        upload_res = requests.put(upload_url, data=f)

    if upload_res.status_code not in [200, 201]:
        raise Exception(f"Image Upload Error: {upload_res.text}")

    return asset


# --------------------------------------------------
# STEP 5: Create LinkedIn Post
# --------------------------------------------------

def create_linkedin_post(access_token, author_urn, text, asset=None):

    url = "https://api.linkedin.com/v2/ugcPosts"

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "X-Restli-Protocol-Version": "2.0.0"
    }

    media = []

    if asset:
        media = [{
            "status": "READY",
            "description": {"text": "AI Generated"},
            "media": asset,
            "title": {"text": "Startup Insight"}
        }]

    payload = {
        "author": author_urn,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {"text": text},
                "shareMediaCategory": "IMAGE" if asset else "NONE",
                "media": media
            }
        },
        "visibility": {
            "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
        }
    }

    # 🔁 Retry mechanism (important)
    for _ in range(3):

        res = requests.post(url, headers=headers, json=payload)

        if res.status_code == 201:
            return res.json()

        if res.status_code >= 500:
            continue

        raise Exception(f"Post Error: {res.text}")

    raise Exception("LinkedIn post failed after retries")