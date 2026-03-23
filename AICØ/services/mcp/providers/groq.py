from groq import Groq
import os

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise Exception("GROQ_API_KEY not set")

client = Groq(api_key=GROQ_API_KEY)


def ask_groq(prompt: str) -> str:

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",

        messages=[
            {
                "role": "system",
                "content": "You are an expert startup analyst producing detailed consulting-style reports."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],

        temperature=0.7,

        max_tokens=6000,

        top_p=0.9,

        stream=False
    )

    if not completion.choices:
        raise Exception("Groq returned empty response")

    return completion.choices[0].message.content.strip()