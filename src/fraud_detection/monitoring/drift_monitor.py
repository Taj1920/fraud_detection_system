from fraud_detection.utils.logger import get_logger

#logger
logger = get_logger(__name__)


class DriftMonitor:

    def __init__(self, max_drift_share: float = 0.30):
        self.max_drift_share = max_drift_share

    def evaluate_drift(self, drift_metrics: dict) -> dict:
        """
        Evaluate drift metrics and generate a monitoring decision.
        """

        if not drift_metrics:
            raise ValueError("Drift metrics cannot be empty.")

        drifted_features = drift_metrics["drifted_features"]
        total_features = drift_metrics["total_features"]
        drift_share = drift_metrics["drift_share"]
        dataset_drift = drift_metrics["dataset_drift"]

        if total_features <= 0:
            raise ValueError("No features available for drift evaluation.")

        if not 0 <= drift_share <= 1:
            raise ValueError("Drift share must be between 0 and 1.")

        if not 0 <= drifted_features <= total_features:
            raise ValueError("Invalid drifted feature count.")

        drifted_feature_names = [
            feature
            for feature, details in drift_metrics["feature_drift"].items()
            if details["drift_detected"]
        ]

        if dataset_drift or drift_share >= self.max_drift_share:
            status = "ALERT"
            message = "Significant data drift detected."

        elif drifted_features > 0:
            status = "WARNING"
            message = "Some individual features have drifted."

        else:
            status = "STABLE"
            message = "No significant data drift detected."

        decision = {
            "status": status,
            "message": message,
            "dataset_drift": dataset_drift,
            "drifted_features": drifted_features,
            "total_features": total_features,
            "drift_share": drift_share,
            "drifted_feature_names": drifted_feature_names,
        }

        logger.info(
            "Drift monitoring decision: %s | Drift share: %.2f%%",
            status,
            drift_share * 100,
        )

        return decision
