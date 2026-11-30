import os

from dotenv import load_dotenv

# Load environment variables from the .env file at the project root
load_dotenv()

envs = {
    "postgresql": {
        "host": os.getenv("POSTGRES_HOST", "localhost"),
        "port": int(os.getenv("POSTGRES_PORT", 5434)),
        "user": os.getenv("POSTGRES_USER", "scraper"),
        "password": os.getenv("POSTGRES_PASSWORD", "scraper"),
        "name": os.getenv("POSTGRES_DB", "judicial_auction"),
    },
}
