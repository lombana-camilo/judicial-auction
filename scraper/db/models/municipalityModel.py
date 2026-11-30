from sqlalchemy import Boolean, Column, ForeignKey, String

from db.postgres import SCHEMA, Base


class Municipality(Base):
    __tablename__ = "municipalities"
    __table_args__ = {"schema": SCHEMA}

    id_municipality = Column(String, primary_key=True)  # DANE code, e.g. "05266"
    name = Column(String, nullable=False)
    active = Column(Boolean, default=False)
    department_id = Column(String, ForeignKey(f"{SCHEMA}.departments.id_department"), nullable=True)
