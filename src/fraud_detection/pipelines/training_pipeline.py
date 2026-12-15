import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from xgboost import XGBClassifier

from fraud_detection.data.ingestion import DataIngestion
from fraud_detection.data.validation import DataValidator
from fraud_detection.features.build_features import FeatureEngineering
from fraud_detection.models.train import Trainer
from fraud_detection.models.evaluate import ModelEvaluator
from fraud_detection.models.artifacts import ModelArtifactManager
from fraud_detection.utils.logger import get_logger
from fraud_detection.utils.settings import settings
from fraud_detection.utils.mlflow_manager import MLflowManager

#logger
logger = get_logger(__name__)


class TrainingPipeline:

    def __init__(self):
        logger.info("Initializing model training pipeline...")
        self.data_path = settings.ROOT / "data" / "raw" / "FraudTrain.csv"
        self.ingestion = DataIngestion(self.data_path)
        self.model_evaluator = ModelEvaluator()
        self.feature_engineering = FeatureEngineering()
        self.artifact_manager = ModelArtifactManager()
        self.mlflow_manager = MLflowManager()

        self.cutoff_date = pd.Timestamp("2020-01-01")
        self.threshold = 0.76
        logger.info("Training pipeline initialized")

    def build_xgb_pipeline(self,
                           numerical_features:list[str],
                           categorical_features:list[str],
                           scale_pos_weight:float) -> Pipeline:
        #preprocessing pipeline
        preprocessor = ColumnTransformer([
            ("num","passthrough",numerical_features),
            ("cat",OneHotEncoder(handle_unknown="ignore",
                                     sparse_output=True),categorical_features)
        ],remainder="drop")

        #XGB pipeline
        
        model_params = {
            "n_estimators": 300,
            "max_depth": 6,
            "learning_rate": 0.1,
            "subsample": 0.8,
            "colsample_bytree": 0.8,
            "scale_pos_weight": scale_pos_weight,
            "objective": "binary:logistic",
            "eval_metric": "aucpr",
            "tree_method": "hist",
            "n_jobs": 4,
            "random_state": 42
        }
            
        model = XGBClassifier(
               **model_params
            )
        
        pipeline = Pipeline([
            ("preprocessor", preprocessor),
            ("model", model)
        ])

        #log params to mlflow
        self.mlflow_manager.log_params(model_params)

        return pipeline
    
    def run_pipeline(self):

        try:
            #1. Data Ingestion
            train_raw = self.ingestion.load_data()

            #2. Data validation
            validator = DataValidator(train_raw)
            validator.validate()

            #3. Feature engineering
            engineered_df = self.feature_engineering.engineer_features(train_raw)

            #4. Temporal train-validation split
            transaction_dates = pd.to_datetime(engineered_df["trans_date_trans_time"])

            train_mask = transaction_dates<self.cutoff_date
            val_mask = transaction_dates>=self.cutoff_date

            #5. separate target
            target = "is_fraud"
            y = engineered_df[target].copy()

            #6. extract model features
            processed_df = self.feature_engineering.extract_features(engineered_df)

            X = processed_df.drop(target,axis=1)

            X_train = X.loc[train_mask].copy()
            y_train = y.loc[train_mask].copy()

            X_val = X.loc[val_mask].copy()
            y_val = y.loc[val_mask].copy()

            logger.info("Training shape: %s", X_train.shape)
            logger.info("Validation shape: %s", X_val.shape)

            #calculate class imbalance weight
            negative_count = (y_train==0).sum()
            positive_count = (y_train==1).sum()

            if positive_count==0:
                raise ValueError("Training data contains no fraud samples.")

            scale_pos_weight = negative_count / positive_count

            logger.info("Scale pos weight: %s", scale_pos_weight)

            #feature group
            numerical_features = X_train.select_dtypes(include="number").columns
            categorical_features = X_train.select_dtypes(include="str").columns

            #start mlflow
            self.mlflow_manager.start_run()

            #build model pipeline
            model_pipeline = self.build_xgb_pipeline(numerical_features=numerical_features,
                                    categorical_features=categorical_features,
                                    scale_pos_weight=scale_pos_weight)

            #train model
            trainer = Trainer(model=model_pipeline)
            trained_model = trainer.train_model(X_train=X_train,
                                y_train=y_train)

            #Evaluate model
            metrics = self.model_evaluator.model_evaluate(model=trained_model,
                                                        X_val=X_val,
                                                        y_val=y_val,
                                                        threshold=self.threshold,
                                                        model_name="xgboost")

            #save model artifacts
            self.artifact_manager.save_model(trained_model)
            self.artifact_manager.save_threshold(self.threshold)
            self.artifact_manager.save_metrics(metrics)

            #log metrics to mlflow
            self.mlflow_manager.log_metrics(metrics=metrics)

            #log model artifact to mlflow
            model_uri = self.mlflow_manager.log_model(model=trained_model)
            #register model to mlflow
            self.mlflow_manager.register_model(model_uri=model_uri)
            logger.info("Training pipeline completed.")

            return trained_model,metrics
        
        except Exception:
            logger.exception("Training Pipeline Failed.")
            raise

        finally:
            self.mlflow_manager.end_run()

