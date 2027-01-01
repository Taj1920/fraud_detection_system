import time
import mysql.connector
from mysql.connector import Error
from fraud_detection.utils.logger import get_logger
from fraud_detection.utils.settings import settings

#logger
logger = get_logger(__name__)


def get_connection(retries=5, delay=3):
    """Connect to MySQL with retry logic"""
    for attempt in range(retries):
        try:
            conn = mysql.connector.connect(
                host=settings.db_host,
                port=settings.db_port,
                user=settings.db_user,
                password=settings.db_password,
                database=settings.db_name,
            )
            logger.info("Database connected successfully!")
            return conn
        except Error as err:
            if err.errno == 2003:
                logger.error(f" Attempt {attempt + 1}/{retries}: MySQL not ready yet. Retrying in {delay}s...")
                time.sleep(delay)
            else:
                logger.error(f" Database Error: {err}")
                time.sleep(delay)
    
    logger.info("Could not connect to database after retries")
    return None
