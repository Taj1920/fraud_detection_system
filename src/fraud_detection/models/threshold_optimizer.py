import numpy as np
from sklearn.metrics import confusion_matrix

from fraud_detection.utils.logger import get_logger

logger = get_logger(__name__)


class ThresholdOptimizer:

    def __init__(
        self,
        min_recall: float = 0.90,
        fp_cost: int = 500,
        fn_cost: int = 5000
    ):
        self.min_recall = min_recall
        self.fp_cost = fp_cost
        self.fn_cost = fn_cost

    def optimize(self, y_true, y_proba):

        logger.info("Threshold optimization started...")

        thresholds = np.arange(0.01, 1.00, 0.01)

        results = []

        for threshold in thresholds:

            y_pred = (y_proba >= threshold).astype(int)

            tn, fp, fn, tp = confusion_matrix(
                y_true,
                y_pred,
                labels=[0, 1]
            ).ravel()

            recall = tp / (tp + fn) if (tp + fn) > 0 else 0

            precision = tp / (tp + fp) if (tp + fp) > 0 else 0

            business_cost = (
                fp * self.fp_cost +
                fn * self.fn_cost
            )

            if recall >= self.min_recall:

                results.append({
                    "threshold": float(threshold),
                    "precision": float(precision),
                    "recall": float(recall),
                    "true_positives": int(tp),
                    "true_negatives": int(tn),
                    "false_positives": int(fp),
                    "false_negatives": int(fn),
                    "business_cost": int(business_cost)
                })

        if not results:
            raise ValueError(
                "No threshold satisfies the minimum recall constraint."
            )

        best_result = min(
            results,
            key=lambda result: result["business_cost"]
        )

        logger.info("Threshold optimization completed.")
        logger.info("Best threshold result: %s", best_result)

        return best_result
