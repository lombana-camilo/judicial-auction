import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

envs = {
    "environment": os.getenv("ENVIRONMENT", "local"),
    "postgresql": {
        "host": os.getenv("POSTGRES_HOST", "localhost"),
        "port": int(os.getenv("POSTGRES_PORT", 5432)),
        "user": os.getenv("POSTGRES_USER", "postgres"),
        "password": os.getenv("POSTGRES_PASSWORD", ""),
        "name": os.getenv("POSTGRES_DB", "postgres"),
        "ssh_host": os.getenv("POSTGRES_SSH_HOST", ""),
        "ssh_port": int(os.getenv("POSTGRES_SSH_PORT", 22)),
        "ssh_user": os.getenv("POSTGRES_SSH_USER", ""),
    },
    "filebrowser": {
        "file_storage_path": os.getenv("FILE_STORAGE_PATH"),
        "filebrowser_domain": os.getenv("FILEBROWSER_DOMAIN", "localhost:82"),
    },
    "scrapyd":{
        "url": os.getenv("SCRAPYD_URL","localhost:8600"),
    },
    "cleanup":{
        "movements_and_files": os.getenv("CLEANUP_MOVEMENTS_DAYS", 180),
        "logs": os.getenv("CLEANUP_LOGS_DAYS", 30),
    },
    "scrapeops":{
        "apy_key": os.getenv("SCRAPEOPS_API_KEY"),
        "random_headers_active": os.getenv("SCRAPEOPS_RANDOM_HEADERS_ACTIVE", False),
        "num_results": os.getenv("SCRAPEOPS_RANDOM_HEADERS_NUM_RESULTS", 50),
    }
}
