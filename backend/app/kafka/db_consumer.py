import json
import time
from kafka import KafkaConsumer
from backend.app.db.init_db import create_table
from backend.app.db.crud import insert_prediction
from backend.app.kafka.config import OUTPUT_TOPIC,KAFKA_BOOTSTRAP_SERVERS,GROUP_ID
from pathlib import Path
from fraud_detection.utils.logger import setup_logger


#logger
ROOT_DIR = Path(__file__).resolve().parents[3]
log_file = ROOT_DIR / "logs" / "kafka.log"
logger = setup_logger("db_consumer",log_file)

while True:
    try:
        consumer = KafkaConsumer(
            OUTPUT_TOPIC,
            bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
            value_deserializer=lambda x: json.loads(x.decode("utf-8")),
            group_id = GROUP_ID,
            auto_offset_reset="earliest",
            enable_auto_commit=False
        )
        logger.info("kafka consumer connected...")
        break
    except Exception as e:
        logger.info(f"kafka connection retrying...{e}")
        time.sleep(5)

#create table
create_table()

for msg in consumer:
    data = msg.value

    try:
        insert_prediction(data)

        consumer.commit()   # commit only after DB success

        logger.info(f"Inserted into DB: {data}")

    except Exception as e:
        logger.error(f"Error: {e}")