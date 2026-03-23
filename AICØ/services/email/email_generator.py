from services.llm_service import ask_llm
from services.email.email_templates import INVESTOR_EMAIL_TEMPLATE


def generate_email(data: dict):

    prompt = INVESTOR_EMAIL_TEMPLATE.format(
        name=data["name"],
        company=data["company"],
        idea=data["idea"]
    )

    try:
        response = ask_llm(prompt)
        return parse_email(response)

    except Exception as e:
        print("⚠ LLM failed, using fallback email:", str(e))

        # 🔥 FALLBACK EMAIL (IMPORTANT)
        return {
            "subject": "🚀 AI Startup Collaboration Opportunity",
            "body": f"""
Hi {data['name']},

I came across your work at {data['company']} and wanted to connect.

I'm currently building an AI startup focused on {data['idea']} and would love to explore potential collaboration opportunities.

Looking forward to hearing your thoughts.

Best regards,  
Praveen
"""
        }


def parse_email(text: str):
    parts = text.split("Body:")
    
    subject = parts[0].replace("Subject:", "").strip()
    body = parts[1].strip() if len(parts) > 1 else text

    return {
        "subject": subject,
        "body": body
    }