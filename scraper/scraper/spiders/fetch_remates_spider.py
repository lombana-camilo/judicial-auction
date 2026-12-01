import re
from datetime import date, timedelta
from urllib.parse import parse_qs, urlsplit

import scrapy
from scrapy.http import Response

from db.models.remate_model import Remate
from db.postgres import SessionLocal
from enums.publication_types import PublicationType
from helpers.clock import portal_today
from helpers.database_handler import DatabaseHandler
from helpers.url_builder import URLBuilder

PAGE_COUNT = re.compile(r"Página\s+\d+\s+de\s+([\d.]+)")
ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


class RematesSpider(scrapy.Spider):
    """Judicial auction notices published in the last N days.

    Usage:
      scrapy crawl fetchRematesSpider                 # active municipalities, last 7 days
      scrapy crawl fetchRematesSpider -a days=30      # a longer window
      scrapy crawl fetchRematesSpider -a all=1        # the whole country
    """

    name = "fetchRematesSpider"

    def __init__(self, days: str = "7", *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._db_handler = DatabaseHandler(SessionLocal())
        # The portal's end date is exclusive: tomorrow includes today's notices
        self.date_to = portal_today() + timedelta(days=1)
        self.date_from = self.date_to - timedelta(days=int(days))
        self.saved = 0

    async def start(self):
        # The listing only answers with the session cookie the home page sets.
        yield scrapy.Request(URLBuilder.HOME_URL, callback=self.request_listings)

    def request_listings(self, response: Response):
        if getattr(self, "all", "0") == "1":
            municipality_ids = [""]  # no filter: the whole country
        else:
            municipalities = self._db_handler.fetch_municipalities(only_active=True)
            if not municipalities:
                self.logger.warning(
                    "No active municipalities. Mark some as active, or pass -a all=1."
                )
                return
            municipality_ids = [m.id_municipality for m in municipalities]

        whole_country = municipality_ids == [""]
        scope = "whole country" if whole_country else f"{len(municipality_ids)} municipalities"
        self.logger.info(f"Remates from {self.date_from} to {self.date_to} (exclusive), {scope}.")
        for municipality_id in municipality_ids:
            yield self._listing_request(municipality_id, page=1)

    def _listing_request(self, municipality_id: str, page: int) -> scrapy.Request:
        url = URLBuilder.listing_url(
            PublicationType.REMATES, self.date_from, self.date_to, page, municipality_id
        )
        return scrapy.Request(
            url,
            callback=self.parse_listing,
            cb_kwargs={"municipality_id": municipality_id, "page": page},
        )

    def parse_listing(self, response: Response, municipality_id: str, page: int):
        for card in response.css("div.efecto"):
            remate = self.parse_card(card)
            if remate is not None:
                self._db_handler.save_remate(remate)
                self.saved += 1

        # The first page tells how many pages there are; request the rest from there.
        if page == 1:
            for next_page in range(2, self.page_count(response) + 1):
                yield self._listing_request(municipality_id, next_page)

    @staticmethod
    def page_count(response: Response) -> int:
        text = " ".join(response.css("div.lfr-pagination *::text, .pagination *::text").getall())
        match = PAGE_COUNT.search(text) or PAGE_COUNT.search(response.text)
        return int(match.group(1).replace(".", "")) if match else 1

    def parse_card(self, card) -> Remate | None:
        link = card.css("div.titulo-publicacion a")
        detail_url = link.attrib.get("href")
        if not detail_url:
            return None
        article_id = next(
            (
                v[0]
                for k, v in parse_qs(urlsplit(detail_url).query).items()
                if k.endswith("_articleId")
            ),
            None,
        )
        published = ISO_DATE.search(
            " ".join(card.css("p.publish-date *::text, p.publish-date::text").getall())
        )
        if not article_id or not published:
            self.logger.warning(f"Skipping a card without article id or date: {detail_url}")
            return None

        categories = {}
        for text in card.css("span.categoria-ep::text").getall():
            key, _, value = text.partition(":")
            categories[key.strip()] = value.strip()
        court_id, _, court_name = categories.get("Despacho", "").partition(" - ")

        return Remate(
            article_id=article_id,
            title=link.css("::text").get("").strip(),
            publication_date=date.fromisoformat(published.group()),
            court_id=court_id.strip() or None,
            court_name=court_name.strip() or None,
            municipality=categories.get("Municipio") or None,
            department=categories.get("Departamento") or None,
            detail_url=detail_url,
        )

    def closed(self, reason):
        self.logger.info(f"Saved {self.saved} remates.")
        self._db_handler.close()
