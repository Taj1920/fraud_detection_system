import os
import logging


os.makedirs("./logs",exist_ok=True)
def get_logger(name):
    logger = logging.getLogger(name)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
        handlers=[logging.FileHandler(filename=f"logs/app.log"),
                  logging.StreamHandler()],
        datefmt="%d-%m-%Y %H:%M:%S",
    )
    return logger

if __name__=="__main__":
    logger = get_logger(__name__)
    logger.info("logger test message")