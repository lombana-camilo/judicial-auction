from sqlalchemy import Column, ForeignKey, Integer, String 
from db.postgres import Base

class CourtAll(Base):
    __tablename__ = 'courts_all'
    __table_args__ = {'schema': 'rpa_judicial'}

    id_court = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    id_municipality = Column(
        Integer, 
        ForeignKey('rpa_judicial.municipalities.id_municipality', ondelete="CASCADE"),
        nullable=True
    )
