import requests

from app.config import (
    OLLAMA_URL,
    OLLAMA_MODEL
)


def generate_answer(question, evidence):

    prompt = f"""

    You are a customer analytics assistant.

    Analyze customer behavior using the supplied evidence.

    Rules:

    1. Use only supplied evidence.
    2. Do not invent customer facts.
    3. Distinguish observed behavior from interpretation.
    4. Explain purchasing patterns.
    5. Identify relationships between searches and purchases.
    6. Do not invent financial calculations.
    7. Mention when information is insufficient.

    CUSTOMER DATA:

    {evidence}

    QUESTION:

    {question}

    """

    response = requests.post(

        f"{OLLAMA_URL}/api/chat",

        json={

            "model": OLLAMA_MODEL,

            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            "stream": False,

            "options": {
                "temperature": 0.2
            }

        },

        timeout=180

    )

    response.raise_for_status()

    return response.json()["message"]["content"]