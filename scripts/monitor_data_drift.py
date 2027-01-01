import os
import mlflow
from fraud_detection.monitoring.data_loader import DriftDataLoader
from fraud_detection.monitoring.drift_detector import DataDriftDetector
from fraud_detection.monitoring.drift_monitor import DriftMonitor
from fraud_detection.utils.mlflow_manager import MLflowManager


def main():

    mlflow_manager = MLflowManager()

    try:
        mlflow_manager.start_run(
            run_name="data-drift-monitoring"
        )

        # 1. Load datasets
        loader = DriftDataLoader()
        reference_data, current_data = loader.load_datasets(
            n_samples=1000
        )

        # 2. Generate drift report
        detector = DataDriftDetector("reports/data_drift")
        detector.generate_report(
            reference_data=reference_data,
            current_data=current_data
        )

        # 3. Extract drift metrics
        drift_metrics = detector.extract_drift_metrics()

        # 4. Evaluate drift
        monitor = DriftMonitor()
        decision = monitor.evaluate_drift(drift_metrics)

        # 4.1 Send retraining decision to GitHub Actions
        github_output = os.getenv("GITHUB_OUTPUT")

        if github_output:
            should_retrain = decision["status"] == "ALERT"

            with open(github_output, "a", encoding="utf-8") as file:
                file.write(
                    f"should_retrain={str(should_retrain).lower()}\n"
                )
        # 5. Log numeric metrics
        mlflow_manager.log_metrics({
            "drift_share": drift_metrics["drift_share"],
            "drifted_features": drift_metrics["drifted_features"],
            "total_features": drift_metrics["total_features"],
        })

        # 6. Log monitoring status as tags
        mlflow.set_tags({
            "monitoring_status": decision["status"],
            "dataset_drift": str(decision["dataset_drift"]),
            "drifted_feature_names": ",".join(
                decision["drifted_feature_names"]
            )
        })

        # 7. Upload reports
        mlflow_manager.log_artifacts([
            "reports/data_drift/data_drift_report.html",
            "reports/data_drift/data_drift_metrics.json",
        ])

        print("\nMLflow drift monitoring completed.")
        print(decision)

    finally:
        mlflow_manager.end_run()


if __name__ == "__main__":
    main()
