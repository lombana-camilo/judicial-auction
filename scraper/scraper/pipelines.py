import logging
import mimetypes
import os
from typing import List

from scrapy import Request
from scrapy.pipelines.files import FilesPipeline

from sqlalchemy.exc import SQLAlchemyError
from db.postgres import get_db

from enums.spider_names import SpiderNames
from helpers.database_handler import DatabaseHandler
from helpers.file_handler import MyFileHandler

class SaveCourtsStatesPipeline(FilesPipeline):

    def __init__(self, store_uri, download_func=None, settings=None):
        super().__init__(store_uri, download_func, settings)
        self._db_handler = DatabaseHandler(next(get_db()))
        self._file_handler = MyFileHandler()

    def process_item(self, item, spider):
        # Limit execution of this pipeline to 'courtStateSpider'.
        if spider.name != SpiderNames.COURT_STATE.value:
            return item
        # Proceed with the regular FilesPipeline processing
        return super().process_item(item, spider)

    def file_path(self, request, response=None, info=None, *, item=None):
        """Generate the file storage path."""
        if not item:
            logging.error("Item is None in file_path method.")
            raise ValueError("Item passed to file_path is None.")

        folder_path = self._file_handler.create_folder_path(
            court_name=item['court_name'],
            title=item['publication_title'],
            date=item['fecha_publicacion']
        )

        sanitized_doc_name = self._file_handler.sanitize_string(request.meta['document_name'])

        # Extract file extension from URL or .pdf
        extension = mimetypes.guess_extension(request.url.split('.')[-1]) or ".pdf"

        # Create folder structure and filename
        return os.path.join(folder_path, f"{sanitized_doc_name}{extension}")


    def get_media_requests(self, item, info) -> List[Request]:
        requests = [
            Request(
                url=document['document_url'],
                meta={'document_name': document['document_name'], 'item': item}
            )
            for document in item['documents']
        ]
        return requests 

    def item_completed(self, results, item, info):
        # Once all documents are downloaded, create the folder URL and update the database.

        # Gather downloaded files
        downloaded_files = [x['path'] for ok, x in results if ok]
        if not downloaded_files:
            logging.warning(f"No files downloaded for item {item['id_court']}.")
            # return item

        folder_path = self._file_handler.create_folder_path(
            court_name=item['court_name'],
            title=item['publication_title'],
            date=item['fecha_publicacion']
        )
        folder_url = self._file_handler.generate_public_url(folder_path)

        if not downloaded_files:
            folder_url = "no documents found"

        # Save folder URL in database
        try:
            self._db_handler.save_movement(
                spider=info.spider,
                court_id=item['id_court'],
                title=item['publication_title'],
                date=item['fecha_publicacion'],
                publication_url=item.get('publication_url'),
                folder_url=folder_url
            )
        except SQLAlchemyError as e:
            logging.error(f"Error storing folder URL in database: {e}")
        finally:
            item['folder_url'] = folder_url
        return item

    def close_spider(self, spider):
        self._db_handler.close()
