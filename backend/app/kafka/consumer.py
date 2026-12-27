import json
import time
import requests
from kafka import KafkaConsumer,KafkaProducer
from fraud_detection.utils.settings import settings 
from fraud_detection.utils.logger import get_logger

#logger
logger = get_logger(__name__)


#kafka input stream consumer
while True:
    try:
        consumer = KafkaConsumer(
            settings.topic_name,
            bootstrap_servers = settings.kafka_bootstrap_servers,
            group_id = settings.group_id,
            value_deserializer = lambda x: json.loads(x.decode("utf-8")),
            enable_auto_commit = False
        )
        logger.info("consumer connected to kafka...")
        break
    except Exception as e:
        logger.error(f"kafka not ready retryig..{e}")
        time.sleep(5)

        
#kafka prediciton result producer
while True:
    try:
        producer = KafkaProducer(
            bootstrap_servers = settings.kafka_bootstrap_servers,
            value_serializer = lambda v:json.dumps(v).encode("utf-8")
        )
        logger.info("output producer connected to kafka...")
        break
    except Exception as e:
        logger.error(f"kafka not ready retrying...{e}")
        time.sleep(5)

for message in consumer:
    data = message.value
    logger.info(f"message: {data}")
    try:
        response = requests.post("http://fastapi:8000/predict",json = data,timeout = 10)

        response.raise_for_status()

        prediction = response.json()

        future = producer.send(settings.output_topic,value=prediction)

        future.get(timeout=10)


        consumer.commit()# msg successfully processed

        logger.info(f"sent prediction: {data}")

    except Exception:
        logger.exception("Failed to process transaction")
        continue

    