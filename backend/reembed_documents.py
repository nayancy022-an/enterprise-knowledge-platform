
import asyncio

from app.core.config import settings
from app.db.database import SessionLocal
from app.models.document_chunk import DocumentChunk
from app.services.embedding_service import generate_embedding
from app.models.user import User


BATCH_SIZE = 10


async def reembed_documents():

    if settings.ai_provider.lower() != "gemini":
        raise ValueError(
            "Set AI_PROVIDER=gemini in .env before migration."
        )

    db = SessionLocal()

    try:
        total_chunks = db.query(DocumentChunk).count()

        print(f"Total chunks to migrate: {total_chunks}")

        processed = 0

        while processed < total_chunks:

            chunks = (
                db.query(DocumentChunk)
                .order_by(DocumentChunk.id)
                .offset(processed)
                .limit(BATCH_SIZE)
                .all()
            )

            if not chunks:
                break

            print(
                f"\nProcessing batch: "
                f"{processed + 1} to {processed + len(chunks)}"
            )

            try:
                for chunk in chunks:

                    embedding = await generate_embedding(
                        chunk.content,
                        task_type="RETRIEVAL_DOCUMENT"
                    )

                    chunk.embedding = embedding

                    print(
                        f"Updated chunk ID: {chunk.id} | "
                        f"Document: {chunk.document_name}"
                    )

                db.commit()

            except Exception:
                db.rollback()
                raise

            processed += len(chunks)

            print(
                f"Progress: {processed}/{total_chunks} chunks completed"
            )

        print("\nMigration completed successfully!")

    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(reembed_documents())