import scrapy
from db.postgres import get_db
from helpers.database_handler import DatabaseHandler

class DepartmentSpider(scrapy.Spider):
    name = 'fetchDepartmentsSpider'

    custom_settings = {
        "LOG_FILE": "logs/departmentSpider.log",
        "LOG_LEVEL": "INFO",
    }

    def __init__(self, *args, **kwargs):
        super(DepartmentSpider, self).__init__(*args, **kwargs)
        self._db_handler = DatabaseHandler(next(get_db()))

    def start_requests(self):
        url = "https://publicacionesprocesales.ramajudicial.gov.co/"
        yield scrapy.Request(url=url, callback=self.parse_departments)


    def parse_departments(self, response):
        departments = response.css("select#departamento option")[1:]
        if not departments:
            self.logger.warning("No department options found. Retrying...")
            return

        for option in departments:
            department_id = option.attrib.get('value')
            department_name = option.css("::text").get().strip()
            if department_id:
                self._db_handler.insert_department(department_id, department_name)

    def closed(self, reason):
        self._db_handler.close()
