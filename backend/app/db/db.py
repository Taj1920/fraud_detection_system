import os
import time
import mysql.connector
from mysql.connector import Error
from pathlib import Path
from fraud_detection.utils.logger import setup_logger
from dotenv import load_dotenv
load_dotenv()

#config
DB_HOST=os.getenv("DB_HOST")
DB_USER=os.getenv("DB_USER")
DB_PASSWORD=os.getenv("DB_PASSWORD")
DB_NAME=os.getenv("DB_NAME")
DB_PORT=os.getenv("DB_PORT")


#logger
ROOT_DIR = Path(__file__).resolve().parents[3]
log_file = ROOT_DIR / "logs" / "app.log"
logger = setup_logger("database",log_file)





def get_connection(retries=5, delay=3):
    """Connect to MySQL with retry logic"""
    for attempt in range(retries):
        try:
            conn = mysql.connector.connect(
                host='mysql-db',        # Docker service name (NOT localhost)
                user='root',
                password='root',        # Change if different
                database='fraud_db',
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
