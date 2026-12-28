import pandas as pd
from fraud_detection.features.build_features import FeatureEngineering
from backend.app.db.crud import get_transactions_for_drift
from fraud_detection.utils.logger import get_logger
from fraud_detection.utils.settings import settings

#logger
logger = get_logger(__name__)

REFERENCE_DATA_PATH = settings.ROOT / "data" / "raw" / "FraudTrain.csv"

DRIFT_FEATURES = [
    "category",
    "amt",
    "gender",
    "state",
    "city_pop",
    "age",
    "transaction_hour",
    "transaction_day_of_week",
    "distance_km",
]


class DriftDataLoader:

    def __init__(self):
        self.feature_engineering = FeatureEngineering()

    def load_reference_data(self, n_samples: int = 10000) -> pd.DataFrame:
        logger.info("Loading reference training data...")

        if not REFERENCE_DATA_PATH.exists():
            raise FileNotFoundError(
                f"Reference dataset not found: {REFERENCE_DATA_PATH}"
            )

        df = pd.read_csv(REFERENCE_DATA_PATH)

        # Sample reference transactions
        df = df.sample(
            n=min(n_samples, len(df)),
            random_state=42
        )

        # Apply the same transformations used during training
        df = self.feature_engineering.engineer_features(df)
        df = self.feature_engineering.extract_features(df)

        # Remove target column
        df = df.drop(columns=["is_fraud"], errors="ignore")

        # Select features available in production
        df = df[DRIFT_FEATURES]

        logger.info("Reference data loaded: %s rows", len(df))

        return df

    def load_current_data(self, n_samples: int = 10000) -> pd.DataFrame:
        logger.info("Loading production transactions...")

        records = get_transactions_for_drift(n_samples)

        if records is None:
            raise RuntimeError(
                "Unable to retrieve production transactions."
            )

        if not records:
            raise ValueError(
                "No production transactions available for drift detection."
            )

        df = pd.DataFrame(records)

        # Align production column names with training features
        df = df.rename(
            columns={
                "hour": "transaction_hour",
                "day": "transaction_day_of_week",
                "distance": "distance_km",
            }
        )

        df = df[DRIFT_FEATURES]

        logger.info("Production data loaded: %s rows", len(df))

        return df

    def load_datasets(self, n_samples: int = 10000):
        reference_data = self.load_reference_data(n_samples)
        current_data = self.load_current_data(n_samples)

        return reference_data, current_data
