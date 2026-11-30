from sqlalchemy import Column, ForeignKey, String

from db.postgres import SCHEMA, Base


class CourtAll(Base):
    __tablename__ = "courts_all"
    __table_args__ = {"schema": SCHEMA}

    id_court = Column(String, primary_key=True)  # 12-digit court code, e.g. "052663103001"
    name = Column(String, nullable=False)
    id_municipality = Column(
        String,
        ForeignKey(f"{SCHEMA}.municipalities.id_municipality", ondelete="CASCADE"),
        nullable=True,
    )
