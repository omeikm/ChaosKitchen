
import asyncio

from services.groq_client import generate_completion


async def main():
    result = await generate_completion(
        messages=[
            {
                "role": "user",
                "content": "Reply with exactly: Chaos Kitchen is ready!"
            }
        ]
    )

    print(result)


if __name__ == "__main__":
    asyncio.run(main())
