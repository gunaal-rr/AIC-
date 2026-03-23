import asyncio

from services.email.email_generator import generate_email
from services.email.email_sender import send_email
from services.db import users_collection
from services.email.token_manager import build_credentials


async def process_single_email(user, receiver, credentials):
    try:
        print("📧 Sending to:", receiver["email"])  # ✅ INSIDE

        email_data = generate_email({
            "name": receiver["name"],
            "company": receiver.get("company", ""),
            "idea": user["idea"]
        })

        print("🧠 Generated Email:", email_data)  # ✅ DEBUG

        response = send_email(
            credentials=credentials,
            sender=user["email"],
            to=receiver["email"],
            subject=email_data["subject"],
            body=email_data["body"]
        )

        print("✅ Gmail Response:", response)  # ✅ CRITICAL

        return {
            "email": receiver["email"],
            "status": "sent",
            "id": response.get("id")
        }

    except Exception as e:
        print("❌ Error sending email:", str(e))  # ✅ DEBUG

        return {
            "email": receiver["email"],
            "status": "failed",
            "error": str(e)
        }


async def run_email_campaign(user, receivers, credentials=None):

    print("🚀 Starting email campaign")  # ✅ HERE

    db_user = users_collection.find_one({"email": user["email"]})

    if not db_user:
        raise Exception("User not authenticated with Google")

    credentials = build_credentials(db_user)

    tasks = [
        process_single_email(user, receiver, credentials)
        for receiver in receivers
    ]

    results = await asyncio.gather(*tasks)

    print("📊 Final Results:", results)  # ✅ VERY IMPORTANT

    return results