import httpx
from app.core.config import settings


async def generate_embedding(text: str) -> list[float]:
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