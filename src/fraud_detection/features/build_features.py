import numpy as np
import pandas as pd
from fraud_detection.utils.logger import get_logger


#logger
logger = get_logger(__name__)
class FeatureEngineering:


    def engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        logger.info("Feature engineering initiated..")
        #create a copy of dataframe
        df = df.copy()

        #convert date columns
        transaction_date = pd.to_datetime(df["trans_date_trans_time"],errors="raise")
        dob = pd.to_datetime(df["dob"],errors="raise")

        #create age at transaction time
        df["age"] = (transaction_date.dt.year - dob.dt.year -
                    (
                    (transaction_date.dt.month < dob.dt.month) | 
                    ((transaction_date.dt.month == dob.dt.month) & (transaction_date.dt.day < dob.dt.day))
                    ).astype(int)
                    )

        #time-based features
        df["transaction_hour"] =  transaction_date.dt.hour
        df["transaction_day_of_week"] = transaction_date.dt.day_of_week
        df["transaction_month"] = transaction_date.dt.month

        #Haversine Distance calculation (kilometers)
        lat1 = np.radians(df["lat"])
        lon1 = np.radians(df["long"])
        lat2 = np.radians(df["merch_lat"])
        lon2 = np.radians(df["merch_long"])

        dlat = lat2-lat1
        dlon = lon2-lon1

        a = (
            np.sin(dlat / 2) ** 2
            + np.cos(lat1) * np.cos(lat2)
            * np.sin(dlon / 2) ** 2
        )

        a = np.clip(a, 0, 1)
        
        df["distance_km"] = (
            6371 * 2 * np.arcsin(np.sqrt(a))
        )

        logger.info("Feature engineering completed!")
        return df


    def extract_features(self,df : pd.DataFrame) -> pd.DataFrame:
        logger.info("Processing Feature extraction....")
        df = df.copy()
        #Remove unwanted columns
        unwanted_cols = [
            "trans_date_trans_time",
            "cc_num",
            "merchant",
            "first",
            "last",
            "street",
            "city",
            "zip",
            "lat",
            "long",
            "job",
            "dob",
            "trans_num",
            "unix_time",
            "merch_lat",
            "merch_long",
        ]
        df = df.drop(unwanted_cols, axis=1)
        logger.info("Feature extraction completed!")

        return df
