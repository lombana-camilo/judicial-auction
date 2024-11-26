import os
import re
import requests
import mimetypes
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker
from db.models.courtModel import Court
from db.models.courtMovementModel import CourtMovement
from db.models.movementsModel import Movement
from config.envs import envs


class CourtStateProcessor:
    def __init__(self, db_session, spider):
        self.db_session = db_session
        self.spider = spider
        self.file_storage_path = envs['filebrowser']['file_storage_path']
        self.filebrowser_domain = envs['filebrowser']['filebrowser_domain']
        self._main_folder_name = "court_movements"

    def _sanitize_string(self, value: str) -> str:
        """Sanitize a string by replacing non-alphanumeric characters with underscores."""
        return re.sub(r'[^\w\s]', '_', value).strip().replace(" ", "_")

    def download_documents(self, scraped_data):
        """
        Download all documents for each publication in bulk.
        """
        for item in scraped_data:
            id_court = item['id_court']
            publication_title = item['publication_title']
            publication_date = item['fecha_publicacion']

            # Sanitize folder structure
            sanitized_title = self._sanitize_string(publication_title)
            sanitized_date = publication_date.replace("-", "")
            folder_name = os.path.join(self._main_folder_name, f"{id_court}/{sanitized_title}_{sanitized_date}")
            folder_path = os.path.join(self.file_storage_path, folder_name)
            os.makedirs(folder_path, exist_ok=True)

            for document in item.get('documents', []):
                document_name = self._sanitize_string(document['document_name'])
                document_url = document['document_url']

                try:
                    response = requests.get(document_url, stream=True, timeout=30)
                    if response.status_code == 200:
                        # Determine file extension
                        content_type = response.headers.get('Content-Type', "") 
                        extension = (
                            mimetypes.guess_extension(content_type) or os.path.splitext(document_url)[1] or ".pdf"
                        )
                        file_path = os.path.join(folder_path, f"{document_name}{extension}")

                        # Save file locally
                        with open(file_path, 'wb') as file:
                            for chunk in response.iter_content(chunk_size=8192):
                                file.write(chunk)
                        self.spider.logger.info(f"Downloaded document: {file_path}")
                    else:
                        self.spider.logger.error(f"Failed to download {document_url}. Status code: {response.status_code}")
                except requests.RequestException as e:
                    self.spider.logger.error(f"Error downloading {document_url}: {e}")

            # Attach folder URL to the item
            item['folder_url'] = f"{self.filebrowser_domain}/{folder_name}/"

    def update_database(self, scraped_data):
        """
        Update the database with the processed items.
        """
        session = sessionmaker(bind=self.db_session.get_bind())()
        try:
            for item in scraped_data:
                id_court = item['id_court']
                publication_title = item['publication_title']
                publication_date = item['fecha_publicacion']
                folder_url = item.get('folder_url')
                publication_url = item.get('publication_url')

                # Fetch the court record
                court = session.query(Court).filter_by(id_court=id_court).first()
                if not court:
                    self.spider.logger.warning(f"Court with id_court={id_court} not found.")
                    continue

                # Check for existing movement
                existing_movement = session.query(Movement).filter_by(
                    movement_type=publication_title,
                    movement_date=publication_date
                ).first()
                if existing_movement:
                    self.spider.logger.info(
                        f"Duplicate movement detected: {publication_title} on {publication_date}. Skipping."
                    )
                    continue

                # Create and save Movement record
                movement = Movement(
                    movement_date=publication_date,
                    movement_type=publication_title,
                    file=folder_url
                )
                session.add(movement)
                session.flush()

                # Link Movement to Court
                court_movement = CourtMovement(
                    court_id=court.id,
                    movement_id=movement.id,
                    publication_url= publication_url
                )
                session.add(court_movement)

            # Commit all changes
            session.commit()
            self.spider.logger.info("Database updated successfully.")
        except SQLAlchemyError as e:
            session.rollback()
            self.spider.logger.error(f"Error updating database: {e}")
        finally:
            session.close()

    def process(self, scraped_data):
        """
        Perform the processing of scraped data.
        """
        self.spider.logger.info("Starting bulk document download...")
        self.download_documents(scraped_data)
        self.spider.logger.info("Document download completed. Updating database...")
        self.update_database(scraped_data)
        self.spider.logger.info("Processing completed.")
