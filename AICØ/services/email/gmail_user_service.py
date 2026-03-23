from services.db import users_collection
from datetime import datetime


def save_google_user(user_email: str, access_token: str, refresh_token: str):
    users_collection.update_one(
        {"email": user_email},
        {
            "$set": {
                "email": user_email,
                "google_access_token": access_token,
                "google_refresh_token": refresh_token,
                "updated_at": datetime.utcnow()
            }
        },
        upsert=True
    )