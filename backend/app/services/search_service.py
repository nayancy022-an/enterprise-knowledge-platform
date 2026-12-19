
from app.db.database import SessionLocal
from app.services.embedding_service import generate_embedding
from app.repositories.document_repository import find_similar_chunks


async def search_similar_chunks(
    query: str,
    user_id: int,
    top_k: int = 3
):
    db = SessionLocal()

    try:
        # Step 1: Generate query embedding
        query_embedding = await generate_embedding(
    query,
    task_type="RETRIEVAL_QUERY"
)

        # Step 2: Search only within the user's documents
        results = find_similar_chunks(
            db=db,
            query_embedding=query_embedding,
            user_id=user_id,
            top_k=top_k
        )

        # Step 3: Prepare search results
        matched_chunks = []

        for chunk, similarity_score in results:
            matched_chunks.append({
                "document_name": chunk.document_name,
                "page_number": chunk.page_number,
                "chunk_index": chunk.chunk_index,
                "content": chunk.content,
                "similarity_score": float(similarity_score)
            })

        # Step 4: Debug retrieval scores
        print("\n--- RETRIEVAL SIMILARITY SCORES ---")

        for chunk in matched_chunks:
            print(
                f"Document: {chunk['document_name']} | "
                f"Page: {chunk['page_number']} | "
                f"Similarity: {chunk['similarity_score']:.4f}"
            )

        print("-----------------------------------\n")

        return matched_chunks

    finally:
        db.close()
