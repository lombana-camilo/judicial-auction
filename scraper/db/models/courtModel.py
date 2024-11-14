from sqlalchemy import Column, Integer, String 
from db.postgres import Base

class Court(Base):
    __tablename__ = 'courts'
    __table_args__ = {'schema': 'rpa_judicial'}

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    id_court = Column(Integer)

