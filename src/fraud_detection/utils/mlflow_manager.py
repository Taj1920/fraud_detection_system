import mlflow
import mlflow.sklearn
from fraud_detection.utils.logger import get_logger
from fraud_detection.utils.settings import settings

#logger
logger = get_logger(__name__)

class MLflowManager:
    def __init__(self, experiment_name : str = "Fraud-Detection-System"):
        db_path = settings.ROOT / "mlflow.db"
    
        mlflow_tracking_uri = f"sqlite:///{db_path.as_posix()}"

        mlflow.set_tracking_uri(mlflow_tracking_uri)

        self.experiment_name = experiment_name

        mlflow.set_experiment(self.experiment_name)

        logger.info(f"Mlflow experiment configures: {self.experiment_name}")

    def start_run(self,run_name : str = "xgboost-training"):
        logger.info(f"Starting mlflow run: {run_name}")
        return mlflow.start_run(run_name=run_name)

    def end_run(self):
        if mlflow.active_run() is not None:
            mlflow.end_run()
        logger.info("mlflow run ended.")

    def log_metrics(self,metrics:dict):
        logger.info("logging metrics in mlflow...")
        try:
            numeric_metrics = {
                key:value
                for key,value in metrics.items()
                if isinstance(value,(int,float))
            }
            mlflow.log_metrics(metrics=numeric_metrics)
            logger.info("metrics logged successfully.")
        except Exception:
            logger.exception("Failed to log metrics into mlflow")
            raise

    def log_params(self,params:dict):
        logger.info("logging model parameters...")
        try:
            mlflow.log_params(params=params)
            logger.info("model parameters logged successfully.")
        except Exception:
            logger.exception("Failed to log params into mlflow.")
            raise

    def log_model(self, model):
        logger.info("Logging trained model in MLflow...")

        try:
            model_info = mlflow.sklearn.log_model(
                sk_model=model,
                name="fraud_detection_model",
                serialization_format="cloudpickle"
            )

            logger.info("Model logged successfully.")
            return model_info.model_uri

        except Exception:
            logger.exception("Failed to log model in MLflow.")
            raise

    def register_model(self,model_uri:str):
        logger.info("Registering model in MLflow...")
        try:
            model_version = mlflow.register_model(
                model_uri=model_uri,
                name = "fraud_detection_model"
            )

            logger.info(f"model registered successfully. version: {model_version}")

            return model_version
        except Exception:
            logger.exception("failed to register model.")
            raise
    def load_registered_model(self, model_name:str, version: str):
        model_uri = f"models:/{model_name}/{version}"

        logger.info("Loading registered model: %s", model_uri)

        try:
            model = mlflow.sklearn.load_model(model_uri)
            logger.info("Registered model loaded successfully.")
            return model

        except Exception:
            logger.exception("Failed to load registered model.")
            raise