import pandas as pd
from pathlib import Path
from fraud_detection.utils.logger import get_logger


#logger
logger = get_logger(__name__)

class DataIngestion:
    def __init__(self,data_path : Path):
        logger.info("Initializing data loader...")
        self.data_path =  data_path
        logger.info("Data loader Initialized!")

    def load_data(self) -> pd.DataFrame:    
        if not self.data_path.exists():
            raise FileNotFoundError(f"File {self.data_path} not found.")

        try:
            if self.data_path.suffix==".csv":
                df = pd.read_csv(self.data_path,index_col=[0])
            elif self.data_path.suffix==".parquet":
                df = pd.read_parquet(self.data_path,index_col=[0])
            else:
                raise ValueError(f"Unsupported file format: {self.data_path.suffix}")

            logger.info(f"Fraud dataset loaded successfully! . shape: {df.shape}")
            return df
        except Exception:
            logger.exception("Failed to load dataset")
            raise

            

            
