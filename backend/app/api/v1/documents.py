from fastapi import APIRouter, UploadFile, File, HTTPException, Query

from app.schemas.documents import SearchRequest
from app.services.document_service import (
    extract_text_from_pdf,
    create_chunks
)
from app.services.storage_service import store_chunks
from app.services.search_service import search_similar_chunks


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    max_pages: int = Query(default=1, gt=0)
):
    filename = file.filename or ""

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    file_content = await file.read()

    if not file_content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded PDF is empty."
        )

    try:
        extracted_pages = extract_text_from_pdf(
            file_content,
            max_pages=max_pages
        )

        chunks = create_chunks(extracted_pages)

        stored_chunks = await store_chunks(filename, chunks)

        return {
            "filename": filename,
            "processed_pages": len(extracted_pages),
            "total_chunks": len(chunks),
            "stored_chunks": stored_chunks,
            "chunks": chunks
        }

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Could not process PDF: {str(e)}"
        )


@router.post("/search")
async def search_documents(request: SearchRequest):

    if not request.query.strip():
        raise HTTPException(
            status_code=400,
            detail="Search query cannot be empty."
        )

    if request.top_k <= 0:
        raise HTTPException(
            status_code=400,
            detail="top_k must be greater than zero."
        )

    try:
        results = await search_similar_chunks(
            query=request.query,
            top_k=request.top_k
        )

        return {
            "query": request.query,
            "total_results": len(results),
            "results": results
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )