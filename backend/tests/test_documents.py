
import pytest
from types import SimpleNamespace
from fastapi.testclient import TestClient

from app.main import app
from app.api.dependencies import get_current_user
import app.api.v1.documents as documents_api


client = TestClient(app)


@pytest.fixture(autouse=True)
def override_current_user():
    """Provide a mock authenticated user for document API tests."""

    mock_user = SimpleNamespace(
        id=1,
        email="testuser@example.com"
    )

    app.dependency_overrides[get_current_user] = lambda: mock_user

    yield

    app.dependency_overrides.pop(get_current_user, None)


def test_list_documents_success(monkeypatch):
    """Test retrieving only the current user's documents."""

    mock_documents = [
        {
            "filename": "Iot_notes2.pdf",
            "total_chunks": 5
        }
    ]

    def mock_list_documents(user_id):
        assert user_id == 1
        return mock_documents

    monkeypatch.setattr(
        documents_api,
        "list_documents",
        mock_list_documents
    )

    response = client.get("/documents/")

    assert response.status_code == 200
    assert response.json()["total_documents"] == 1
    assert response.json()["documents"] == mock_documents


def test_search_documents_success(monkeypatch):
    """Test searching within the current user's documents."""

    mock_results = [
        {
            "document_name": "Iot_notes2.pdf",
            "page_number": 1,
            "chunk_index": 0,
            "content": "RFID is a wireless communication technology.",
            "similarity_score": 0.85
        }
    ]

    async def mock_search(query, user_id, top_k):
        assert user_id == 1
        assert query == "What is RFID?"
        assert top_k == 3
        return mock_results

    monkeypatch.setattr(
        documents_api,
        "search_similar_chunks",
        mock_search
    )

    response = client.post(
        "/documents/search",
        json={
            "query": "What is RFID?",
            "top_k": 3
        }
    )

    assert response.status_code == 200
    assert response.json()["total_results"] == 1
    assert response.json()["results"] == mock_results


def test_delete_document_success(monkeypatch):
    """Test deleting a document owned by the current user."""

    def mock_remove_document(filename, user_id):
        assert filename == "Resume_SDE.pdf"
        assert user_id == 1
        return 4

    monkeypatch.setattr(
        documents_api,
        "remove_document",
        mock_remove_document
    )

    response = client.delete("/documents/Resume_SDE.pdf")

    assert response.status_code == 200
    assert response.json()["filename"] == "Resume_SDE.pdf"
    assert response.json()["deleted_chunks"] == 4


def test_delete_document_not_found(monkeypatch):
    """Test deleting a document that does not exist."""

    def mock_remove_document(filename, user_id):
        assert user_id == 1
        return 0

    monkeypatch.setattr(
        documents_api,
        "remove_document",
        mock_remove_document
    )

    response = client.delete("/documents/Unknown.pdf")

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found."
