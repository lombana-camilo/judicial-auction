from itemadapter.adapter import ItemAdapter

from db.models.courtModel import Court
from db.postgres import get_db
from helpers.cleanCourtName import clean_court_name

class SaveCourtsIdsPipeline:
    def __init__(self):
        try:
            self.db_session = next(get_db())
            self.courts = []
        except Exception as e:
            print(f"Error initializing db session {e}")

    def open_spider(self, spider):
        # Fetch all courts at the beginning of the spider execution
        if spider.name == "courtDataSpider":
            self.courts = self.db_session.query(Court).all()

    def process_item(self, item, spider):
        if spider.name != "courtDataSpider":
            return item

        adapter = ItemAdapter(item)
        court_id = adapter.get("id_court")
        court_name = adapter.get("name")
        id_municipality = adapter.get("id_municipality")

        if court_id is None or court_name is None or id_municipality is None:
            spider.logger.warning(f"Missing data in item: {adapter.asdict()}")
            return item

        # Clean the court name before comparing
        cleaned_court_name = clean_court_name(court_name)

        # Search for the court by comparing the cleaned names
        court = None
        for db_court in self.courts:
            cleaned_db_court_name = clean_court_name(db_court.name)
            if cleaned_court_name == cleaned_db_court_name:
                court = db_court
                break

        if court:
            court.id_court = court_id
            court.id_municipality = id_municipality
            self.db_session.commit()
            spider.logger.info(f"Updated court {court.name} with id_court {court_id}")

        return item

    def close_spider(self, spider):
        # Clean up and close the session when the spider finishes
        if self.db_session:
            self.db_session.close()
