import pandas as pd

from fraud_detection.data.ingestion import DataIngestion
from fraud_detection.data.validation import DataValidator
from fraud_detection.features.build_features import FeatureEngineering
from fraud_detection.models.evaluate import ModelEvaluator
from fraud_detection.utils.settings import settings
from fraud_detection.utils.mlflow_manager import MLflowManager
from fraud_detection.utils.logger import get_logger

logger = get_logger(__name__)


class EvaluationPipeline:

    def __init__(self, best_model:dict,model_version: str):
        logger.info("Initializing Evaluaiton pipeline...")
        self.data_path = (
            settings.ROOT / "data" / "raw" / "FraudTest.csv"
        )

        self.ingestion = DataIngestion(self.data_path)
        
        self.feature_engineering = FeatureEngineering()
        self.model_evaluator = ModelEvaluator()

        self.mlflow_manager = MLflowManager(
            experiment_name=settings.mlflow_experiment_name
        )

        self.model_version = model_version
        self.best_model = best_model

    def run_pipeline(self):
        logger.info("Evaluating best model on Final test dataset...")
        # 1. Load test dataset
        test_raw = self.ingestion.load_data()

        # 2. Validate dataset
        validator = DataValidator(test_raw)
        validator.validate()

        # 3. Apply feature engineering
        engineered_df = self.feature_engineering.engineer_features(test_raw)
        processed_df = self.feature_engineering.extract_features(engineered_df)
        
        # 4. Separate X_test and y_test
        X_test = processed_df.drop("is_fraud",axis=1)
        y_test = processed_df["is_fraud"]

        # 5. Load registered candidate model
        model = self.mlflow_manager.load_registered_model(model_name=settings.mlflow_model_name,
                                                  version=self.model_version)
        
        # 6. Retrieve optimized threshold
        threshold = self.best_model["threshold"]
        
        logger.info(f"loaded best model: {model}")
        # 7. Evaluate model
        metrics = self.model_evaluator.model_evaluate(model,
                                            X_test,
                                            y_test,
                                            threshold=threshold)

        
        
        # 8. Check acceptance criteria
        if not (metrics["recall"]>=0.90):
            raise ValueError("candidate failed minimum recall requirement.")
        
        # 9. Promote to Champion if accepted
        self.mlflow_manager.set_champion_alias(
            model_version=self.model_version
        )

        return metrics

