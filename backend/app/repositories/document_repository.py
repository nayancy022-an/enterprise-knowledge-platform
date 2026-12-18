
from sqlalchemy import func

from app.models.document_chunk import DocumentChunk


def save_chunks(db, filename: str, user_id: int, chunks: list):
    """Replace an existing document belonging to the same user."""

    try:
        db.query(DocumentChunk).filter(
            DocumentChunk.document_name == filename,
            DocumentChunk.user_id == user_id
        ).delete(synchronize_session=False)

        for chunk in chunks:
            db_chunk = DocumentChunk(
                user_id=user_id,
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


def find_similar_chunks(
    db,
    query_embedding: list,
    user_id: int,
    top_k: int = 3
):
    """Find similar chunks only from the specified user's documents."""

    distance = DocumentChunk.embedding.cosine_distance(query_embedding)

    return (
        db.query(
            DocumentChunk,
            (1 - distance).label("similarity_score")
        )
        .filter(DocumentChunk.user_id == user_id)
        .order_by(distance)
        .limit(top_k)
        .all()
    )


def get_all_documents(db, user_id: int):
    """Return documents belonging only to the specified user."""

    return (
        db.query(
            DocumentChunk.document_name,
            func.count(DocumentChunk.id).label("total_chunks")
        )
        .filter(DocumentChunk.user_id == user_id)
        .group_by(DocumentChunk.document_name)
        .order_by(DocumentChunk.document_name)
        .all()
    )


def delete_document(db, filename: str, user_id: int):
    """Delete a document only if it belongs to the specified user."""

    try:
        deleted_count = (
            db.query(DocumentChunk)
            .filter(
                DocumentChunk.document_name == filename,
                DocumentChunk.user_id == user_id
            )
            .delete(synchronize_session=False)
        )

        db.commit()
        return deleted_count

    except Exception:
        db.rollback()
        raise
