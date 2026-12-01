import hashlib
from pathlib import Path

import pytest
from scrapy.http import Response

from helpers.encryption import DocumentCipher, MissingEncryptionKeyError
from scraper.spiders.fetch_remate_documents_spider import RemateDocumentsSpider

PDF = (Path(__file__).parent / "fixtures" / "aviso_remate.pdf").read_bytes()


def make_spider(fake_db):
    spider = RemateDocumentsSpider()
    spider._db_handler = fake_db
    return spider


def file_response(body, content_type=b"application/pdf;charset=UTF-8"):
    return Response(
        url="https://publicacionesprocesales.ramajudicial.gov.co/c/document_library/get_file",
        body=body,
        headers={b"Content-Type": content_type},
    )


def test_detail_page_requests_each_document_with_its_portal_uuid(
    encryption_key, fake_db, html_response
):
    spider = make_spider(fake_db)

    (request,) = spider.parse_detail(html_response("remate_detail.html"), article_id="283679150")

    assert request.url.startswith("https://publicacionesprocesales.ramajudicial.gov.co/c/")
    assert "uuid=d0a34f7c-5006-ffc5-644b-8c26e1f86307" in request.url
    assert request.cb_kwargs == {
        "article_id": "283679150",
        "file_uuid": "d0a34f7c-5006-ffc5-644b-8c26e1f86307",
        "name": "100 ActaDiligenciaRemate (2).pdf",
    }


def test_documents_are_stored_encrypted_with_their_text_and_checksum(encryption_key, fake_db):
    spider = make_spider(fake_db)

    spider.save_document(file_response(PDF), "283679150", "uuid-1", "aviso.pdf")

    (document,) = fake_db.documents
    assert b"%PDF" not in document.content_encrypted
    assert b"REMATE" not in document.text_encrypted
    cipher = DocumentCipher([encryption_key])
    assert cipher.decrypt(document.content_encrypted) == PDF
    assert "AVISO DE REMATE" in cipher.decrypt(document.text_encrypted).decode()
    assert document.sha256 == hashlib.sha256(PDF).hexdigest()
    assert document.size_bytes == len(PDF)
    assert document.content_type == "application/pdf"
    assert document.text_chars and document.text_chars > 0


def test_a_file_that_is_not_a_pdf_is_kept_without_text(encryption_key, fake_db):
    spider = make_spider(fake_db)

    spider.save_document(file_response(b"PK\x03\x04 docx", b"application/zip"), "1", "u", "a.docx")

    (document,) = fake_db.documents
    assert document.text_encrypted is None
    assert document.text_chars is None
    assert spider.without_text == 1


def test_the_spider_refuses_to_start_without_a_key(monkeypatch):
    monkeypatch.delenv("DOCUMENTS_ENCRYPTION_KEYS", raising=False)

    with pytest.raises(MissingEncryptionKeyError):
        RemateDocumentsSpider()


def test_a_web_page_served_instead_of_the_file_is_not_stored(encryption_key, fake_db):
    spider = make_spider(fake_db)
    error_page = b"<!DOCTYPE html><html><body>Sesion expirada</body></html>"

    spider.save_document(file_response(error_page, b"text/html;charset=UTF-8"), "1", "u", "a.pdf")

    assert fake_db.documents == []
    assert spider.rejected == 1


def test_a_web_page_is_detected_even_with_a_misleading_content_type(encryption_key, fake_db):
    spider = make_spider(fake_db)

    spider.save_document(file_response(b"  <html><body>Error</body></html>"), "1", "u", "a.pdf")

    assert fake_db.documents == []


def test_files_already_stored_are_not_downloaded_again(encryption_key, fake_db, html_response):
    spider = make_spider(fake_db)
    spider.stored = {"d0a34f7c-5006-ffc5-644b-8c26e1f86307"}

    requests = list(
        spider.parse_detail(html_response("remate_detail.html"), article_id="283679150")
    )

    assert requests == []
    assert spider.already_stored == 1
