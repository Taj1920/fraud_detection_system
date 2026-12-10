import joblib
import pandas as pd
import os

import mlflow
import mlflow.sklearn
from mlflow.tracking import MlflowClient

from pathlib import Path
from fraud_detection.features.build_features import engineer_features,extract_features
from src.fraud_detection.models.training.train import Trainer
from src.fraud_detection.models.training.evaluate import model_evaluate
from fraud_detection.utils.logger import setup_logger

from imblearn.over_sampling import SMOTE
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.preprocessing import StandardScaler,OneHotEncoder
from imblearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from dotenv import load_dotenv
load_dotenv()

#Root dir
ROOT_DIR = Path(__file__).resolve().parents[2]
#dataset paths
train_path = ROOT_DIR / "data" / "fraudTrain.csv"
test_path = ROOT_DIR / "data" / "fraudTest.csv"

#log file path
log_path = ROOT_DIR / "logs" / "model.log"
logger = setup_logger("model_pipeline",log_path)

#model save paths
MODELS_DIR = Path(__file__).resolve().parents[1]
ARTIFACTS_DIR = MODELS_DIR / "artifacts"
MODELS_ARTIFACTS = ARTIFACTS_DIR / "models"
BEST_MODEL_DIR = ARTIFACTS_DIR / "best_model"
# create folders
MODELS_ARTIFACTS.mkdir(parents=True, exist_ok=True)
BEST_MODEL_DIR.mkdir(parents=True, exist_ok=True)

#mlflow
TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI")
mlflow.set_tracking_uri(TRACKING_URI)
mlflow.set_experiment("fraud_detection_system")


def load_dataset(file_path):
    df = pd.read_csv(file_path,index_col=0)
    return df

    
def pipeline():
    logger.info("model pipeline initiated")

    #1. load datasets
    logger.info("Ingesting Data...")
    train = load_dataset(train_path)
    test = load_dataset(test_path)

    #2. feature engineering
    logger.info("Performing Feature engineering...")
    train = engineer_features(train)
    test = engineer_features(test)

    #3. feature extraction
    logger.info("Extracting Features...")
    train = extract_features(train)
    test = extract_features(test)

    #4. Divide data into training and testing
    logger.info("created train and test datasets...")
    X_train = train.drop("is_fraud",axis=1)
    y_train = train.is_fraud
    X_test = test.drop("is_fraud",axis=1)
    y_test = test.is_fraud

    #5.--- Preprocessing pipeline---

    logger.info("preprocessing data...")
    #Divide numerical and categorical columns
    numeric_cols = X_train.select_dtypes(include="number").columns
    cat_cols = X_train.select_dtypes(include="object").columns

    preprocessor = ColumnTransformer([
            ("scaler",StandardScaler(),numeric_cols),
            ("encoder",OneHotEncoder(handle_unknown="ignore"),cat_cols)
    ])

    #6. ---Models---
    logger.info("xg boost model initialized...")
    xgb = Pipeline([
        ("preprocessor",preprocessor),
        ("smote",SMOTE()),
        ("model",XGBClassifier(n_estimators=300,max_depth=6,random_state=42))
    ])

    logger.info("random forest model initialized...")
    rf = Pipeline([
        ("preprocessor",preprocessor),
        ("smote",SMOTE()),
        ("model",RandomForestClassifier(n_estimators=100,max_depth=5,random_state=42,verbose=1))
    ])

    models = {"xgb":xgb,"RF":rf}

    #7. model training
    logger.info("Models Training paralelly...")
    trainer = Trainer(models,X_train,y_train)
    trained_models = trainer.train_models_parallel()
    logger.info("Models Training finished...")

    #8. model evaluation
    metrics_result = {}
    for name,model in trained_models.items():

            #Evaluate model
            metrics = model_evaluate(model,X_train,X_test,y_train,y_test,model_name=name)
            metrics_result[name] = metrics

            #model serialization (save locally)
            model_path = Path(MODELS_ARTIFACTS) / f"{name}.pkl"
            logger.info(f"saving {name} in {model_path}...")
            joblib.dump(model, model_path)

            #mlflow
            with mlflow.start_run(run_name=name) as run:
                #log metrics
                logger.info(f"logging metrics to mlflow")
                mlflow.log_metric("train_data_score",metrics["train_data_score"])
                mlflow.log_metric("test_data_score",metrics["test_data_score"])
                mlflow.log_metric("accuracy",metrics["accuracy"])
                mlflow.log_metric("precision",metrics["precision"])
                mlflow.log_metric("recall",metrics["recall"])
                mlflow.log_metric("f1",metrics["f1"])
                mlflow.log_dict({"confusion_matrix": metrics["confusion_matrix"]}, "confusion_matrix.json")

                #log model
                logger.info(f"logging model: {name} to mlflow")
                mlflow.sklearn.log_model(model,"model")

    #Find best model through mlflow
    logger.info("Finding best model through mlflow...")
    client = MlflowClient()
    experiment = client.get_experiment_by_name("fraud_detection_system")
    best_run = client.search_runs(
         experiment_ids= [experiment.experiment_id],
         order_by= ["metrics.f1 DESC"],
         max_results=1
    )[0]

    best_run_id = best_run.info.run_id
    best_metric = best_run.data.metrics["f1"]
    best_model_name = best_run.data.tags.get("mlflow.runName","Unknown model")
    logger.info(f"best run id: {best_run_id}")
    logger.info(f"best metric: {best_metric}")
    logger.info(f"best model name: {best_model_name}")


    #9. Find and log best model
    # logger.info(f"Finding best model...")
    # best_model_name = max(metrics_result,key = lambda x: metrics_result[x]['f1'])
    
    best_model = trained_models[best_model_name]

    logger.info(f"Best model {best_model_name}.. saving in artifacts/best_model...")
    best_model_path = BEST_MODEL_DIR / "model.pkl"
    joblib.dump(best_model, str(best_model_path))
    logger.info(f"Best model saved locally to {best_model_path}")


    #register best model
    logger.info(f"Registering best model: {best_model_name} to mlflow")

    registry_name = "fraud_detection_model"
    model_uri = f"runs:/{best_run_id}/model"
    registered_model = mlflow.register_model(model_uri=model_uri,name=registry_name)
    
    #move best model to stage
    logger.info(f"Moving best model: {best_model_name} to Production")
    client.set_registered_model_alias(
         name=registry_name,
         alias="production",
         version=registered_model.version
    )

    logger.info(f"Model registered! Version {registered_model.version} is now aliased as '@production'.")

    logger.info("model pipeline finished successfully...")
    return metrics_result


if __name__=="__main__":
    pipeline()