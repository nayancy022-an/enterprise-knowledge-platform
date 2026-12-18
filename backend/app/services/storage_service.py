
from app.db.database import SessionLocal
from app.services.embedding_service import generate_embedding
from app.repositories.document_repository import (
    save_chunks,
    get_all_documents,
    delete_document
)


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


def list_documents():
    """Return all uploaded documents with their chunk counts."""

    db = SessionLocal()

    try:
        documents = get_all_documents(db)

        return [
            {
                "filename": document_name,
                "total_chunks": total_chunks
            }
            for document_name, total_chunks in documents
        ]

    finally:
        db.close()


def remove_document(filename: str):
    """Delete a document and all its stored chunks."""

    db = SessionLocal()

    try:
        deleted_count = delete_document(
            db=db,
            filename=filename
        )

        return deleted_count

    finally:
        db.close()
