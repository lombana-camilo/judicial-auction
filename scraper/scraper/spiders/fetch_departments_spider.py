import scrapy

from db.postgres import SessionLocal
from helpers.database_handler import DatabaseHandler
from helpers.url_builder import URLBuilder


class DepartmentSpider(scrapy.Spider):
    name = "fetchDepartmentsSpider"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._db_handler = DatabaseHandler(SessionLocal())

    async def start(self):
        yield scrapy.Request(URLBuilder.HOME_URL, callback=self.parse_departments)

    def parse_departments(self, response):
        options = response.css("select#departamento option[data-id]")
        if not options:
            self.logger.warning("No department options found; the portal layout may have changed.")
            return

        for option in options:
            department_id = option.attrib.get("value")
            name = option.css("::text").get("").strip()
            if department_id:
                self._db_handler.insert_department(
                    department_id, name, option.attrib.get("data-id")
                )
        self.logger.info(f"Saved {len(options)} departments.")

    def closed(self, reason):
        self._db_handler.close()
