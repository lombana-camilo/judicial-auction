import io
import logging

from pypdf import PdfReader
from pypdf.errors import PyPdfError

logger = logging.getLogger(__name__)

# Malformed input surfaces as pypdf's own errors (including LimitReachedError for oversized
# content streams) or as ValueError/KeyError from broken objects.
PDF_ERRORS = (PyPdfError, ValueError, KeyError)


def extract_text(pdf: bytes) -> str | None:
    """Text of every readable page, or None when the file cannot be opened as a PDF.

    A page that fails is skipped, so one oversized or broken page does not lose the rest.
    Scanned documents (images only) return an empty string; they would need OCR.
    """
    try:
        reader = PdfReader(io.BytesIO(pdf))
        pages = list(reader.pages)
    except PDF_ERRORS as error:
        logger.warning(f"Could not open PDF: {error}")
        return None

    texts = []
    for number, page in enumerate(pages, start=1):
        try:
            texts.append(page.extract_text() or "")
        except PDF_ERRORS as error:
            logger.warning(f"Skipped page {number} of {len(pages)}: {error}")
    return "\n".join(texts).strip()
