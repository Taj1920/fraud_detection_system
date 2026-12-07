import numpy as np
import pandas as pd

class FeatureEngineering:
    def __init__(self,df):
        #copy df
        self.df = df.copy()


    def engineer_features(self) -> pd.DataFrame:
        #create a copy of dataframe
        df = self.df.copy()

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

        return df


    def extract_features(self,df : pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        #Remove unwanted columns
        unwanted_cols = [
            "trans_date_trans_time",
            "cc_num",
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

        return df


if __name__=="__main__":
    from pathlib import Path
    
    train_data_path = Path(__file__).resolve().parents[3] / "data" / "raw" / "FraudTrain.csv"

    train_raw = pd.read_csv(train_data_path,index_col=[0])

    feature_engineering = FeatureEngineering(train_raw)
    engineered_df = feature_engineering.engineer_features()
    processed_df = feature_engineering.extract_features(engineered_df)

    print(engineered_df.shape)
    print(processed_df.shape)
    print(processed_df.columns.tolist())
    print(processed_df.isnull().sum().sum())