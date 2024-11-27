#scrapy - selenium
import scrapy
from scrapy_selenium import SeleniumRequest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

#db
from db.models.municipalityModel import Municipality
from db.postgres import get_db

#helpers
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
        "FEEDS": {LoggerHelper.generate_log_file_path("courtData",extension="json"): {"format": "json", "overwrite": True}}
    }

    def __init__(self, *args, **kwargs):
        super(CourtDataSpider, self).__init__(*args, **kwargs)
        self._db_handler = DatabaseHandler(next(get_db()))
        self._court_data = {}

    def start_requests(self):
        municipalities = self._db_handler.fetch_active_municipalities()
        
        if not municipalities:
            self.logger.error("No active municipalities found, aborting the scrape.")
            return
        
        for municipality in municipalities:
            # Generate the URL for each municipality
            url = URLBuilder.construct_url(str(municipality.id_municipality), Category.MUNI)
            yield SeleniumRequest(
                url=url,
                callback=self.parse,
                meta={'municipality': municipality}
            )

    def parse(self, response, **kwargs):
        driver = response.meta["driver"]
        municipality = response.meta['municipality']
        
        # Locate the despacho select
        despacho_select = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "select#despacho"))
        )
        
        # Open the select dropdown
        driver.execute_script("arguments[0].style.display = 'block';", despacho_select)

        # Retrieve all options within the select element
        options = despacho_select.find_elements(By.TAG_NAME, "option")

        for option in options:
            courtNameAndIdItem = CourtDataItem()
            courtNameAndIdItem['name'] = option.text.strip()
            courtNameAndIdItem['id_court'] = option.get_attribute("value")
            courtNameAndIdItem['id_municipality'] = municipality.id_municipality
            self._court_data[courtNameAndIdItem['name']] = courtNameAndIdItem
            
            yield courtNameAndIdItem

    def closed(self, reason):
        # Process all scraped data in bulk and update the database
        self.logger.info("Processing scraped court data in bulk...")
        processor = CourtDataProcessor(self._db_handler, spider=self, loginterval=10)
        processor.fetch_courts()
        processor.process_court_data(self._court_data)
        processor.log_summary(self.name)
    
        # Clean up the database session
        self._db_handler.close()

