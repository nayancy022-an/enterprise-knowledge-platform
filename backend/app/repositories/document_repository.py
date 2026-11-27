
from app.models.document_chunk import DocumentChunk


def save_chunks(db, filename: str, chunks: list):
    """Save document chunks into the database."""

    try:
        for chunk in chunks:
            db_chunk = DocumentChunk(
                document_name=filename,
                page_number=chunk["page_number"],
                chunk_index=chunk["chunk_index"],
                content=chunk["text"],
                embedding=chunk["embedding"]
            )

            db.add(db_chunk)

        db.commit()

        return len(chunks)

    except Exception:
        db.rollback()
        raise


def find_similar_chunks(db, query_embedding: list, top_k: int = 3):
    """Fetch the most similar document chunks."""

    return (
        db.query(DocumentChunk)
        .order_by(
            DocumentChunk.embedding.cosine_distance(query_embedding)
        )
        .limit(top_k)
        .all()
    )
