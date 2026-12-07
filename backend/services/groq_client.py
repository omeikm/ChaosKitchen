
import os

from dotenv import load_dotenv
from groq import AsyncGroq


load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

if not API_KEY:
    raise RuntimeError("GROQ_API_KEY is not configured")

client = AsyncGroq(api_key=API_KEY)


async def generate_completion(
    messages: list[dict],
    response_format: dict | None = None,
):
    response = await client.chat.completions.create(
        model=MODEL,
        messages=messages,
        response_format=response_format,
    )

    return response.choices[0].message.content
