import os
import re

class MyFileHandler:

    def __init__(self, base_path=None, domain=None):
        from config.envs import envs
        self._base_path = base_path or envs['filebrowser']['file_storage_path']
        self._domain = domain or envs['filebrowser']['filebrowser_domain']
        self._main_folder_name = "court_movements"

    def create_folder_path(self, court_name: str, title: str, date: str) -> str:
        """Generate the folder path for a given court document."""
        sanitized_title = self.sanitize_string(title)
        sanitized_date = date.replace("-", "")
        folder_path = os.path.join(self._main_folder_name, f"{court_name}/{sanitized_title}_{sanitized_date}")
        full_path = os.path.join(self._base_path, folder_path)
        os.makedirs(full_path, exist_ok=True)
        return folder_path

    def generate_public_url(self, folder_path: str) -> str:
        """Generate a public URL for the folder."""
        return f"{self._domain}/{folder_path}"

    def sanitize_string(self, value: str) -> str:
        """Sanitize a string for file paths."""
        return re.sub(r'[^\w\s]', '_', value).strip().replace(" ", "_")

