from sqlalchemy import Column, Integer, String
from db.postgres import Base

class Department(Base):
    __tablename__ = 'departments'
    __table_args__ = {'schema': 'rpa_judicial'}

    id_department = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=True)
