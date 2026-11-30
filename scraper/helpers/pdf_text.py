import io
import logging

from pypdf import PdfReader
from pypdf.errors import PdfReadError

logger = logging.getLogger(__name__)


def extract_text(pdf: bytes) -> str | None:
    """Text of every page, or None when the file is not a readable PDF.

    Scanned documents (images only) return an empty string; they would need OCR.
    """
    try:
        reader = PdfReader(io.BytesIO(pdf))
        return "\n".join(page.extract_text() or "" for page in reader.pages).strip()
    except (PdfReadError, ValueError, KeyError) as error:
        logger.warning(f"Could not read PDF text: {error}")
        return None
