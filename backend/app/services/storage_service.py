
from app.db.database import SessionLocal
from app.services.embedding_service import generate_embedding

from app.repositories.document_repository import (
    save_chunks,
    get_all_documents,
    delete_document
)


async def store_chunks(
    filename: str,
    user_id: int,
    chunks: list
):
    db = SessionLocal()

    try:
        prepared_chunks = []

        # Step 1: Generate embeddings
        for chunk in chunks:
            embedding = await generate_embedding(chunk["text"])

            prepared_chunks.append({
                **chunk,
                "embedding": embedding
            })

        # Step 2: Save chunks with ownership
        stored_count = save_chunks(
            db=db,
            filename=filename,
            user_id=user_id,
            chunks=prepared_chunks
        )

        return stored_count

    finally:
        db.close()


def list_documents(user_id: int):
    """Return documents belonging to the specified user."""

    db = SessionLocal()

    try:
        documents = get_all_documents(
            db=db,
            user_id=user_id
        )

        return [
            {
                "filename": document_name,
                "total_chunks": total_chunks
            }
            for document_name, total_chunks in documents
        ]

    finally:
        db.close()


def remove_document(filename: str, user_id: int):
    """Delete only the specified user's document."""

    db = SessionLocal()

    try:
        deleted_count = delete_document(
            db=db,
            filename=filename,
            user_id=user_id
        )

        return deleted_count

    finally:
        db.close()
