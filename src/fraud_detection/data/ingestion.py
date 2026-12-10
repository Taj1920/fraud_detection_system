import pandas as pd
from fraud_detection.utils.settings import settings
from fraud_detection.utils.logger import get_logger


#logger
logger = get_logger(__name__)

class DataIngestion:
    def __init__(self):
        logger.info("Initializing data loader...")
        self.data_path =  settings.ROOT / "data" / "raw" / "FraudTrain.csv"
        logger.info("Data loader Initialized!")

    def load_data(self) -> pd.DataFrame:    
        if not self.data_path.exists():
            raise FileNotFoundError(f"File {self.data_path} not found.")

        try:
            df = pd.read_csv(self.data_path,index_col=[0])
            logger.info(f"Fraud dataset loaded successfully! . shape: {df.shape}")
            return df
        except Exception:
            logger.exception("Failed to load dataset")
            raise

            

            
