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
from fraud_detection.utils.logger import get_logger
from fraud_detection.utils.settings import settings
from fraud_detection.utils.mlflow_manager import MLflowManager
from fraud_detection.configs.model_configs import XGBOOST_CONFIGS
from fraud_detection.models.threshold_optimizer import ThresholdOptimizer
from fraud_detection.models.model_selector import ModelSelector
from fraud_detection.pipelines.evaluation_pipeline import EvaluationPipeline
#logger
logger = get_logger(__name__)


class TrainingPipeline:

    def __init__(self):
        logger.info("Initializing model training pipeline...")
        self.data_path = settings.ROOT / "data" / "raw" / "FraudTrain.csv"
        self.ingestion = DataIngestion(self.data_path)
        self.model_evaluator = ModelEvaluator()
        self.threshold_optimizer = ThresholdOptimizer(
                                            min_recall=0.85,
                                            fp_cost=500,
                                            fn_cost=5000
                                        )
        self.feature_engineering = FeatureEngineering()
        self.mlflow_manager = MLflowManager(experiment_name=settings.mlflow_experiment_name)
        self.model_selector = ModelSelector()

        self.cutoff_date = pd.Timestamp("2020-01-01")

        self.model_configs = XGBOOST_CONFIGS

        logger.info("Training pipeline initialized")

    def build_xgb_pipeline(self,
                           numerical_features:list[str],
                           categorical_features:list[str],
                           scale_pos_weight:float,
                           model_config:dict) -> Pipeline:
        #preprocessing pipeline
        preprocessor = ColumnTransformer([
            ("num","passthrough",numerical_features),
            ("cat",OneHotEncoder(handle_unknown="ignore",
                                     sparse_output=True),categorical_features)
        ],remainder="drop")

        #XGB pipeline
        
        model_params = {
        **model_config,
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

            #7. calculate class imbalance weight
            negative_count = (y_train==0).sum()
            positive_count = (y_train==1).sum()

            if positive_count==0:
                raise ValueError("Training data contains no fraud samples.")

            scale_pos_weight = negative_count / positive_count

            logger.info("Scale pos weight: %s", scale_pos_weight)

            #8. feature group
            numerical_features = X_train.select_dtypes(include="number").columns
            categorical_features = X_train.select_dtypes(include="str").columns

            #9. Execute experiments
            experiment_results = []
            
            for experiment_name,model_config in self.model_configs.items():

                logger.info(f"Starting experiment: {experiment_name}")

                try:
                    #start independent model flow run
                    run  = self.mlflow_manager.start_run(run_name=experiment_name)

                    #build model pipeline
                    model_pipeline = self.build_xgb_pipeline(numerical_features=numerical_features,
                                            categorical_features=categorical_features,
                                            scale_pos_weight=scale_pos_weight,
                                            model_config=model_config)

                    # Log parameters
                    self.mlflow_manager.log_params({
                        **model_config,
                        "scale_pos_weight": scale_pos_weight,
                        "objective": "binary:logistic",
                        "eval_metric": "aucpr",
                        "tree_method": "hist",
                        "n_jobs": 4,
                        "random_state": 42
                    })

                    #train model
                    trainer = Trainer(model=model_pipeline)
                    trained_model = trainer.train_model(X_train=X_train,
                                        y_train=y_train)

                    #Evaluate model

                    # Generate validation probabilities
                    y_val_proba = trained_model.predict_proba(X_val)[:, 1]

                    # Optimize threshold
                    best_threshold_result = self.threshold_optimizer.optimize(
                        y_true=y_val,
                        y_proba=y_val_proba
                    )

                    best_threshold = best_threshold_result["threshold"]

                    # Evaluate model using optimized threshold
                    metrics = self.model_evaluator.model_evaluate(
                        model=trained_model,
                        X_val=X_val,
                        y_val=y_val,
                        threshold=best_threshold,
                        model_name=experiment_name
                    )

                    #log optimized threshold
                    self.mlflow_manager.log_params({
                        "optimized_threshold": best_threshold,
                        "minimum_recall_constraint": 0.85   
                    })

                    #log metrics to mlflow
                    self.mlflow_manager.log_metrics(metrics=metrics)
                    
                    #log model artifact to mlflow
                    model_uri = self.mlflow_manager.log_model(model=trained_model)

                    experiment_results.append({
                        "experiment_name":experiment_name,
                        "run_id":run.info.run_id,
                        "model_uri":model_uri,
                        "threshold":best_threshold,
                        "metrics":metrics
                    })

                    logger.info(f"Experiment completed: {experiment_name}")

                finally:
                    self.mlflow_manager.end_run()

            logger.info("All experiments completed successfully.")


            #---select best model---
            # 1. Select the best candidate using validation metrics.
            best_model = self.model_selector.select_best_model(
                experiment_results=experiment_results
            )

            # 2. Retrieve the current champion.
            champion_version = self.mlflow_manager.get_champion_version()

            # 3. Compare candidate against champion using the same validation data.
            if champion_version is not None:

                champion_model = self.mlflow_manager.load_champion_model()
                champion_threshold = self.mlflow_manager.load_champion_threshold()

                champion_metrics = self.model_evaluator.model_evaluate(
                    model=champion_model,
                    X_val=X_val,
                    y_val=y_val,
                    threshold=champion_threshold,
                    model_name="current_champion"
                )

                candidate_cost = best_model["metrics"]["business_cost"]
                champion_cost = champion_metrics["business_cost"]

                candidate_ap = best_model["metrics"]["avg_precision"]
                champion_ap = champion_metrics["avg_precision"]

                candidate_is_better = (
                    candidate_cost < champion_cost
                    or (
                        candidate_cost == champion_cost
                        and candidate_ap > champion_ap
                    )
                )

                if not candidate_is_better:
                    logger.info(
                        "Candidate not promoted. Current champion remains unchanged."
                    )

                    return {
                        **best_model,
                        "promotion_status": "not_promoted",
                        "champion_validation_metrics": champion_metrics
                    }

            # 4. Register the accepted candidate.
            model_version = self.mlflow_manager.register_model(
                model_uri=best_model["model_uri"]
            )

            logger.info(
                "Registered candidate: %s",
                best_model["experiment_name"]
            )

            # 5. Evaluate on the final test dataset.
            evaluation_pipeline = EvaluationPipeline(
                best_model=best_model,
                model_version=str(model_version.version)
            )

            final_metrics = evaluation_pipeline.run_pipeline()

            # 6. Promote the candidate.
            self.mlflow_manager.set_champion_alias(
                model_version=str(model_version.version)
            )

            logger.info("Candidate promoted as champion.")
            logger.info("Final test metrics: %s", final_metrics)

            return {
                **best_model,
                "promotion_status": "promoted",
                "model_version": str(model_version.version),
                "final_test_metrics": final_metrics
            }

        except Exception:
            logger.exception("Training Pipeline Failed.")
            raise
