
from app.db.database import SessionLocal
from app.services.embedding_service import generate_embedding
from app.repositories.document_repository import save_chunks


async def store_chunks(filename: str, chunks: list):
    db = SessionLocal()

    try:
        prepared_chunks = []

        # Step 1: Generate embeddings for all chunks
        for chunk in chunks:
            embedding = await generate_embedding(chunk["text"])

            prepared_chunks.append({
                **chunk,
                "embedding": embedding
            })

        # Step 2: Save chunks using repository
        stored_count = save_chunks(
            db=db,
            filename=filename,
            chunks=prepared_chunks
        )

        return stored_count

    finally:
        db.close()
