import logging
import logging.config
import os
from logging.handlers import TimedRotatingFileHandler
from datetime import datetime

# Directory for log files
LOG_DIR = os.getenv("LOG_DIR", "logs")
os.makedirs(LOG_DIR, exist_ok=True)

#Log file name format with timestamp placeholders
LOG_FILE_PATH = os.path.join(LOG_DIR, f"app_{datetime.now().strftime('%Y-%m-%d')}.log")

LOGGING_CONFIG = {
    "version" : 1,
    "disable_existing_loggers" : False,
    "formatters": {
        "standard" : {
            "format" : "%(asctime)s - %(levelname)s - %(name)s - %(filename)s:%(lineno)d - %(funcName)s - %(message)s", 
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "standard",
            "level": "INFO",
        },
        "file": {
            "class": "logging.handlers.TimedRotatingFileHandler",
            "filename": LOG_FILE_PATH,
            "formatter": "standard",
            "level": "INFO",
            "when" : "midnight",
            "interval": 1,
            "backupCount": 7,
            "encoding": "utf8",
        }, 
    },
    "root": {
        "handlers": ["console", "file"],
        "level": "INFO",
    },
    "loggers": {
        "app": {
            "handlers": ["console", "file"],
            "level": "INFO",
            "propagate": False
        },
    },

}

def setup_logging():
    logging.config.dictConfig(LOGGING_CONFIG)

# creating global logger instance
logger = logging.getLogger("app")