import scrapy
from scrapy_selenium import SeleniumRequest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from db.models.municipalityModel import Municipality
from db.postgres import get_db
from helpers.constructUrl import Category, construct_url
from helpers.loggin import generate_log_file_path
from scraper.items import CourtDataItem
from scraper.postprocessors.courtDataProcessor import CourtDataProcessor

class CourtDataSpider(scrapy.Spider):
    name = "courtDataSpider"

    custom_settings = {
        "LOG_FILE": generate_log_file_path("courtDataSpider"),
        "LOG_LEVEL": "INFO",
        "FEEDS": {generate_log_file_path("courtData",extension="json"): {"format": "json", "overwrite": True}},  # save file into json
    }

    def __init__(self, *args, **kwargs):
        super(CourtDataSpider, self).__init__(*args, **kwargs)
        # Initialize database session
        self.db_session = next(get_db())
        self.courtData = {}

    def start_requests(self):
        # Fetch municipalities from the database
        municipalities = self.db_session.query(Municipality).filter_by(active=True).all()
        
        if not municipalities:
            self.logger.error("No active municipalities found, aborting the scrape.")
            return
        
        for municipality in municipalities:
            # Generate the URL for each municipality
            url = construct_url(municipality.id_municipality, Category.MUNI)
            yield SeleniumRequest(url=url, callback=self.parse, meta={'municipality': municipality})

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
            self.courtData[courtNameAndIdItem['name']] = courtNameAndIdItem
            
            yield courtNameAndIdItem

    def closed(self, reason):
        # Process all scraped data in bulk and update the database
        self.logger.info("Processing scraped court data in bulk...")
        processor = CourtDataProcessor(self.db_session, spider=self, loginterval=10)
        processor.fetch_courts()
        processor.process_court_data(self.courtData)
        processor.log_summary(self.name)
    
        # Clean up the database session
        self.db_session.close()

