from typing import List
from scrapy import Spider
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from db.models.courtAllModel import CourtAll
from db.models.courtModel import Court
from db.models.courtMovementModel import CourtMovement
from db.models.departmentModel import Department
from db.models.movementsModel import Movement
from db.models.municipalityModel import Municipality


class DatabaseHandler:
    def __init__(self, session: Session):
        self._session = session

    def fetch_active_municipalities(self):
        """Fetches active municipalities."""
        return self._session.query(Municipality).filter_by(active=True).order_by(Municipality.name).all()

    def fetch_pending_courts_to_update(self):
        """Fetches courts with missing IDs."""
        return self._session.query(Court).filter(
            (Court.id_court == None) | (Court.id_municipality == None)
        ).all()

    def bulk_update_courts(self, courts):
        """Performs a bulk update of court data."""
        if courts:
            self._session.bulk_save_objects(courts)
            self._session.commit()

    def fetch_active_courts(self) -> List[Court]:
        return (
            self._session.query(Court)
            .join(Municipality, Court.id_municipality == Municipality.id_municipality)
            .filter(Municipality.active.is_(True))
            .filter(Court.id_court.isnot(None))
            .all()
        )

    def save_movement(
        self,
        court_id: str,
        spider: Spider,
        title: str,
        date: str,
        publication_url: str,
        folder_url: str
    ):
        """Save court movement data into the database."""
        try:
            court = self._session.query(Court).filter_by(id_court=court_id).first()
            if not court:
                spider.logger.warning(f"Court with id_court={court_id} not found.")
                return

            existing_movement = (
                self._session.query(Movement)
                .join(CourtMovement, CourtMovement.movement_id == Movement.id)
                .join(Court, CourtMovement.court_id == Court.id)
                .filter(
                    Movement.movement_type == title,
                    Movement.movement_date == date,
                    Court.id_court == court_id
                )
                .first()
            )
            if existing_movement:
                spider.logger.info(
                    f"Duplicate movement detected: {title} on {date}. Skipping insertion."
                )
                return

            # Create and save Movement and CourtMovement records
            movement = Movement(
                movement_date=date,
                movement_type=title,
                file=folder_url
            )
            self._session.add(movement)
            self._session.flush()

            court_movement = CourtMovement(
                court_id=court.id,
                movement_id=movement.id,
                publication_url=publication_url
            )
            self._session.add(court_movement)
            self._session.commit()
        except SQLAlchemyError as e:
            self._session.rollback()
            raise e

    def fetch_old_court_movements(self, cutoff_date):
        """Fetch court movements older than the cutoff date."""
        return (
            self._session.query(Movement)
            .join(CourtMovement, CourtMovement.movement_id == Movement.id)
            .filter(Movement.movement_date < cutoff_date)
            .all()
            )

    def delete_movement(self, movement_id):
        """Delete a movement by its ID."""
        movement = self._session.query(Movement).filter_by(id=movement_id).first()
        if movement:
            self._session.delete(movement)
            self._session.commit()

    def insert_department(self, department_id, department_name):
        """Insert a department into the database using ORM models."""
        try:
            department = Department(id_department=department_id, name=department_name)
            self._session.merge(department)  # Merge to avoid duplicates
            self._session.commit()
        except SQLAlchemyError as e:
            self._session.rollback()
            raise e

    def fetch_departments(self):
        """Fetch all departments from the database."""
        try:
            return self._session.query(Department).all()
        except SQLAlchemyError as e:
            raise e

    def insert_municipality(self, municipality_id, municipality_name, department_id):
        """Insert a municipality into the database using ORM models."""
        try:
            municipality = Municipality(
                id_municipality=municipality_id, 
                name=municipality_name, 
                department_id=department_id
            )
            self._session.merge(municipality)  # Merge to avoid duplicates
            self._session.commit()
        except SQLAlchemyError as e:
            self._session.rollback()
            raise e

    def fetch_municipalities(self):
        """Fetch all municipalities from the database."""
        try:
            return self._session.query(Municipality).all()
        except SQLAlchemyError as e:
            raise e

    def insert_court_all(self, court_id, court_name, municipality_id):
        """Insert a court into the database using ORM models."""
        try:
            court = CourtAll(
                id_court=court_id, 
                name=court_name, 
                id_municipality=municipality_id
            )
            self._session.merge(court)  # Merge to avoid duplicates
            self._session.commit()
        except SQLAlchemyError as e:
            self._session.rollback()
            raise e

    def fetch_courts(self):
        """Fetch all courts from the database."""
        try:
            return self._session.query(Court).all()
        except SQLAlchemyError as e:
            raise e
        self._session.commit()


    def close(self):
        """Closes the session."""
        self._session.close()

