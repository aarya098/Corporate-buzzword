"""Logging Configuration"""

import logging
import os
from datetime import datetime


def setup_logger(name: str, log_level: str = "INFO") -> logging.Logger:
    """Set up logger with file and console handlers."""
    
    os.makedirs("./logs", exist_ok=True)
    
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level))
    
    # Remove existing handlers
    logger.handlers.clear()
    
    # File handler
    log_file = f"./logs/{name}_{datetime.now().strftime('%Y%m%d')}.log"
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(getattr(logging, log_level))
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, log_level))
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger


# Create loggers for different modules
app_logger = setup_logger("app")
api_logger = setup_logger("api")
rag_logger = setup_logger("rag")
database_logger = setup_logger("database")
security_logger = setup_logger("security")
