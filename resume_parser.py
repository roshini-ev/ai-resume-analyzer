"""Resume file validation and text extraction for PDF and DOCX files."""

import os
import re
import pymupdf
import docx

ALLOWED_EXTENSIONS = {".pdf", ".docx"}
MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB


class ResumeParseError(Exception):
    """Raised when a resume file is invalid, corrupted, or empty."""


def validate_file(filename, file_size):
    """Validate file extension and size before parsing."""
    if not filename:
        raise ResumeParseError("No file selected. Please upload a PDF or DOCX resume.")

    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ResumeParseError(
            f"Unsupported file format '{ext or 'unknown'}'. Please upload a PDF or DOCX file."
        )

    if file_size == 0:
        raise ResumeParseError("The uploaded file is empty (0 bytes).")

    if file_size > MAX_FILE_SIZE_BYTES:
        raise ResumeParseError(
            f"File size exceeds the 5 MB limit ({file_size / (1024 * 1024):.2f} MB)."
        )

    return ext


def _clean_extracted_text(text):
    """Normalize whitespace while preserving line structure for section parsing."""
    if not text:
        return ""
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\x00", "")
    lines = []
    for line in text.split("\n"):
        cleaned = re.sub(r"[ \t]+", " ", line).strip()
        lines.append(cleaned)
    # Collapse 3+ consecutive blank lines into 2
    normalized = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    return normalized


def extract_text_from_pdf(file_path):
    """Extract text from a PDF file using PyMuPDF."""
    try:
        doc = pymupdf.open(file_path)
    except Exception as exc:
        raise ResumeParseError(f"Could not open PDF file. It may be corrupted: {exc}") from exc

    try:
        if doc.is_encrypted:
            raise ResumeParseError(
                "The PDF file is password-protected. Please upload an unlocked PDF."
            )
        pages_text = []
        for page in doc:
            pages_text.append(page.get_text("text"))
        return _clean_extracted_text("\n".join(pages_text))
    except ResumeParseError:
        raise
    except Exception as exc:
        raise ResumeParseError(f"Failed to read PDF content: {exc}") from exc
    finally:
        doc.close()


def extract_text_from_docx(file_path):
    """Extract text from paragraphs and tables in a DOCX file."""
    try:
        document = docx.Document(file_path)
    except Exception as exc:
        raise ResumeParseError(f"Could not open DOCX file. It may be corrupted: {exc}") from exc

    parts = []
    for para in document.paragraphs:
        if para.text and para.text.strip():
            parts.append(para.text.strip())

    for table in document.tables:
        for row in table.rows:
            row_cells = [cell.text.strip() for cell in row.cells if cell.text and cell.text.strip()]
            if row_cells:
                parts.append(" | ".join(dict.fromkeys(row_cells)))

    return _clean_extracted_text("\n".join(parts))


def parse_resume(file_path, original_filename):
    """Validate and extract text + basic stats from a resume file."""
    if not os.path.exists(file_path):
        raise ResumeParseError("Uploaded file could not be located on the server.")

    file_size = os.path.getsize(file_path)
    ext = validate_file(original_filename, file_size)

    if ext == ".pdf":
        text = extract_text_from_pdf(file_path)
    else:
        text = extract_text_from_docx(file_path)

    if not text or len(text.split()) < 5:
        raise ResumeParseError(
            "No readable text could be extracted from this file. "
            "If it is a scanned image PDF, please upload a text-based PDF or DOCX."
        )

    words = text.split()
    return {
        "text": text,
        "file_type": ext.lstrip(".").upper(),
        "file_size": file_size,
        "word_count": len(words),
    }
