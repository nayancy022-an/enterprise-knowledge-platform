
from fastapi.testclient import TestClient

from app.main import app
import app.api.v1.documents as documents_api


client = TestClient(app)


def test_list_documents_success(monkeypatch):
    """Test retrieving all uploaded documents."""

    mock_documents = [
        {
            "filename": "Iot_notes2.pdf",
            "total_chunks": 5
        }
    ]

    monkeypatch.setattr(
        documents_api,
        "list_documents",
        lambda: mock_documents
    )

    response = client.get("/documents/")

    assert response.status_code == 200
    assert response.json()["total_documents"] == 1
    assert response.json()["documents"] == mock_documents


def test_delete_document_success(monkeypatch):
    """Test successful document deletion."""

    monkeypatch.setattr(
        documents_api,
        "remove_document",
        lambda filename: 4
    )

    response = client.delete("/documents/Resume_SDE.pdf")

    assert response.status_code == 200
    assert response.json()["filename"] == "Resume_SDE.pdf"
    assert response.json()["deleted_chunks"] == 4


def test_delete_document_not_found(monkeypatch):
    """Test deleting a document that does not exist."""

    monkeypatch.setattr(
        documents_api,
        "remove_document",
        lambda filename: 0
    )

    response = client.delete("/documents/Unknown.pdf")

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found."
