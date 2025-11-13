# common/logger.py
import logging
from logging.handlers import RotatingFileHandler
# from opencensus.ext.azure.log_exporter import AzureLogHandler
from common.settings import get_settings
import os

def get_logger(name: str = __name__):
    settings = get_settings()
    logger = logging.getLogger(name)
    logger.setLevel(settings.log_level)

    if not logger.handlers:
        # 1️⃣ Console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(logging.Formatter(
            "[%(asctime)s] [%(levelname)s] %(name)s: %(message)s"
        ))
        logger.addHandler(console_handler)

        # 2️⃣ File handler (write logs to local file)

        log_dir = getattr(settings, "log_directory", "logs")  # configurable via settings
        os.makedirs(log_dir, exist_ok=True)
        log_file = os.path.join(log_dir, "app.log")

        file_handler = RotatingFileHandler(
            filename=log_file,
            mode='a',
            maxBytes=5 * 1024 * 1024,  # 5 MB per file
            backupCount=5,             # keep last 5 files
            encoding='utf-8',
            delay=False
        )
        file_handler.setFormatter(logging.Formatter(
            "[%(asctime)s] [%(levelname)s] %(name)s: %(message)s"
        ))
        logger.addHandler(file_handler)

        # 3️⃣ Azure Application Insights handler (optional)
        if getattr(settings, "app_insights_connectionstring", None):
            ai_handler = AzureLogHandler(
                connection_string=settings.app_insights_connectionstring
            )
            logger.addHandler(ai_handler)

    return logger
