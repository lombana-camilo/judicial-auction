import json

import scrapy

from db.postgres import get_db
from enums.categories import Category
from helpers.database_handler import DatabaseHandler
from helpers.url_builder import URLBuilder


class CourtSpider(scrapy.Spider):
    name = "fetchCourtsSpider"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._db_handler = DatabaseHandler(next(get_db()))

    async def start(self):
        # The filter endpoint only answers with the session cookie the home page sets.
        yield scrapy.Request(URLBuilder.HOME_URL, callback=self.request_courts)

    def request_courts(self, response):
        # Only municipalities marked active (UPDATE ... SET active = true), or all of them with -a all=1
        only_active = getattr(self, "all", "0") != "1"
        municipalities = self._db_handler.fetch_municipalities(only_active=only_active)
        if not municipalities:
            self.logger.warning(
                "No municipalities to scrape. Mark some as active, or pass -a all=1."
            )
            return

        for municipality in municipalities:
            url = URLBuilder.filter_url(Category.MUNICIPIO, municipality.id_municipality)
            yield scrapy.Request(
                url,
                callback=self.parse_courts,
                cb_kwargs={"municipality_id": municipality.id_municipality},
            )

    def parse_courts(self, response, municipality_id):
        courts = [c for c in json.loads(response.text).get("despachos", []) if c["id"] != 0]
        if not courts:
            self.logger.warning(f"No courts found for municipality {municipality_id}.")
            return

        for court in courts:
            # Names come as "052663103001 - JUZGADO 001 CIVIL DEL CIRCUITO DE ENVIGADO"
            name = court["nombre"].split(" - ", 1)[-1].strip()
            self._db_handler.insert_court_all(court["id"], name, municipality_id)
        self.logger.info(f"Saved {len(courts)} courts for municipality {municipality_id}.")

    def closed(self, reason):
        self._db_handler.close()
