import logging
import random
import time
import io

# Buffer to store logs
log_buffer = io.StringIO()

def setup_logger():
    """Sets up a simple logger to console and a buffer."""
    logger = logging.getLogger("JobExtractor")
    logger.setLevel(logging.INFO)
    
    # Console handler
    console_handler = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # Buffer handler to capture logs for notes
    buffer_handler = logging.StreamHandler(log_buffer)
    buffer_handler.setFormatter(formatter)
    logger.addHandler(buffer_handler)
    
    return logger

logger = setup_logger()

def get_logs():
    """Returns the content of the log buffer."""
    return log_buffer.getvalue()

def human_delay(min_seconds=1, max_seconds=3):
    """Sleeps for a random amount of time to simulate human behavior."""
    time.sleep(random.uniform(min_seconds, max_seconds))
