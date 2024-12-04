import os
import shutil
from datetime import datetime, timedelta
import scrapy
from sqlalchemy.exc import SQLAlchemyError
from config.envs import envs
from db.postgres import get_db
from helpers.database_handler import DatabaseHandler
from helpers.file_handler import MyFileHandler


class CleanupSpider(scrapy.Spider):
    name = "cleanupSpider"

    def __init__(self, *args, **kwargs):
        super(CleanupSpider, self).__init__(*args, **kwargs)
        self.db_handler = DatabaseHandler(next(get_db()))
        self.file_handler = MyFileHandler()
        self.cleanup_days = int(envs["cleanup"]["movements_and_files"])
        self.log_cleanup_days = int(envs["cleanup"][ "logs" ])

    def start_requests(self):
        try:
            self.logger.info("Starting cleanup process...")
            
            # Step 1: Cleanup old movements
            self.cleanup_old_movements()

            # Step 2: Cleanup old log files
            self.cleanup_old_logs()

        except Exception as e:
            self.logger.error(f"Error during cleanup process: {str(e)}")
        finally:
            self.db_handler.close()
            # Return an empty iterable to satisfy the Scrapy API
            yield scrapy.Request("data:,")

    def parse(self, response, **kwargs):
        """Dummy parse method to satisfy Scrapy requirements."""
        pass

    def cleanup_old_movements(self):
        """Cleanup old movements based on database and files."""
        cutoff_date = datetime.now() - timedelta(days=self.cleanup_days)

        # Fetch old movements
        old_movements = self.db_handler.fetch_old_court_movements(cutoff_date)
        if not old_movements:
            self.logger.info("No old movements found for cleanup.")
            return

        self.logger.info(f"Found {len(old_movements)} old movements to clean.")

        # Delete files
        for movement in old_movements:
            self.delete_files(movement.file)

        # Delete database entries
        # self.delete_db_entries(old_movements)

    def cleanup_old_logs(self):
        """Cleanup old log files in the `/logs` folder, recursively."""
        try:
            logs_folder = "./logs" 
            cutoff_date = datetime.now() - timedelta(days=self.log_cleanup_days)
            self.logger.info(f"Cleaning log and json files on path: {logs_folder}")

            if not os.path.exists(logs_folder):
                self.logger.warning(f"Logs folder does not exist: {logs_folder}")
                return

            files_deleted = False
            # Walk through the logs folder recursively
            for root, dirs, files in os.walk(logs_folder):
                for file in files:
                    if file.endswith((".log", ".json")):
                        file_path = os.path.join(root, file)
                        file_mod_time = datetime.fromtimestamp(os.path.getmtime(file_path))
                        
                        if file_mod_time < cutoff_date:
                            os.remove(file_path)
                            self.logger.info(f"Deleted old log file: {file_path}")
                            files_deleted = True
            if not files_deleted:
                self.logger.info(f"No log or JSON files older than {self.log_cleanup_days} days were found in {logs_folder}.")

        except Exception as e:
            self.logger.error(f"Error cleaning up log files: {str(e)}")

    def delete_files(self, folder_path):
        """Deletes the files corresponding to a given folder path."""
        try:
            filebrowser_domain = self.file_handler._domain
            file_no_domain = folder_path.split(filebrowser_domain)[1]
            full_path = self.file_handler._base_path + file_no_domain
            if os.path.exists(full_path):
                shutil.rmtree(full_path)
                self.logger.info(f"Deleted files in folder: {full_path}")
            else:
                self.logger.warning(f"Folder does not exist: {full_path}")
        except Exception as e:
            self.logger.error(f"Error deleting files in {folder_path}: {str(e)}")

    def delete_db_entries(self, movements):
        """Deletes database entries for the given movements."""
        try:
            for movement in movements:
                self.db_handler.delete_movement(movement.id)
            self.logger.info(f"Deleted {len(movements)} database entries.")
        except SQLAlchemyError as e:
            self.logger.error(f"Error deleting database entries: {str(e)}")

    def closed(self, spider):
        if self.db_handler:
            self.logger.info("Closing database session.")
            self.db_handler.close()
