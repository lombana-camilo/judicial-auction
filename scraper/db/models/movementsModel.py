from sqlalchemy import TIMESTAMP, Column, Integer, String 
from db.postgres import Base

class Movement(Base):
    __tablename__ = 'movements'
    __table_args__ = {'schema': 'rpa_judicial'}

    id = Column(Integer, primary_key=True, autoincrement=True)
    movement_date = Column(TIMESTAMP, nullable=False)
    movement_type = Column(String, nullable=True)
    file = Column(String, nullable=True)

