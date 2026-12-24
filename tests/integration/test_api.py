
import pytest
import pandas as pd

from unittest.mock import MagicMock
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.api.routes import get_inference_pipeline


# Sample valid transaction
VALID_PAYLOAD = {
    "trans_date_trans_time": "2020-06-21 12:30:45",
    "cc_num": 4539861275632145,
    "merchant": "fraud_Rodriguez Group",
    "category": "grocery_pos",
    "amt": 125.75,
    "first": "John",
    "last": "Smith",
    "gender": "M",
    "street": "123 Main St",
    "city": "New York",
    "state": "NY",
    "zip": 10001,
    "lat": 40.7506,
    "long": -73.9972,
    "city_pop": 8419000,
    "job": "Software engineer",
    "dob": "1988-05-14",
    "trans_num": "a1b2c3d4e5f678901234567890abcdef",
    "unix_time": 1592742645,
    "merch_lat": 40.7128,
    "merch_long": -74.0060
}


@pytest.fixture
def mock_pipeline():

    pipeline = MagicMock()

    pipeline.predict.return_value = pd.DataFrame({
        "fraud_probability": [0.95],
        "prediction": ["Fraud"]
    })

    return pipeline


@pytest.fixture
def client(mock_pipeline):

    app.dependency_overrides[get_inference_pipeline] = (
        lambda: mock_pipeline
    )

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


# Test 1: Successful prediction
def test_predict_success(client):

    response = client.post(
        "/predict",
        json=VALID_PAYLOAD
    )

    assert response.status_code == 200

    assert response.json() == {
        "fraud_probability": 0.95,
        "prediction": "Fraud"
    }


# Test 2: Invalid transaction input
def test_predict_invalid_input(client):

    invalid_payload = VALID_PAYLOAD.copy()
    invalid_payload["amt"] = "invalid_amount"

    response = client.post(
        "/predict",
        json=invalid_payload
    )

    assert response.status_code == 422


# Test 3: Inference pipeline failure
def test_predict_inference_failure(client, mock_pipeline):

    mock_pipeline.predict.side_effect = Exception(
        "Model inference failed"
    )

    response = client.post(
        "/predict",
        json=VALID_PAYLOAD
    )

    assert response.status_code == 500

    assert response.json() == {
        "detail": "An error occured during prediction"
    }
