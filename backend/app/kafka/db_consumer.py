import json
import time
from kafka import KafkaConsumer
from backend.app.db.init_db import create_table
from backend.app.db.crud import insert_prediction
from fraud_detection.utils.logger import get_logger
from fraud_detection.utils.settings import settings


#logger
logger = get_logger(__name__)


#kafka prediction consumer 
while True:
    try:
        consumer = KafkaConsumer(
            settings.output_topic,
            bootstrap_servers=settings.kafka_bootstrap_servers,
            value_deserializer=lambda x: json.loads(x.decode("utf-8")),
            group_id = "fraud_prediction_db_group",
            auto_offset_reset = "earliest",
            enable_auto_commit = False
        )
        logger.info("kafka consumer connected...")
        break
    except Exception as e:
        logger.info(f"kafka connection retrying...{e}")
        time.sleep(5)

#create table
create_table()


#consume prediction data from kafka
for msg in consumer:
    data = msg.value

    try:
        insert_prediction(data)

        consumer.commit()   # commit only after DB success

        logger.info(f"Inserted into DB: {data}")

    except Exception:
        logger.exception("Failed to process transaction")
        continue