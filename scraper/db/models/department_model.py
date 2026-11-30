from sqlalchemy import Column, String

from db.postgres import SCHEMA, Base


class Department(Base):
    __tablename__ = "departments"
    __table_args__ = {"schema": SCHEMA}

    id_department = Column(String, primary_key=True)  # DANE code, e.g. "05"
    portal_id = Column(String, nullable=True)  # data-id the portal needs to load municipalities
    name = Column(String, nullable=True)
