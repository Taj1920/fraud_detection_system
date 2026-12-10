
import numpy as np
import pytest

from fraud_detection.models.evaluate import ModelEvaluator


class MockModel:

    def predict_proba(self, X):
        probabilities = np.array([
            [0.90, 0.10],
            [0.20, 0.80],
            [0.30, 0.70],
            [0.95, 0.05],
        ])

        return probabilities


@pytest.fixture
def evaluation_data():
    X_val = np.array([[1], [2], [3], [4]])
    y_val = np.array([0, 1, 1, 0])

    return X_val, y_val


def test_model_evaluate_success(evaluation_data):

    X_val, y_val = evaluation_data

    model = MockModel()

    metrics = ModelEvaluator.model_evaluate(
        model=model,
        X_val=X_val,
        y_val=y_val,
        threshold=0.5,
        model_name="xgboost"
    )

    assert metrics["model_name"] == "xgboost"
    assert metrics["threshold"] == 0.5
    assert "confusion_matrix" in metrics
    assert "accuracy" in metrics
    assert "precision" in metrics
    assert "recall" in metrics
    assert "f1" in metrics
    assert "avg_precision" in metrics
    assert "roc_auc_score" in metrics


def test_model_evaluate_confusion_matrix(evaluation_data):

    X_val, y_val = evaluation_data

    metrics = ModelEvaluator.model_evaluate(
        model=MockModel(),
        X_val=X_val,
        y_val=y_val,
        threshold=0.5
    )

    # Predictions: [0, 1, 1, 0]
    assert metrics["confusion_matrix"] == [
        [2, 0],
        [0, 2]
    ]


def test_model_evaluate_custom_threshold(evaluation_data):

    X_val, y_val = evaluation_data

    metrics = ModelEvaluator.model_evaluate(
        model=MockModel(),
        X_val=X_val,
        y_val=y_val,
        threshold=0.75
    )

    # Predictions: [0, 1, 0, 0]
    assert metrics["confusion_matrix"] == [
        [2, 0],
        [1, 1]
    ]


def test_model_evaluate_invalid_model(evaluation_data):

    X_val, y_val = evaluation_data

    with pytest.raises(AttributeError):

        ModelEvaluator.model_evaluate(
            model=object(),
            X_val=X_val,
            y_val=y_val
        )
