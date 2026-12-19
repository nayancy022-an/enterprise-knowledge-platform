
from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Query,
    Depends
)

from app.schemas.documents import SearchRequest

from app.services.document_service import (
    extract_text_from_pdf,
    create_chunks
)

from app.services.storage_service import (
    store_chunks,
    list_documents,
    remove_document
)

from app.services.search_service import search_similar_chunks

from app.api.dependencies import get_current_user
from app.models.user import User


router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    max_pages: int | None = Query(default=None, gt=0),
    current_user: User = Depends(get_current_user)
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

        stored_chunks = await store_chunks(
            filename=filename,
            user_id=current_user.id,
            chunks=chunks
        )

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
async def search_documents(
    request: SearchRequest,
    current_user: User = Depends(get_current_user)
):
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
            user_id=current_user.id,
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


@router.get("/")
def get_documents(
    current_user: User = Depends(get_current_user)
):
    try:
        documents = list_documents(
            user_id=current_user.id
        )

        return {
            "total_documents": len(documents),
            "documents": documents
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Could not retrieve documents: {str(e)}"
        )


@router.delete("/{filename}")
def delete_uploaded_document(
    filename: str,
    current_user: User = Depends(get_current_user)
):
    try:
        deleted_count = remove_document(
            filename=filename,
            user_id=current_user.id
        )

        if deleted_count == 0:
            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        return {
            "message": "Document deleted successfully.",
            "filename": filename,
            "deleted_chunks": deleted_count
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Could not delete document: {str(e)}"
        )
