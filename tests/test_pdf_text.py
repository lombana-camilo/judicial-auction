from pathlib import Path

from pypdf.errors import LimitReachedError

from helpers import pdf_text

PDF = (Path(__file__).parent / "fixtures" / "aviso_remate.pdf").read_bytes()


def test_text_of_a_valid_pdf():
    assert "AVISO DE REMATE" in (pdf_text.extract_text(PDF) or "")


def test_a_file_that_is_not_a_pdf_gives_none():
    assert pdf_text.extract_text(b"%PDF-1.4 truncated") is None


def test_a_page_over_pypdf_limits_is_skipped_and_the_rest_kept(monkeypatch):
    class Page:
        def __init__(self, text):
            self.text = text

        def extract_text(self):
            if self.text is None:
                raise LimitReachedError("Reached maximum number of tokens per stream.")
            return self.text

    class Reader:
        def __init__(self, _stream):
            self.pages = [Page("page one"), Page(None), Page("page three")]

    monkeypatch.setattr(pdf_text, "PdfReader", Reader)

    assert pdf_text.extract_text(b"%PDF") == "page one\npage three"
