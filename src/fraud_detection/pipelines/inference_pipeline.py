import pandas as pd

from fraud_detection.features.build_features import FeatureEngineering
from fraud_detection.models.artifacts import ModelArtifactManager
from fraud_detection.models.predict import Predictor
from fraud_detection.utils.logger import get_logger
from fraud_detection.utils.mlflow_manager import MLflowManager
from fraud_detection.utils.settings import settings


logger = get_logger(__name__)


class InferencePipeline:

    def __init__(self):
        logger.info("Initializing inference service...")
        self.feature_engineering = FeatureEngineering()
        self.artifact_manager = ModelArtifactManager()
        self.mlflow_manager = MLflowManager()

        self.model = self.mlflow_manager.load_champion_model()
        
        self.threshold = self.mlflow_manager.load_champion_threshold()

        if not 0 <= self.threshold <= 1:
            raise ValueError(
                f"Invalid champion threshold: {self.threshold}"
            )
        
        self.predictor = Predictor(
            model=self.model,
            threshold=self.threshold
        )

        # Get the exact feature names used during training
        self.feature_columns = (
            self.model.named_steps["preprocessor"]
            .feature_names_in_.tolist()
        )

        logger.info("Inference pipeline initialized.")

    def predict(self, transactions: pd.DataFrame) -> pd.DataFrame:

        logger.info("Inference started.")

        try:
            if transactions.empty:
                raise ValueError("Input transaction data is empty.")

            # Remove target if accidentally provided
            transactions = transactions.drop(
                columns=["is_fraud"],
                errors="ignore"
            )

            # 1. Feature engineering
            engineered_df = self.feature_engineering.engineer_features(
                transactions
            )

            # 2. Feature extraction
            processed_df = self.feature_engineering.extract_features(
                engineered_df
            )

            # 3. Verify required features
            missing_features = set(self.feature_columns) - set(
                processed_df.columns
            )

            if missing_features:
                raise ValueError(
                    f"Missing required features: {missing_features}"
                )

            # 4. Maintain training feature order
            processed_df = processed_df[self.feature_columns]

            # 5. Predict
            predictions = self.predictor.predict(processed_df)

            logger.info(f"predictions: {predictions["fraud_probability"][0]}")
            logger.info(f"predictions: {str(predictions["prediction"][0])}")
            
            # Combine transaction data and predictions
            response = pd.DataFrame({
            "category": transactions["category"],
            "amt": transactions["amt"],
            "gender": transactions["gender"],
            "state": transactions["state"],
            "city_pop": transactions["city_pop"],
            "age": engineered_df["age"],
            "hour": engineered_df["transaction_hour"],
            "day": engineered_df["transaction_day_of_week"],
            "distance": engineered_df["distance_km"],
            "trans_num": transactions["trans_num"],
            "prediction": predictions["prediction"],
            "fraud_probability": predictions["fraud_probability"]
            })
            
            logger.info("Inference completed successfully.")

            return response

        except Exception:
            logger.exception("Inference pipeline failed.")
            raise
