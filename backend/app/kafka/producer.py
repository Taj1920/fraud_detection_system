import json
import time
import pandas as pd
from fraud_detection.utils.logger import get_logger
from kafka import KafkaProducer
from fraud_detection.utils.settings import settings

#logger
logger = get_logger(__name__)


#kafka producer
while True:
    try:
        producer = KafkaProducer(
            bootstrap_servers=settings.kafka_bootstrap_servers,
            value_serializer = lambda v: json.dumps(v).encode("utf-8")
        )
        logger.info("connected to kafka")
        break
    except Exception as e:
        logger.error(f"kafka not ready retrying....{e}")
        time.sleep(5)


TOPIC = settings.topic_name

#stream data logic

def stream_data():
    logger.info("producer started...")
    try:
        test_data_path = settings.ROOT / "data" / "raw" / "FraudTest.csv"
        df = pd.read_csv(test_data_path,index_col=0)
        df = df.drop("is_fraud",axis=1)
        df = df.sample(frac=1,random_state=42)
        for _,row in df.iterrows():
            data = row.to_dict()
            future = producer.send(TOPIC,value = data)
            future.get(timeout=10)
            logger.info(f"sent to kafka {data}")
            #delay
            time.sleep(settings.stream_delay)
        producer.flush()

    except Exception:
        logger.exception(f"Failed to stream transactions")
        raise
    finally:
        producer.flush()
        producer.close()

    

if __name__=="__main__":
    stream_data()