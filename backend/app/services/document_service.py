from pypdf import PdfReader
from io import BytesIO
import pytesseract
import pypdfium2 as pdfium
import re
import os

# Tesseract executable ka exact Windows path
# Windows: use configured Tesseract path.
# Linux (Render): use system-installed Tesseract.
if os.name == "nt":
    pytesseract.pytesseract.tesseract_cmd = (
        r"C:\Users\nayancy\tesseract.exe"
    )


def extract_text_from_pdf(file_content: bytes, max_pages: int | None = None):
    # Step 1: PDF se normal text extract karne ki koshish
    reader = PdfReader(BytesIO(file_content))

    # Step 2: PDF ko pages ki images mein render karne ke liye open karo
    pdf = pdfium.PdfDocument(file_content)

    extracted_pages = []
    total_pages = len(reader.pages)

    pages_to_process = total_pages
    if max_pages is not None:
        pages_to_process = min(max_pages, total_pages)

    for page_index in range(pages_to_process):
        page_number = page_index + 1

        # Pehle normal PDF text extraction
        text = reader.pages[page_index].extract_text() or ""

        # Agar text nahi mila, toh OCR use karo
        if not text.strip():
            pdf_page = pdf[page_index]
            image = pdf_page.render(scale=2).to_pil()

            text = pytesseract.image_to_string(
                image,
                lang="eng+hin"
            )

        extracted_pages.append({
            "page_number": page_number,
            "text": text.strip()
        })

    pdf.close()
    return extracted_pages

def clean_text(text: str) -> str:
    # Extra spaces remove karo
    text = re.sub(r"[ \t]+", " ", text)

    # Multiple blank lines ko normalize karo
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()

def create_chunks(
    extracted_pages: list,
    chunk_size: int = 1000,
    overlap: int = 200
):
    chunks = []

    for page in extracted_pages:
        page_number = page["page_number"]

        # Pehle page ka text clean karo
        text = clean_text(page["text"])

        if not text:
            continue

        start = 0
        chunk_index = 0

        while start < len(text):
            end = min(start + chunk_size, len(text))

            # Word ko beech mein split hone se bachao
            if end < len(text):
                boundary = text.rfind(" ", start, end)

                if boundary > start + int(chunk_size * 0.7):
                    end = boundary

            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append({
                    "chunk_id": f"page_{page_number}_chunk_{chunk_index}",
                    "page_number": page_number,
                    "chunk_index": chunk_index,
                    "text": chunk_text
                })

                chunk_index += 1

            if end >= len(text):
                break

            start = end - overlap

    return chunks