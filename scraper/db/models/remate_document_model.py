from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, LargeBinary, String, func
from sqlalchemy.orm import Mapped, mapped_column

from db.postgres import SCHEMA, Base


class RemateDocument(Base):
    """A document attached to a remate (usually the auction notice as a PDF).

    The file and its extracted text name the parties and the property, so both are stored
    only encrypted (see helpers/encryption.py). The other columns hold no personal data.
    """

    __tablename__ = "remate_documents"
    __table_args__ = {"schema": SCHEMA}

    file_uuid: Mapped[str] = mapped_column(String, primary_key=True)  # the portal's file uuid
    remate_article_id: Mapped[str] = mapped_column(
        ForeignKey(f"{SCHEMA}.remates.article_id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String)
    content_type: Mapped[str | None] = mapped_column(String)
    size_bytes: Mapped[int] = mapped_column(Integer)
    # SHA-256 of the original file: detects changes on the portal and verifies decryption
    sha256: Mapped[str] = mapped_column(String(64))
    content_encrypted: Mapped[bytes] = mapped_column(LargeBinary)
    text_encrypted: Mapped[bytes | None] = mapped_column(LargeBinary)
    text_chars: Mapped[int | None] = mapped_column(Integer)  # 0 = no text layer (needs OCR)
    downloaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
