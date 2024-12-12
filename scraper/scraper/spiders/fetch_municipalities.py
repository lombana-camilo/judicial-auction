import scrapy
from db.postgres import get_db
from enums.categories import Category
from helpers.database_handler import DatabaseHandler
from helpers.url_builder import URLBuilder

class MunicipalitySpider(scrapy.Spider):
    name = 'fetchMunicipalitiesSpider'

    custom_settings = {
        "LOG_FILE": "logs/municipalitySpider.log",
        "LOG_LEVEL": "INFO",
    }

    def __init__(self, *args, **kwargs):
        super(MunicipalitySpider, self).__init__(*args, **kwargs)
        self._db_handler = DatabaseHandler(next(get_db()))

    def start_requests(self):
        # Fetch all departments from the database
        departments = self._db_handler.fetch_departments()
        
        if not departments:
            self.logger.warning("No departments found in the database. Aborting.")
            return

        for department in departments:
            url = URLBuilder().construct_url(department.id_department, Category.DEPARTAMENTO)
            yield scrapy.Request(
                url=url, 
                callback=self.parse_municipalities, 
                meta={'department_id': department.id_department}
            )

    def parse_municipalities(self, response):
        department_id = response.meta['department_id']
        municipality_options = response.css("select#municipio option")[1:]  # Skip 'Todos'

        if not municipality_options:
            self.logger.warning(f"No municipalities found for department {department_id}. Retrying...")
            return

        for option in municipality_options:
            municipality_id = option.attrib.get('value')
            municipality_name = option.css("::text").get().strip()
            if municipality_id:
                self._db_handler.insert_municipality(municipality_id, municipality_name, department_id)

    def closed(self, reason):
        self._db_handler.close()
