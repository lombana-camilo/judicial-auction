from typing import Dict, List

from db.models.courtModel import Court
from helpers.cleanCourtName import clean_court_name
from scraper.items import CourtDataItem


class CourtDataProcessor:
    def __init__(self, db_session, spider, loginterval: int = 10):
        self.db_session = db_session
        self.spider = spider
        self.logInterval = loginterval
        self.courts: List[Court] = []
        self.updated_count: int = 0
        self.unmatched_db_courts: List[Court] = []  # Courts in DB not matched with scraped data
    
    def fetch_courts(self) -> None:
        """Fetch courts without id_court or id_municipality."""
        self.courts = self.db_session.query(Court).filter(
            (Court.id_court == None) | (Court.id_municipality == None)
        ).all()
        self.spider.logger.info(f"Fetched {len(self.courts)} courts with missing data from the database for processing.")
    
    def process_court_data(self, courtData: Dict[str, CourtDataItem]):
        if not self.courts:
            self.spider.logger.warning("No courts with missing data found in the database.")
            return

        court_updates = []
        for idx, db_court in enumerate(self.courts, start=1):
            cleaned_db_court_name = clean_court_name(db_court.name)
            matched = False

            for court_name, court_data in courtData.items():
                cleaned_court_name = clean_court_name(court_name)
                # print(cleaned_db_court_name, cleaned_court_name)

                if cleaned_court_name == cleaned_db_court_name:
                    db_court.id_court = court_data['id_court']
                    db_court.id_municipality = court_data['id_municipality']
                    court_updates.append(db_court)
                    self.updated_count += 1
                    matched = True
                    break

            if not matched:
                self.unmatched_db_courts.append(db_court)

            # Log progress every `log_interval` courts processed
            if idx % self.logInterval == 0:
                self.spider.logger.info(
                    f"Processed {idx}/{len(self.courts)} database courts: "
                    f"{self.updated_count} updated, {len(self.unmatched_db_courts)} unmatched so far."
                )

        # Commit the updates in bulk
        if court_updates:
            self.db_session.bulk_save_objects(court_updates)
            self.db_session.commit()
            self.spider.logger.info(f"Committed {len(court_updates)} updates to the database.")

    def log_summary(self, spider_name: str) -> None:
        """Log the summary of processing results."""
        self.spider.logger.info(f"[{spider_name}] Final Summary:")
        self.spider.logger.info(f"Total database courts processed: {len(self.courts)}")
        self.spider.logger.info(f"Total courts updated: {self.updated_count}")
        self.spider.logger.info(f"Total unmatched database courts: {len(self.unmatched_db_courts)}")

        if self.unmatched_db_courts:
            self.spider.logger.info("Unmatched database courts:")
            for db_court in self.unmatched_db_courts:
                self.spider.logger.info(f"- {db_court.name}")

