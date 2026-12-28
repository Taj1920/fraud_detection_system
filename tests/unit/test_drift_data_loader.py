from fraud_detection.monitoring.data_loader import DriftDataLoader
from fraud_detection.monitoring.drift_detector import DataDriftDetector
from fraud_detection.utils.settings import settings

def main():
    # Load reference and production data
    loader = DriftDataLoader()

    reference_data, current_data = loader.load_datasets(
        n_samples=1000
    )

    # Generate drift report
    detector = DataDriftDetector(
        report_dir=settings.ROOT / "reports" / "data_drift"
    )

    report_path = detector.generate_report(
        reference_data=reference_data,
        current_data=current_data,
    )

    drift_metrics = detector.extract_drift_metrics()

    print(f"\nDrift report generated: {report_path}")
    print(f"\nDrift metrics : {drift_metrics}")


if __name__ == "__main__":
    main()
