from services.db import users_collection


# ---------------------------------------
# Save or Update User (UPSERT)
# ---------------------------------------
def save_user(user_id: str, access_token: str):

    try:
        users_collection.update_one(
            {"user_id": user_id},
            {
                "$set": {
                    "user_id": user_id,
                    "access_token": access_token
                }
            },
            upsert=True
        )

    except Exception as e:
        print("Error saving user:", e)


# ---------------------------------------
# Get User Access Token
# ---------------------------------------
def get_user_token(user_id: str):

    try:
        user = users_collection.find_one({"user_id": user_id})

        if not user:
            return None

        return user.get("access_token")

    except Exception as e:
        print("Error fetching user:", e)
        return None