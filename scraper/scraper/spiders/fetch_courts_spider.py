import scrapy
from db.postgres import get_db
from enums.categories import Category
from helpers.database_handler import DatabaseHandler
from helpers.url_builder import URLBuilder

class CourtSpider(scrapy.Spider):
    name = 'fetchCourtsSpider'

    custom_settings = {
        "LOG_FILE": "logs/courtSpider.log",
        "LOG_LEVEL": "INFO",
    }

    def __init__(self, *args, **kwargs):
        super(CourtSpider, self).__init__(*args, **kwargs)
        self._db_handler = DatabaseHandler(next(get_db()))

    def start_requests(self):
        # Fetch all municipalities from the database
        municipalities = self._db_handler.fetch_municipalities()
        
        if not municipalities:
            self.logger.warning("No municipalities found in the database. Aborting.")
            return

        for municipality in municipalities:
            url = URLBuilder.construct_url(municipality.id_municipality, Category.MUNI)
            yield scrapy.Request(
                url=url, 
                callback=self.parse_courts, 
                meta={'municipality_id': municipality.id_municipality}
            )

    def parse_courts(self, response):
        municipality_id = response.meta['municipality_id']
        court_options = response.css("select#despacho option")[1:]  # Skip 'Todos'

        if not court_options:
            self.logger.warning(f"No courts found for municipality {municipality_id}. Retrying...")
            return

        for option in court_options:
            court_id = option.attrib.get('value')
            court_name = option.css("::text").get().strip()
            if court_id:
                self._db_handler.insert_court_all(court_id, court_name, municipality_id)

    def closed(self, reason):
        self._db_handler.close()
