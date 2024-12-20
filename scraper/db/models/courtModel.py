from sqlalchemy import Column, ForeignKey, Integer, String 
from db.postgres import Base

class Court(Base):
    __tablename__ = 'courts'
    __table_args__ = {'schema': 'rpa_judicial'}

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    id_court = Column(Integer, nullable=True)
    id_municipality = Column(
        Integer, 
        ForeignKey('rpa_judicial.municipalities.id_municipality', ondelete="CASCADE"),
        nullable=True
    )

    def __str__(self) -> str:
            return f"Court(id={self.id}, name='{self.name}', id_court={self.id_court}, id_municipality={self.id_municipality})"
