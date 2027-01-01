import mlflow
import mlflow.sklearn
from mlflow import MlflowClient
from mlflow.exceptions import MlflowException
from pathlib import Path
from fraud_detection.utils.logger import get_logger
from fraud_detection.utils.settings import settings

#logger
logger = get_logger(__name__)

class MLflowManager:
    def __init__(self, experiment_name : str | None = None):

        mlflow.set_tracking_uri(settings.mlflow_tracking_uri)

        self.experiment_name = (experiment_name or settings.mlflow_experiment_name)

        experiment = mlflow.get_experiment_by_name(self.experiment_name)

        if experiment is None:
            experiment_id = mlflow.create_experiment(
                name=self.experiment_name
            )
        else:
            experiment_id = experiment.experiment_id

        mlflow.set_experiment(experiment_id=experiment_id)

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
                key: value
                for key, value in metrics.items()
                if isinstance(value, (int, float))
                and not isinstance(value, bool)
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

            logger.info(f"model registered successfully. version: {model_version.version}")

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


    def set_champion_alias(self,model_version:str):
        logger.info(f"Assigning champion alias...")
        try:
            client = MlflowClient()

            client.set_registered_model_alias(
                name="fraud_detection_model",
                version=model_version,
                alias="champion"
            )

            logger.info(
            "Champion alias assigned to version %s",
            model_version
            )
        except Exception:
            logger.exception("Failed to assign champion alias.")
            raise


    def load_champion_model(self):
        model_uri = "models:/fraud_detection_model@champion"
        
        logger.info("Loading champion model..")
        try:

            model = mlflow.sklearn.load_model(model_uri)
            logger.info("Champion model loded successfully!")
            return model
        
        except Exception:
            logger.exception("Failed to load champion model")
            raise

    def load_champion_threshold(self):
        try:
            logger.info("loading champions threshold...")
            client = MlflowClient()
            champion = client.get_model_version_by_alias(
                name=settings.mlflow_model_name,
                alias="champion"
            )
            run = client.get_run(run_id=champion.run_id)
            threshold = run.data.metrics["threshold"]
            logger.info(f"Champion models threshold: {threshold}")
            return threshold
        except Exception:
            logger.exception("Unable to find champion threshold")
            raise  

    def log_artifacts(self, artifact_paths: list[str], artifact_path: str = "data_drift"):
        logger.info("Logging drift artifacts into MLflow...")

        try:
            for path in artifact_paths:
                file_path = Path(path)

                if not file_path.exists():
                    raise FileNotFoundError(
                        f"Artifact not found: {file_path}"
                    )

                mlflow.log_artifact(
                    local_path=str(file_path),
                    artifact_path=artifact_path
                )

            logger.info("Drift artifacts logged successfully.")

        except Exception:
            logger.exception("Failed to log artifacts into MLflow.")
            raise  

    def get_champion_version(self):

        client = MlflowClient()

        try:
            champion = client.get_model_version_by_alias(
                name=settings.mlflow_model_name,
                alias="champion"
            )
            return str(champion.version)
        
        except MlflowException as exc:
            if exc.error_code == "RESOURCE_DOES_NOT_EXIST":
                logger.info(
                    "No champion alias exists. Treating this as initial promotion."
                )
                return None

            logger.exception("Failed to retrieve current champion version.")
            raise

if __name__=="__main__":
    manager = MLflowManager()
    # threshold = manager.load_champion_threshold()
    # print(threshold)
    version = manager.get_champion_version()
    print(version)

