from app.services.rag_service import validate_citations


FALLBACK_MESSAGE = (
    "I could not find this information in the uploaded documents."
)


SOURCES = [
    {
        "source": "Source 1",
        "document_name": "Iot_notes2.pdf",
        "page_number": 1,
        "chunk_index": 0
    },
    {
        "source": "Source 2",
        "document_name": "Iot_notes2.pdf",
        "page_number": 2,
        "chunk_index": 0
    },
    {
        "source": "Source 3",
        "document_name": "Iot_notes2.pdf",
        "page_number": 2,
        "chunk_index": 1
    }
]


def test_valid_citation():
    answer = "RFID uses electromagnetic fields [Source 1]."

    result = validate_citations(answer, SOURCES)

    assert result["answer"] == answer
    assert len(result["sources"]) == 1
    assert result["sources"][0]["source"] == "Source 1"


def test_missing_citation():
    answer = "RFID uses electromagnetic fields."

    result = validate_citations(answer, SOURCES)

    assert result["answer"] == FALLBACK_MESSAGE
    assert result["sources"] == []


def test_invalid_citation():
    answer = "RFID uses electromagnetic fields [Source 5]."

    result = validate_citations(answer, SOURCES)

    assert result["answer"] == FALLBACK_MESSAGE
    assert result["sources"] == []