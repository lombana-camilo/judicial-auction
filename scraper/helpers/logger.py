import os
from datetime import datetime

class LoggerHelper:
    @staticmethod
    def generate_log_file_path(spider_name: str, log_dir: str = "logs", extension: str = "log") -> str:
        """
        Generates a log file path with a timestamp.

        Args:
            spider_name (str): The name of the spider (used as part of the file name).
            log_dir (str): The directory to store the log file. Defaults to "logs".
            extension (str): The file extension. Defaults to "log".

        Returns:
            str: The full path to the log file.
        """
        # Ensure the log directory exists
        os.makedirs(log_dir, exist_ok=True)

        # Generate a timestamped file name
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_name = f"{spider_name}_{timestamp}.{extension}"

        # Return the full path
        return os.path.join(log_dir, file_name)

