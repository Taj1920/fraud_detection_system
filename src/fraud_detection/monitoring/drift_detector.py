import pandas as pd
import json
from pathlib import Path
from fraud_detection.utils.logger import get_logger
from evidently import Report
from evidently.presets import DataDriftPreset


#logger
logger = get_logger(__name__)

class DataDriftDetector:
    """Compare reference and production feature distributions."""

    def __init__(self,report_dir:Path):
        logger.info("Initializing Data Drift Detector...")

        self.report_dir = Path(report_dir)
        self.report_dir.mkdir(exist_ok=True,parents=True)

        self.report = None

    def validate_data(self,reference_data:pd.DataFrame,
                      current_data:pd.DataFrame)->None:
        
        if reference_data.empty:
            raise ValueError("Reference dataset is empty")

        if current_data.empty:
                    raise ValueError("Current dataset is empty")

        if list(reference_data.columns) != list(current_data.columns):
            raise ValueError(
                "Reference and current datasets must have "
                "identical columns in the same order."
            )
        
        if reference_data.isnull().all().any():
            raise ValueError(
                "Reference dataset contains entirely null columns."
            )

        if current_data.isnull().all().any():
            raise ValueError(
                "Current dataset contains entirely null columns."
            )

    def generate_report(self,reference_data:pd.DataFrame,
                        current_data:pd.DataFrame)->Path:
         
         logger.info("Starting data drift detection..")

         self.validate_data(reference_data,current_data)

         report = Report(
              metrics= [
                   DataDriftPreset()
              ]
         )

    
         result = report.run(
              current_data=current_data,
              reference_data=reference_data
         )

         report_path = self.report_dir / "data_drift_report.html"

         result.save_html(str(report_path))

         metrics_path = self.report_dir / "data_drift_metrics.json"

         result.save_json(str(metrics_path))

         self.report = result

         logger.info("Data drift report generated: %s", report_path)
         logger.info("Data drift metrics generated: %s", metrics_path)

         return report_path

    def extract_drift_metrics(self)->dict:        
        if self.report is None:
            raise ValueError(
                "Generate the drift report before extracting metrics."
            )

        report_data = self.report.dict()

        drift_metrics = {
            "dataset_drift": False,
            "drifted_features": 0,
            "total_features": 0,
            "drift_share": 0.0,
            "feature_drift": {}
        }

        for metric in report_data["metrics"]:

            metric_name = metric["metric_name"]
            config = metric["config"]
            value = metric["value"]

            # Overall drift metric
            if "DriftedColumnsCount" in metric_name:

                drift_metrics["drifted_features"] = int(value["count"])
                drift_metrics["drift_share"] = value["share"]

                drift_share_threshold = config["drift_share"]

                drift_metrics["dataset_drift"] = (
                    value["share"] >= drift_share_threshold
                )

            # Individual feature drift
            elif "ValueDrift" in metric_name:

                column = config["column"]
                threshold = config["threshold"]

                drift_metrics["feature_drift"][column] = {
                    "p_value": value,
                    "threshold": threshold,
                    "drift_detected": value < threshold
                }

        drift_metrics["total_features"] = len(
            drift_metrics["feature_drift"]
        )

        return drift_metrics

                
            

if __name__=="__main__":
    from  fraud_detection.utils.settings import settings
    detector = DataDriftDetector(settings.ROOT/"reports"/"data_drift")
    detector.extract_drift_metrics()