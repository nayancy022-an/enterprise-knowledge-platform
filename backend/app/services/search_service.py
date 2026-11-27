
from app.db.database import SessionLocal
from app.services.embedding_service import generate_embedding
from app.repositories.document_repository import find_similar_chunks


async def search_similar_chunks(
    query: str,
    top_k: int = 3
):
    db = SessionLocal()

    try:
        # Step 1: Generate embedding for user query
        query_embedding = await generate_embedding(query)

        # Step 2: Fetch similar chunks using repository
        results = find_similar_chunks(
            db=db,
            query_embedding=query_embedding,
            top_k=top_k
        )

        # Step 3: Prepare search results
        matched_chunks = []

        for chunk in results:
            matched_chunks.append({
                "document_name": chunk.document_name,
                "page_number": chunk.page_number,
                "chunk_index": chunk.chunk_index,
                "content": chunk.content
            })

        return matched_chunks

    finally:
        db.close()
