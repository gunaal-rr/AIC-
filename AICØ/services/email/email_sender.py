import base64
from email.mime.text import MIMEText
from googleapiclient.discovery import build


def create_message(sender, to, subject, message_text):
    message = MIMEText(message_text)
    message["to"] = to
    message["from"] = sender
    message["subject"] = subject

    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    return {"raw": raw}


def send_email(credentials, sender, to, subject, body):
    service = build("gmail", "v1", credentials=credentials)

    message = create_message(sender, to, subject, body)

    result = service.users().messages().send(
        userId="me",
        body=message
    ).execute()

    print("✅ Gmail API Response:", result)  # 🔥 ADD THIS

    return result