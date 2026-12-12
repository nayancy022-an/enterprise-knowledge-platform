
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

        # Step 2: Fetch similar chunks with similarity scores
        results = find_similar_chunks(
            db=db,
            query_embedding=query_embedding,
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

        # Step 4: Print similarity scores for debugging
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
