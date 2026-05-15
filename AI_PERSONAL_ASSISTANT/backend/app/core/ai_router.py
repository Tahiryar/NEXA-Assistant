from groq import Groq
from app.config import GROQ_API_KEY, GROQ_MODEL

client = Groq(api_key=GROQ_API_KEY)


def ai_detect_intent(user_input: str):

    system_prompt = """
You are an AI assistant router.

You must classify user input into ONLY one intent:

Available intents:
- chat
- reminder
- email
- lms
- task

Return ONLY valid JSON:
{
  "intent": "chat",
  "message": "original user input"
}
"""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input}
        ],
        temperature=0
    )

    return response.choices[0].message.content