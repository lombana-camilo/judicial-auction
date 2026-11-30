from datetime import date, datetime

from sqlalchemy import Date, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from db.postgres import SCHEMA, Base


class Remate(Base):
    """A judicial auction notice as listed on the portal."""

    __tablename__ = "remates"
    __table_args__ = {"schema": SCHEMA}

    article_id: Mapped[str] = mapped_column(String, primary_key=True)  # the portal's article id
    title: Mapped[str] = mapped_column(String)
    publication_date: Mapped[date] = mapped_column(Date, index=True)
    # 12-digit court code; not a foreign key, so remates can be stored before the court catalogue
    court_id: Mapped[str | None] = mapped_column(String, index=True)
    court_name: Mapped[str | None] = mapped_column(String)
    municipality: Mapped[str | None] = mapped_column(String)
    department: Mapped[str | None] = mapped_column(String)
    detail_url: Mapped[str] = mapped_column(String)
    first_seen_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
