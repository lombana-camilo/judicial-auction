import os
from typing import TypedDict

from dotenv import load_dotenv

# Load environment variables from the .env file at the project root
load_dotenv()


class PostgresConfig(TypedDict):
    host: str
    port: int
    user: str
    password: str
    name: str


class Envs(TypedDict):
    postgresql: PostgresConfig


envs: Envs = {
    "postgresql": {
        "host": os.getenv("POSTGRES_HOST", "localhost"),
        "port": int(os.getenv("POSTGRES_PORT", "5434")),
        "user": os.getenv("POSTGRES_USER", "scraper"),
        "password": os.getenv("POSTGRES_PASSWORD", "scraper"),
        "name": os.getenv("POSTGRES_DB", "judicial_auction"),
    },
}
