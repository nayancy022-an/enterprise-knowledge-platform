
import httpx
from google import genai
from google.genai import types

from app.core.config import settings


async def generate_embedding(
    text: str,
    task_type: str = "RETRIEVAL_DOCUMENT"
) -> list[float]:

    # Gemini Cloud Provider
    if settings.ai_provider.lower() == "gemini":

        if not settings.gemini_api_key:
            raise ValueError("GEMINI_API_KEY is not configured.")

        client = genai.Client(
            api_key=settings.gemini_api_key.get_secret_value()
        )

        try:
            response = await client.aio.models.embed_content(
                model=settings.gemini_embedding_model,
                contents=text,
                config=types.EmbedContentConfig(
                    task_type=task_type,
                    output_dimensionality=settings.gemini_embedding_dimensions
                )
            )

            if not response.embeddings:
                raise ValueError("Gemini returned an empty embedding.")

            embedding = response.embeddings[0].values

            if len(embedding) != settings.gemini_embedding_dimensions:
                raise ValueError(
                    f"Expected {settings.gemini_embedding_dimensions} dimensions, "
                    f"received {len(embedding)}."
                )

            return embedding

        finally:
            await client.aio.aclose()

    # Local Ollama Provider
    if settings.ai_provider.lower() == "ollama":

        url = f"{settings.ollama_base_url}/api/embeddings"

        payload = {
            "model": "nomic-embed-text",
            "prompt": text
        }

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()

            result = response.json()

        return result["embedding"]

    raise ValueError(
        f"Unsupported AI provider: {settings.ai_provider}"
    )
