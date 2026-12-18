
from app.models.document_chunk import DocumentChunk
from sqlalchemy import func



def save_chunks(db, filename: str, chunks: list):
    """Replace existing document chunks and save the new chunks."""

    try:
        # Step 1: Remove previous chunks of this document
        db.query(DocumentChunk).filter(
            DocumentChunk.document_name == filename
        ).delete(synchronize_session=False)

        # Step 2: Insert newly generated chunks
        for chunk in chunks:
            db_chunk = DocumentChunk(
                document_name=filename,
                page_number=chunk["page_number"],
                chunk_index=chunk["chunk_index"],
                content=chunk["text"],
                embedding=chunk["embedding"]
            )

            db.add(db_chunk)

        # Step 3: Commit deletion and insertion together
        db.commit()

        return len(chunks)

    except Exception:
        db.rollback()
        raise




def find_similar_chunks(db, query_embedding: list, top_k: int = 3):
    """Fetch similar document chunks with cosine similarity scores."""

    distance = DocumentChunk.embedding.cosine_distance(query_embedding)

    return (
        db.query(
            DocumentChunk,
            (1 - distance).label("similarity_score")
        )
        .order_by(distance)
        .limit(top_k)
        .all()
    )

def get_all_documents(db):
    """Return all uploaded documents with their chunk counts."""

    return (
        db.query(
            DocumentChunk.document_name,
            func.count(DocumentChunk.id).label("total_chunks")
        )
        .group_by(DocumentChunk.document_name)
        .order_by(DocumentChunk.document_name)
        .all()
    )


def delete_document(db, filename: str):
    """Delete all chunks belonging to a document."""

    try:
        deleted_count = (
            db.query(DocumentChunk)
            .filter(
                DocumentChunk.document_name == filename
            )
            .delete(synchronize_session=False)
        )

        db.commit()

        return deleted_count

    except Exception:
        db.rollback()
        raise