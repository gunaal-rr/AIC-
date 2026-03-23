import os
from google_auth_oauthlib.flow import Flow

# 🔥 TEMP STORE (DEV ONLY)
flow_store = {}

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CLIENT_SECRETS_FILE = os.path.join(BASE_DIR, "client_secret.json")

SCOPES = [
    "https://www.googleapis.com/auth/gmail.send",
    "openid",
    "https://www.googleapis.com/auth/userinfo.email"
]

REDIRECT_URI = "http://localhost:8000/auth/google/callback"


def create_flow():
    return Flow.from_client_secrets_file(
        CLIENT_SECRETS_FILE,
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI
    )