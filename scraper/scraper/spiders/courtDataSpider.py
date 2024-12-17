# scrapy
import scrapy
from scrapy.http import Response
from scrapy.selector import SelectorList

# db
from db.postgres import get_db

# helpers
from enums.categories import Category
from enums.spider_names import SpiderNames
from helpers.database_handler import DatabaseHandler
from helpers.logger import LoggerHelper
from helpers.url_builder import URLBuilder
from scraper.items import CourtDataItem
from scraper.postprocessors.courtDataProcessor import CourtDataProcessor

class CourtDataSpider(scrapy.Spider):
    name = SpiderNames.COURT_DATA.value

    custom_settings = {
        "LOG_FILE": LoggerHelper.generate_log_file_path("courtDataSpider"),
        "LOG_LEVEL": "INFO",
        "FEEDS": {LoggerHelper.generate_log_file_path("courtData", extension="json"): {"format": "json", "overwrite": True}}
    }

    def __init__(self, *args, **kwargs):
        super(CourtDataSpider, self).__init__(*args, **kwargs)
        self._db_handler = DatabaseHandler(next(get_db()))
        self._court_data = {}
        self.municipalities = [] 
        self.current_index = 0  # Index to track the current municipality

    def start_requests(self):
        """Start the spider by fetching the list of municipalities."""
        self.municipalities = self._db_handler.fetch_active_municipalities()
        
        if not self.municipalities:
            self.logger.error("No active municipalities found, aborting the scrape.")
            return

        self.logger.info(f"Found {len(self.municipalities)} municipalities to process.")
        
        request = self.process_next_municipality()
        if request is not None:
            yield request

    def process_next_municipality(self):
        """Generate request for the next municipality."""
        if self.current_index >= len(self.municipalities):
            self.logger.info("All municipalities have been processed.")
            return
        
        municipality = self.municipalities[self.current_index]
        self.logger.info(f"[{self.current_index + 1}/{len(self.municipalities)}] Processing municipality: {municipality.name} (ID: {municipality.id_municipality})")
        
        # Generate the URL for the current municipality
        url = URLBuilder.construct_url(str(municipality.id_municipality), Category.MUNI)
        
        # Increment the index for the next request
        self.current_index += 1  

        return scrapy.Request(
            url=url,
            callback=self.parse,
            meta={'municipality': municipality},
            dont_filter=True  # Prevent Scrapy from filtering the same URL
        )

    def parse(self, response : Response, **kwargs):
        """Parse the data for a single municipality."""
        municipality = response.meta['municipality']
        
        try:
            # Select options for the "despacho" dropdown
            options = response.css('select#despacho option:not([value=""])')

            options = SelectorList(options)

            for option in options:
                courtNameAndIdItem = CourtDataItem()
                courtNameAndIdItem['name'] = option.css('::text').get()
                courtNameAndIdItem['id_court'] = option.css('::attr(value)').get()
                courtNameAndIdItem['id_municipality'] = municipality.id_municipality
                self._court_data[courtNameAndIdItem['name']] = courtNameAndIdItem

                yield courtNameAndIdItem

        except Exception as e:
            self.logger.error(f"Failed to process municipality {municipality.name} (ID: {municipality.id_municipality}). Error: {e}")

        # Call process_next_municipality to continue to the next one
        yield self.process_next_municipality()

    def closed(self, reason):
        """Process all scraped data in bulk and update the database."""
        self.logger.info("Processing scraped court data in bulk...")
        processor = CourtDataProcessor(self._db_handler, spider=self, loginterval=10)
        processor.fetch_courts()
        processor.process_court_data(self._court_data)
        processor.log_summary(self.name)
        
        # Clean up the database session
        self._db_handler.close()
