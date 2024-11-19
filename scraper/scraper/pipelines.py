from itemadapter.adapter import ItemAdapter

from db.models.courtModel import Court
from db.models.courtMovementModel import CourtMovement
from db.models.movementsModel import Movement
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

        return item

    def close_spider(self, spider):
        if self.db_session:
            self.db_session.close()

class SaveCourtsStatesPipeline:
    def __init__(self):
        try:
            self.db_session = next(get_db())
        except Exception as e:
            print(f"Error initializing db session {e}")

    def process_item(self, item, spider):
        if spider.name != "courtStateSpider":
            return item
        try:
            adapter = ItemAdapter(item)

            id_court = adapter.get("id_court")
            publication_title = adapter.get("publication_title")
            fecha_publicacion = adapter.get("fecha_publicacion")
            publication_url = adapter.get("publication_url")
            document_url = adapter.get("document_url")

            if not all([id_court, fecha_publicacion, publication_title, publication_url ]):
                spider.logger.warning(f"Missing mandatory data in item: {adapter.asdict()}")
                return item

            # Getting the court
            court = self.db_session.query(Court).filter_by(id_court=id_court).first()
            if not court:
                spider.logger.warning(f"Court with id_court={id_court} not found.")
                return item

            # Inserting movements
            movement = Movement(
                movement_date=fecha_publicacion,
                movement_type=publication_title,
                file=document_url
            )
            self.db_session.add(movement)
            self.db_session.flush()

            case_movement = CourtMovement(
                court_id=court.id,
                movement_id=movement.id
            )
            self.db_session.add(case_movement)
            self.db_session.commit()

        except Exception as e:
            self.db_session.rollback()
            spider.logger.error(f"Error saving item to database: {str(e)}")

        return item

    def close_spider(self, spider):
        if self.db_session:
            self.db_session.close()

