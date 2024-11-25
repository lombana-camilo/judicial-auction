import logging
import mimetypes
import os
import re
from typing import List
from itemadapter.adapter import ItemAdapter
from scrapy import Request
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker
from config.envs import envs

from db.models.courtModel import Court
from db.models.courtMovementModel import CourtMovement
from db.models.movementsModel import Movement
from db.postgres import get_db
from helpers.cleanCourtName import clean_court_name
from scrapy.pipelines.files import FilesPipeline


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

class SaveCourtsStatesPipeline(FilesPipeline):
    FILE_STORAGE_PATH = envs['filebrowser']['file_storage_path']
    FILEBROWSER_DOMAIN = envs['filebrowser']['filebrowser_domain']
    _main_folder_name = "court_movements"

    def __init__(self, store_uri, download_func=None, settings=None):
        super().__init__(store_uri, download_func, settings)
        self.db_session = next(get_db())

    def process_item(self, item, spider):
        # Limit execution of this pipeline to 'courtStateSpider'.
        if spider.name != "courtStateSpider":
            return item

        # Proceed with the regular FilesPipeline processing
        return super().process_item(item, spider)



    def close_spider(self, spider):
        """Close the database session when the spider is finished."""
        if self.db_session:
            self.db_session.close()

    def file_path(self, request, response=None, info=None, *, item=None):
        """
        Define the storage path based on court ID, publication title, and publication date.
        """
        if not item:
            logging.error("Item is None in file_path method.")
            raise ValueError("Item passed to file_path is None.")

        id_court = item['id_court']
        publication_title = item['publication_title']
        publication_date = item['fecha_publicacion']

        # Sanitizing fields
        sanitized_title = self._sanitize_string(publication_title)
        sanitized_date = publication_date.replace("-", "")
        document_name = request.meta['document_name']
        sanitized_doc_name = self._sanitize_string(document_name)

        # Extract file extension from URL or content type
        file_url = request.url
        extension = mimetypes.guess_extension(response.headers.get('Content-Type', b'').decode()) if response else None
        # Fallback to .pdf if extension is missing
        if not extension:
            extension = os.path.splitext(file_url)[1] or ".pdf"  

        # Create folder structure and filename
        folder_path = os.path.join(self._main_folder_name, f"{id_court}/{sanitized_title}_{sanitized_date}")
        return os.path.join(folder_path, f"{sanitized_doc_name}{extension}")


    def get_media_requests(self, item, info) -> List[Request]:
        requests = [
            Request(
                url=document['document_url'],
                meta={'document_name': document['document_name'], 'item': item}
            )
            for document in item['documents']
        ]
        logging.info(f"Generated {len(requests)} download requests for item {item['id_court']}.")
        return requests 

    def item_completed(self, results, item, info):
        # Once all documents are downloaded, create the folder URL and update the database.

        # Gather downloaded files
        downloaded_files = [x['path'] for ok, x in results if ok]
        if not downloaded_files:
            logging.warning(f"No files downloaded for item {item['id_court']}.")
            return item

         # Generate folder URL using Filebrowser
        id_court = item['id_court']
        publication_title = item['publication_title']
        publication_date = item['fecha_publicacion']

        # Sanitizing fields
        sanitized_title = self._sanitize_string(publication_title)
        sanitized_date = publication_date.replace("-", "")
        folder_name = os.path.join(self._main_folder_name, f"{id_court}/{sanitized_title}_{sanitized_date}")
        folder_path = os.path.join(self.FILE_STORAGE_PATH, folder_name)
        folder_url = f"{self.FILEBROWSER_DOMAIN}/{folder_name}/"

        # Ensure directory exists and move files
        if downloaded_files:
            os.makedirs(folder_path, exist_ok=True)

        # Save folder URL in database
        try:
            self._save_to_database(item, folder_url)
            logging.info(f"Stored folder URL in database: {folder_url}")
        except SQLAlchemyError as e:
            logging.error(f"Error storing folder URL in database: {e}")
        finally:
            item['folder_url'] = folder_url
        return item

    def _save_to_database(self, item, folder_url):
        """
        Save the item data to the database.
        """
        id_court = item['id_court']
        publication_title = item['publication_title']
        fecha_publicacion = item['fecha_publicacion']

        Session = sessionmaker(bind=self.db_session.get_bind())
        with Session() as session:
            try:
                # Fetch the court record
                court = session.query(Court).filter_by(id_court=id_court).first()
                if not court:
                    logging.warning(f"Court with id_court={id_court} not found.")
                    return

                # Check for existing movement with the same type and date
                existing_movement = session.query(Movement).filter_by(
                    movement_type=publication_title,
                    movement_date=fecha_publicacion
                ).first()
                if existing_movement:
                    logging.info(
                        f"Duplicate movement detected: {publication_title} on {fecha_publicacion}. Skipping insertion."
                    )
                    return

                # Create and save the Movement record
                movement = Movement(
                    movement_date=fecha_publicacion,
                    movement_type=publication_title,
                    file=folder_url
                )
                session.add(movement)
                session.flush()

                # Link the Movement to the Court
                court_movement = CourtMovement(
                    court_id=court.id,
                    movement_id=movement.id
                )
                session.add(court_movement)
                session.commit()
                logging.info(f"Movement and CourtMovement saved for court_id={id_court}.")
            except SQLAlchemyError as e:
                session.rollback()
                logging.error(f"Database error: {e}")

    @staticmethod
    def _sanitize_string(value: str) -> str:
        """
        Sanitize a string by replacing non-alphanumeric characters with underscores.
        """
        return re.sub(r'[^\w\s]', '_', value).strip().replace(" ", "_")

