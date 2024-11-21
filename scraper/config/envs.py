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
        "ssh_key_path": os.getenv("POSTGRES_SSH_KEY_FILENAME", ""),
    },
    "filebrowser": {
        "file_storage_path": os.getenv("FILE_STORAGE_PATH"),
        "filebrowser_domain": os.getenv("FILEBROWSER_DOMAIN", "localhost:82"),
    },
}
