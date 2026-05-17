"""Document parser — extracts text from PDF and DOCX files."""

import fitz  # PyMuPDF
import io


def parse_document(content: bytes, filename: str) -> str:
    """
    Smart parser: tries text extraction first (fast),
    handles both PDF and DOCX formats.
    """
    lower_name = filename.lower()

    if lower_name.endswith(".pdf"):
        return parse_pdf(content)
    elif lower_name.endswith(".docx"):
        return parse_docx(content)
    elif lower_name.endswith(".txt"):
        return content.decode("utf-8", errors="replace")
    else:
        raise ValueError(f"Unsupported file type: {filename}. Supported: .pdf, .docx, .txt")


def parse_pdf(content: bytes) -> str:
    """Extract text from PDF using PyMuPDF."""
    doc = fitz.open(stream=content, filetype="pdf")
    text_parts = []
    for page_num, page in enumerate(doc, 1):
        page_text = page.get_text()
        if page_text.strip():
            text_parts.append(f"--- Page {page_num} ---\n{page_text}")
    doc.close()

    full_text = "\n\n".join(text_parts)

    if len(full_text.strip()) < 50:
        raise ValueError(
            "PDF appears to be scanned/image-based. "
            "Text extraction yielded minimal content. "
            "Please upload a text-based PDF or DOCX file."
        )

    return full_text


def parse_docx(content: bytes) -> str:
    """Extract text from DOCX using python-docx."""
    from docx import Document

    doc = Document(io.BytesIO(content))
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return "\n\n".join(paragraphs)
