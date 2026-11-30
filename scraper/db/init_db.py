"""Create the schema and tables. Safe to run more than once."""

from sqlalchemy import text

# Import the models so they register on Base.metadata
from db.models import (  # noqa: F401
    court_all_model,
    department_model,
    municipality_model,
    remate_document_model,
    remate_model,
)
from db.postgres import SCHEMA, Base, engine


def init_db():
    with engine.begin() as conn:
        conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {SCHEMA}"))
    Base.metadata.create_all(engine)


if __name__ == "__main__":
    init_db()
    print(f"Schema '{SCHEMA}' and tables are ready: {', '.join(Base.metadata.tables)}")
