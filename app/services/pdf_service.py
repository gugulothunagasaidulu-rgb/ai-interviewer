from pathlib import Path

import fitz


class PDFProcessingError(Exception):
    pass


def validate_pdf(path: Path, mime: str, size_limit: int) -> None:
    if path.stat().st_size == 0:
        raise PDFProcessingError("The PDF file is empty")
    if path.stat().st_size > size_limit:
        raise PDFProcessingError(f"The PDF exceeds the {size_limit // (1024 * 1024)} MB limit")
    if mime not in ("application/pdf", "application/x-pdf"):
        raise PDFProcessingError("Only PDF files are supported")
    with path.open("rb") as stream:
        if stream.read(5) != b"%PDF-":
            raise PDFProcessingError("The uploaded file is not a valid PDF")


def extract_text(path: Path) -> str:
    try:
        with fitz.open(path) as document:
            if document.is_encrypted:
                raise PDFProcessingError("Password-protected PDFs are not supported")
            text = "\n".join(page.get_text("text") for page in document)
    except PDFProcessingError:
        raise
    except Exception as exc:
        raise PDFProcessingError("The PDF could not be read or is malformed") from exc
    text = " ".join(text.split())
    if len(text) < 40:
        raise PDFProcessingError("This appears to be a scanned or image-only PDF. OCR is not supported in the MVP.")
    return text
