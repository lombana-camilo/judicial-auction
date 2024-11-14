from sqlalchemy import Column, Integer, String, Boolean
from db.postgres import Base

class Municipality(Base):
    __tablename__ = 'municipalities'
    __table_args__ = {'schema': 'rpa_judicial'}

    id_municipality = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    active = Column(Boolean, default=False)

