import hashlib
from datetime import timedelta
from urllib.parse import parse_qs, urlsplit

import scrapy
from scrapy.http import Response

from db.models.remate_document_model import RemateDocument
from db.postgres import SessionLocal
from helpers.clock import portal_today
from helpers.database_handler import DatabaseHandler
from helpers.encryption import DocumentCipher
from helpers.pdf_text import extract_text
from helpers.url_builder import URLBuilder

MAX_DOCUMENT_BYTES = 50 * 1024 * 1024


class RemateDocumentsSpider(scrapy.Spider):
    """Downloads the documents of stored remates and keeps them encrypted at rest.

    Remates published in the last N days are visited; only documents not stored yet are downloaded.

    Usage:
      scrapy crawl fetchRemateDocumentsSpider            # remates of the last 7 days
      scrapy crawl fetchRemateDocumentsSpider -a days=30

    Needs DOCUMENTS_ENCRYPTION_KEYS (see helpers/encryption.py).
    """

    name = "fetchRemateDocumentsSpider"
    custom_settings = {"DOWNLOAD_MAXSIZE": MAX_DOCUMENT_BYTES}

    def __init__(self, days: str = "7", *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Fail at start-up, not after downloading, when the key is missing
        self._cipher = DocumentCipher.from_env()
        self._db_handler = DatabaseHandler(SessionLocal())
        self.published_since = portal_today() - timedelta(days=int(days))
        self.saved = 0
        self.without_text = 0
        self.rejected = 0
        self.already_stored = 0
        self.stored: set[str] = set()

    async def start(self):
        # Detail pages and files are served with the session cookie the home page sets.
        yield scrapy.Request(URLBuilder.HOME_URL, callback=self.request_detail_pages)

    def request_detail_pages(self, response: Response):
        # Every remate in the window is revisited (one light request each): a remate may have
        # gained a document since the last run, or a previous download may have failed.
        # Only files that are not stored yet are downloaded.
        remates = self._db_handler.fetch_remates_published_since(self.published_since)
        self.stored = self._db_handler.stored_document_uuids([r.article_id for r in remates])
        self.logger.info(
            f"{len(remates)} remates since {self.published_since}; "
            f"{len(self.stored)} of their documents already stored."
        )
        for remate in remates:
            yield scrapy.Request(
                remate.detail_url,
                callback=self.parse_detail,
                cb_kwargs={"article_id": remate.article_id},
            )

    def parse_detail(self, response: Response, article_id: str):
        rows = response.css("div.docs-publicacion table tbody tr")
        if not rows:
            self.logger.info(f"Remate {article_id} has no documents.")
        for row in rows:
            link = row.css("a[href*='get_file']")
            href = link.attrib.get("href")
            file_uuid = parse_qs(urlsplit(href or "").query).get("uuid", [None])[0]
            if not href or not file_uuid:
                continue
            if file_uuid in self.stored:
                self.already_stored += 1
                continue
            yield scrapy.Request(
                response.urljoin(href),
                callback=self.save_document,
                cb_kwargs={
                    "article_id": article_id,
                    "file_uuid": file_uuid,
                    "name": " ".join(link.css("::text").get("").split()),
                },
            )

    def save_document(self, response: Response, article_id: str, file_uuid: str, name: str):
        content = response.body
        content_type = (response.headers.get(b"Content-Type") or b"").decode().split(";")[0] or None
        if self.is_web_page(content, content_type):
            # An error or login page served with 200 instead of the file: storing it would mark
            # the remate as done with a document that is not one, so it is retried next run.
            self.logger.warning(
                f"Remate {article_id}: got a web page instead of '{name}', skipped."
            )
            self.rejected += 1
            return
        text = extract_text(content) if content.startswith(b"%PDF") else None
        if not text:
            self.without_text += 1

        self._db_handler.save_remate_document(
            RemateDocument(
                file_uuid=file_uuid,
                remate_article_id=article_id,
                name=name,
                content_type=content_type,
                size_bytes=len(content),
                sha256=hashlib.sha256(content).hexdigest(),
                content_encrypted=self._cipher.encrypt(content),
                text_encrypted=self._cipher.encrypt(text.encode()) if text is not None else None,
                text_chars=len(text) if text is not None else None,
            )
        )
        self.saved += 1

    @staticmethod
    def is_web_page(content: bytes, content_type: str | None) -> bool:
        if content_type in ("text/html", "application/xhtml+xml"):
            return True
        return content.lstrip()[:15].lower().startswith((b"<!doctype html", b"<html"))

    def closed(self, reason):
        self.logger.info(
            f"Saved {self.saved} documents encrypted ({self.without_text} without a text layer, "
            f"{self.rejected} rejected as web pages, {self.already_stored} already stored)."
        )
        self._db_handler.close()
