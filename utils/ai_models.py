import os

from groq import Groq


def ai_model(system_prompt:str, user_prompt:str, temp: float):
    client = Groq(
        api_key=os.environ.get("GROQ_API_KEY"),
    )

    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role":"user",
                "content": user_prompt
            }
        ],
        model="openai/gpt-oss-120b",
        temperature= temp
    )

    output = chat_completion.choices[0].message.content or ""

    return output
