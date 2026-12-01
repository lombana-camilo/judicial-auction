from datetime import date

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from db.models.court_all_model import CourtAll
from db.models.department_model import Department
from db.models.municipality_model import Municipality
from db.models.remate_document_model import RemateDocument
from db.models.remate_model import Remate


class DatabaseHandler:
    def __init__(self, session: Session):
        self._session = session

    def _merge(self, entity):
        """Insert or update one row (merge avoids duplicates on re-runs)."""
        try:
            self._session.merge(entity)
            self._session.commit()
        except SQLAlchemyError:
            self._session.rollback()
            raise

    def insert_department(self, department_id, department_name, portal_id):
        self._merge(
            Department(id_department=department_id, name=department_name, portal_id=portal_id)
        )

    def fetch_departments(self):
        return self._session.query(Department).all()

    def insert_municipality(self, municipality_id, municipality_name, department_id):
        self._merge(
            Municipality(
                id_municipality=municipality_id,
                name=municipality_name,
                department_id=department_id,
            )
        )

    def fetch_municipalities(self, only_active: bool = False):
        query = self._session.query(Municipality)
        if only_active:
            query = query.filter(Municipality.active.is_(True))
        return query.all()

    def insert_court_all(self, court_id, court_name, municipality_id):
        self._merge(CourtAll(id_court=court_id, name=court_name, id_municipality=municipality_id))

    def save_remate(self, remate: Remate) -> None:
        """Insert or update one remate; re-running the spider over the same dates is safe."""
        self._merge(remate)

    def fetch_remates_published_since(self, published_since: date) -> list[Remate]:
        return (
            self._session.query(Remate)
            .filter(Remate.publication_date >= published_since)
            .order_by(Remate.publication_date.desc())
            .all()
        )

    def stored_document_uuids(self, remate_article_ids: list[str]) -> set[str]:
        """Portal file ids already stored for these remates (one query, no decryption)."""
        rows = self._session.execute(
            select(RemateDocument.file_uuid).where(
                RemateDocument.remate_article_id.in_(remate_article_ids)
            )
        )
        return set(rows.scalars())

    def save_remate_document(self, document: RemateDocument) -> None:
        self._merge(document)

    def close(self):
        self._session.close()
