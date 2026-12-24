import joblib
import json
from fraud_detection.utils.logger import get_logger
from fraud_detection.utils.settings import settings
from sklearn.pipeline import Pipeline
from xgboost import XGBClassifier

#logger
logger = get_logger(__name__)

class ModelArtifactManager:

    def __init__(self):
        self.artifact_path = settings.ROOT / "models" / "artifacts"
        self.artifact_path.mkdir(exist_ok=True,parents=True)

    def save_model(self,model_pipeline : Pipeline):
        logger.info("saving the model...")
        try:
            preprocessor = model_pipeline.named_steps["preprocessor"]
            xgb_model = model_pipeline.named_steps["model"]

            #save preprocessing pipeline
            joblib.dump(preprocessor,self.artifact_path / "preprocessor.pkl")

            #save xgb model
            xgb_model.save_model(self.artifact_path / "xgboost_model.json")
            logger.info("model artifacts saved in artifacts successfully!")
        except Exception:
            logger.exception("Model save failed.")
            raise

    def save_threshold(self,threshold:float):
        logger.info("saving classification threshold...")
        try:
            threshold_path = self.artifact_path / "threshold.json"

            with open(threshold_path,"w") as file:
                json.dump({"threshold":threshold},file,indent=4)

            logger.info("classification threshold saved.")
        except Exception:
            logger.exception("Threshold save failed")
            raise

    def save_metrics(self,metrics:dict):
        logger.info("Saving evaluation metrics...")
        try:
            metrics_path = self.artifact_path / "metrics.json"

            with open(metrics_path,"w") as file:
                json.dump(metrics,file,indent=4)

            logger.info("Evaluation metrics saved.")
        except Exception:
            logger.exception("Metrics save failed")
            raise

    def load_model(self) -> Pipeline:
        logger.info("Loading saved model...")
        try:
            preprocessor_path = self.artifact_path / "preprocessor.pkl"
            model_path = self.artifact_path / "xgboost_model.json"
            if not preprocessor_path.exists():
                raise FileNotFoundError(f"Preprocessor not found: {preprocessor_path}")

            if not model_path.exists():
                raise FileNotFoundError(f"XGBoost model not found: {model_path}")
            
            preprocessor = joblib.load(preprocessor_path)
            xgb_model = XGBClassifier()
            xgb_model.load_model(model_path)

            #reconstruct original pipeline
            model_pipeline = Pipeline([
                ("preprocessor",preprocessor),
                ("model",xgb_model)
            ])
            logger.info("model loaded successfully!")
            return model_pipeline

        except Exception:
            logger.exception("Model loading failed.")
            raise

    def load_threshold(self)->float:
        logger.info("loading threshold...")
        try:
            threshold_path = self.artifact_path / "threshold.json"
            if not threshold_path.exists():
                raise FileNotFoundError(f"Threshold not found: {threshold_path}")

            with open(threshold_path,"r") as file:
                threshold_data = json.load(file)

            return threshold_data["threshold"]
        except Exception:
            logger.exception("Failed to load threshold")
            raise
