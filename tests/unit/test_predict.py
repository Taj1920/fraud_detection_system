import numpy as np
import pandas as pd
import pytest

from fraud_detection.models.predict import Predictor


class MockModel:

    def predict_proba(self, X):
        return np.array([
            [0.90, 0.10],
            [0.20, 0.80],
            [0.30, 0.70],
            [0.95, 0.05]
        ])


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "amt": [100, 500, 200, 50]
    })


def test_predict_success(sample_data):

    predictor = Predictor(model=MockModel())

    results = predictor.predict(sample_data)

    assert isinstance(results, pd.DataFrame)
    assert len(results) == 4
    assert "prediction" in results.columns
    assert "fraud_probability" in results.columns


def test_predict_threshold(sample_data):

    predictor = Predictor(
        model=MockModel(),
        threshold=0.76
    )

    results = predictor.predict(sample_data)

    assert results["prediction"].tolist() == [0, 1, 0, 0]


def test_predict_probability(sample_data):

    predictor = Predictor(model=MockModel())

    results = predictor.predict(sample_data)

    expected = [0.10, 0.80, 0.70, 0.05]

    assert np.allclose(
        results["fraud_probability"].tolist(),
        expected
    )


def test_predict_invalid_threshold():

    with pytest.raises(ValueError):

        Predictor(
            model=MockModel(),
            threshold=1.5
        )


def test_predict_uses_result_default_index(sample_data):

    sample_data.index = [10, 20, 30, 40]

    predictor = Predictor(model=MockModel())

    results = predictor.predict(sample_data)

    assert results.index.tolist() == [0, 1, 2, 3]


def test_predict_invalid_model(sample_data):

    predictor = Predictor(model=object())

    with pytest.raises(AttributeError):
        predictor.predict(sample_data)
