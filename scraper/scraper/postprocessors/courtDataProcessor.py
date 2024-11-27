from typing import Dict, List

from db.models.courtModel import Court
from helpers.court_name_cleaner import CourtNameCleaner
from helpers.database_handler import DatabaseHandler
from scraper.items import CourtDataItem


class CourtDataProcessor:
    def __init__(self, db_handler : DatabaseHandler, spider, loginterval: int = 10):
        self._db_handler = db_handler
        self._spider = spider
        self._log_interval = loginterval
        self._courts: List[Court] = []
        self._updated_count: int = 0
        self._unmatched_db_courts: List[Court] = []  # Courts in DB not matched with scraped data
    
    def fetch_courts(self) -> None:
        self._courts = self._db_handler.fetch_pending_courts_to_update()
        self._spider.logger.info(f"Fetched {len(self._courts)} courts with missing data from the database for processing.")
    
    def process_court_data(self, courtData: Dict[str, CourtDataItem]):
        if not self._courts:
            self._spider.logger.warning("No courts with missing data found in the database.")
            return

        court_updates = []
        for idx, db_court in enumerate(self._courts, start=1):
            cleaned_db_court_name = CourtNameCleaner.clean(str(db_court.name))
            matched = False

            for court_name, court_data in courtData.items():
                cleaned_court_name = CourtNameCleaner.clean(court_name)

                if cleaned_court_name == cleaned_db_court_name:
                    db_court.id_court = court_data['id_court']
                    db_court.id_municipality = court_data['id_municipality']
                    court_updates.append(db_court)
                    self._updated_count += 1
                    matched = True
                    break

            if not matched:
                self._unmatched_db_courts.append(db_court)

            # Log progress every `log_interval` courts processed
            if idx % self._log_interval == 0:
                self._spider.logger.info(
                    f"Processed {idx}/{len(self._courts)} database courts: "
                    f"{self._updated_count} updated, {len(self._unmatched_db_courts)} unmatched so far."
                )

        # Commit the updates in bulk
        if court_updates:
            self._db_handler.bulk_update_courts(court_updates)
            self._spider.logger.info(f"Committed {len(court_updates)} updates to the database.")

    def log_summary(self, spider_name: str) -> None:
        """Log the summary of processing results."""
        self._spider.logger.info(f"[{spider_name}] Final Summary:")
        self._spider.logger.info(f"Total database courts processed: {len(self._courts)}")
        self._spider.logger.info(f"Total courts updated: {self._updated_count}")
        self._spider.logger.info(f"Total unmatched database courts: {len(self._unmatched_db_courts)}")

        if self._unmatched_db_courts:
            self._spider.logger.info("Unmatched database courts:")
            for db_court in self._unmatched_db_courts:
                self._spider.logger.info(f"- {db_court.name}")

