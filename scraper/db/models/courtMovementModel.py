from sqlalchemy import Column, ForeignKey, Integer, PrimaryKeyConstraint, String
from db.postgres import Base

class CourtMovement(Base):
    __tablename__ = 'court_movements'
    __table_args__ = (
        PrimaryKeyConstraint('court_id', 'movement_id', name='court_movements_pk'),
        {'schema': 'rpa_judicial'}
    )

    court_id = Column(Integer, ForeignKey("rpa_judicial.courts.id_court", ondelete="CASCADE"), nullable=False)
    movement_id = Column(Integer, ForeignKey("rpa_judicial.movements.id", ondelete="CASCADE"), nullable=False)
    publication_url = Column(String)
