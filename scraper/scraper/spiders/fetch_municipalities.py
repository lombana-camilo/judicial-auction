import json

import scrapy

from db.postgres import get_db
from enums.categories import Category
from helpers.database_handler import DatabaseHandler
from helpers.url_builder import URLBuilder


class MunicipalitySpider(scrapy.Spider):
    name = "fetchMunicipalitiesSpider"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._db_handler = DatabaseHandler(next(get_db()))

    async def start(self):
        # The filter endpoint only answers with the session cookie the home page sets.
        yield scrapy.Request(URLBuilder.HOME_URL, callback=self.request_municipalities)

    def request_municipalities(self, response):
        departments = self._db_handler.fetch_departments()
        if not departments:
            self.logger.warning("No departments in the database. Run fetchDepartmentsSpider first.")
            return

        for department in departments:
            url = URLBuilder.filter_url(
                Category.DEPARTAMENTO, department.id_department, department.portal_id
            )
            yield scrapy.Request(
                url,
                callback=self.parse_municipalities,
                cb_kwargs={"department_id": department.id_department},
            )

    def parse_municipalities(self, response, department_id):
        municipalities = [m for m in json.loads(response.text).get("filtros", []) if m["id"] != 0]
        if not municipalities:
            self.logger.warning(f"No municipalities found for department {department_id}.")
            return

        for municipality in municipalities:
            # The list also contains the department itself ("05000"); skip it.
            if municipality["id"].endswith("000"):
                continue
            self._db_handler.insert_municipality(
                municipality["id"], municipality["nombre"].strip(), department_id
            )

    def closed(self, reason):
        self._db_handler.close()
