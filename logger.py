import json
import logging
import logging.handlers

from readyaml import RYS


# Custom Logging Print Style
class LogFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        log_record = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
        }
        if record.exc_info:
            log_record["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_record)

properties = RYS.readyamlcontent()

def setup_logging(
        name: str,
        log_file_name: str = properties["systemInfo"]["Logging"]["logFile"],
        log_level: str = properties["systemInfo"]["Logging"]["logLevel"],
        max_size: int = properties["systemInfo"]["Logging"]["maxBytes"],
        backup_count: int = properties["systemInfo"]["Logging"]["backupCount"],
        encoding: str = properties["systemInfo"]["Logging"]["encoding"]
) -> logging.Logger:

    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level))  # convert string to logging constant

    if logger.handlers:
        return logger

    formatter = LogFormatter(datefmt="%Y-%m-%d %H:%M:%S")

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # Rotating file handler
    file_handler = logging.handlers.RotatingFileHandler(
        log_file_name, maxBytes=max_size, backupCount=backup_count, encoding=encoding
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger
