
import asyncio
import httpx
from google import genai
from google.genai.errors import ServerError

from app.core.config import settings


async def generate_response(prompt: str) -> str:

    # Gemini Cloud Provider
    if settings.ai_provider.lower() == "gemini":

        if not settings.gemini_api_key:
            raise ValueError("GEMINI_API_KEY is not configured.")

        client = genai.Client(
            api_key=settings.gemini_api_key.get_secret_value()
        )

        try:
            for attempt in range(3):
                try:
                    response = await client.aio.models.generate_content(
                        model=settings.gemini_model,
                        contents=prompt
                    )

                    if not response.text:
                        raise ValueError(
                            "Gemini returned an empty response."
                        )

                    return response.text

                except ServerError as exc:
                    if exc.code != 503 or attempt == 2:
                        raise

                    wait_time = 2 ** (attempt + 1)

                    print(
                        f"Gemini temporarily unavailable. "
                        f"Retrying in {wait_time} seconds..."
                    )

                    await asyncio.sleep(wait_time)

        finally:
            await client.aio.aclose()

    # Local Ollama Provider
    if settings.ai_provider.lower() == "ollama":

        url = f"{settings.ollama_base_url}/api/generate"

        payload = {
            "model": settings.ollama_model,
            "prompt": prompt,
            "stream": False
        }

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()

            result = response.json()

        return result["response"]

    raise ValueError(
        f"Unsupported AI provider: {settings.ai_provider}"
    )
