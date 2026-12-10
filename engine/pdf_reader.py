"""
STEP 1: Read the PDF.

pdfplumber opens the PDF and pulls out the text, page by page.
No AI here. It is just reading the characters that are in the file.

Limit: a scanned paper (a photo of a page) has no text inside, only an image.
For those we would need OCR (text recognition). That is a planned later layer.
"""
import pdfplumber


def read_pdf_text(file) -> str:
    """Return all text from a PDF. `file` can be a path or an uploaded file object."""
    pages = []
    with pdfplumber.open(file) as pdf:
        for number, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            pages.append(f"--- Page {number} ---\n{text}")
    full_text = "\n\n".join(pages)
    if len(full_text.replace("--- Page", "").strip()) < 50:
        raise ValueError(
            "Almost no text found in this PDF. It may be a scanned image. "
            "OCR is not added yet."
        )
    return full_text
