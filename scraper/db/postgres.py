from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import declarative_base, sessionmaker

from config.envs import envs

pg = envs["postgresql"]
DATABASE_URL = URL.create(
    "postgresql+psycopg2",
    username=pg["user"],
    password=pg["password"],
    host=pg["host"],
    port=pg["port"],
    database=pg["name"],
)

SCHEMA = "rpa_judicial"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
