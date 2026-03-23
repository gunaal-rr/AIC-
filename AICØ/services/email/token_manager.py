from google.oauth2.credentials import Credentials


from google.auth.transport.requests import Request

def build_credentials(user):
    creds = Credentials(
        token=user["google_access_token"],
        refresh_token=user["google_refresh_token"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id="YOUR_CLIENT_ID",
        client_secret="YOUR_CLIENT_SECRET"
    )

    if creds.expired and creds.refresh_token:
        creds.refresh(Request())

    return creds