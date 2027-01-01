import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.api import routes

@pytest.fixture
def client():
    test_client = TestClient(app, raise_server_exceptions=False)
    yield test_client
    test_client.close()


# Sample transaction returned by database
SAMPLE_TRANSACTION = {
    "id": 1,
    "category": "grocery_pos",
    "amt": 125.75,
    "gender": "M",
    "state": "NY",
    "city_pop": 8419000,
    "age": 32,
    "hour": 12,
    "day": 21,
    "distance": 5.2,
    "trans_num": "test_transaction_123",
    "prediction": "Fraud",
    "fraud_probability": 0.95,
    "created_at": "2020-06-21T12:30:45"
}


# ---------------- Transactions ----------------

def test_get_all_transactions(client, monkeypatch):

    monkeypatch.setattr(
        routes.crud,
        "get_all_transactions",
        lambda: [SAMPLE_TRANSACTION]
    )

    response = client.get("/transactions")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_all_transactions_empty(client, monkeypatch):

    monkeypatch.setattr(
        routes.crud,
        "get_all_transactions",
        lambda: []
    )

    response = client.get("/transactions")

    assert response.status_code == 200
    assert response.json() == []


def test_get_all_transactions_failure(client, monkeypatch):

    def mock_failure():
        raise Exception("Database unavailable")

    monkeypatch.setattr(
        routes.crud,
        "get_all_transactions",
        mock_failure
    )

    response = client.get("/transactions")

    assert response.status_code == 500
    assert response.json()["detail"] == "Database connection error"


def test_get_recent_transactions(client, monkeypatch):

    monkeypatch.setattr(
        routes.crud,
        "get_recent_transactions",
        lambda n: [SAMPLE_TRANSACTION]
    )

    response = client.get("/transactions/recent_transactions?n_samples=5")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_recent_transactions_invalid_count(client):

    response = client.get("/transactions/recent_transactions?n_samples=0")

    assert response.status_code == 400
    assert response.json()["detail"] == "n_samples must be greater than zero"


def test_get_recent_transactions_failure(client, monkeypatch):

    def mock_failure(n):
        raise Exception("Database unavailable")

    monkeypatch.setattr(
        routes.crud,
        "get_recent_transactions",
        mock_failure
    )

    response = client.get("/transactions/recent_transactions")

    assert response.status_code == 500
    assert response.json()["detail"] == "Failed to fetch sample data"


# ---------------- Fraud / Non-fraud transactions ----------------

def test_get_fraud_transactions(client, monkeypatch):

    monkeypatch.setattr(
        routes.crud,
        "get_fraud_transactions",
        lambda: [SAMPLE_TRANSACTION]
    )

    response = client.get("/transactions/fraud")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_fraud_transactions_failure(client, monkeypatch):

    def mock_failure():
        raise Exception("Database unavailable")

    monkeypatch.setattr(
        routes.crud,
        "get_fraud_transactions",
        mock_failure
    )

    response = client.get("/transactions/fraud")

    assert response.status_code == 500


def test_get_non_fraud_transactions(client, monkeypatch):

    monkeypatch.setattr(
        routes.crud,
        "get_non_fraud_transactions",
        lambda: []
    )

    response = client.get("/transactions/not_fraud")

    assert response.status_code == 200
    assert response.json() == []


def test_get_non_fraud_transactions_failure(client, monkeypatch):

    def mock_failure():
        raise Exception("Database unavailable")

    monkeypatch.setattr(
        routes.crud,
        "get_non_fraud_transactions",
        mock_failure
    )

    response = client.get("/transactions/not_fraud")

    assert response.status_code == 500


# ---------------- Specific transaction ----------------

def test_get_specific_transaction(client, monkeypatch):

    monkeypatch.setattr(
        routes.crud,
        "get_transaction",
        lambda trans_num: SAMPLE_TRANSACTION
    )

    response = client.get("/transactions/test_transaction_123")

    assert response.status_code == 200
    assert response.json()["trans_num"] == "test_transaction_123"


def test_get_specific_transaction_not_found(client, monkeypatch):

    monkeypatch.setattr(
        routes.crud,
        "get_transaction",
        lambda trans_num: None
    )

    response = client.get("/transactions/unknown_transaction")

    assert response.status_code == 404


def test_get_specific_transaction_failure(client, monkeypatch):

    def mock_failure(trans_num):
        raise Exception("Database unavailable")

    monkeypatch.setattr(
        routes.crud,
        "get_transaction",
        mock_failure
    )

    response = client.get("/transactions/test_transaction_123")

    assert response.status_code == 500


# ---------------- Analytics: Summary ----------------

def test_get_summary(client, monkeypatch):

    monkeypatch.setattr(
        routes.crud,
        "current_transactions",
        lambda days: {
            "total_transactions": 100,
            "total_amount": 50000,
            "fraud_transactions": 10
        }
    )

    monkeypatch.setattr(
        routes.crud,
        "prev_transactions",
        lambda days: {
            "total_transactions": 80,
            "total_amount": 40000,
            "fraud_transactions": 5
        }
    )

    response = client.get("/analytics/summary?days=7")

    assert response.status_code == 200

    data = response.json()

    assert data["time_range"] == "7 days"
    assert data["total_transactions"]["value"] == 100
    assert data["total_transactions"]["change"] == 25.0
    assert data["fraud_transactions"]["value"] == 10
    assert data["fraud_rate"]["value"] == 10.0
    assert data["total_amount"]["value"] == 50000.0


def test_get_summary_zero_previous_values(client, monkeypatch):

    monkeypatch.setattr(
        routes.crud,
        "current_transactions",
        lambda days: {
            "total_transactions": 0,
            "total_amount": 0,
            "fraud_transactions": 0
        }
    )

    monkeypatch.setattr(
        routes.crud,
        "prev_transactions",
        lambda days: {
            "total_transactions": 0,
            "total_amount": 0,
            "fraud_transactions": 0
        }
    )

    response = client.get("/analytics/summary")

    assert response.status_code == 200

    data = response.json()

    assert data["total_transactions"]["change"] == 0
    assert data["fraud_transactions"]["change"] == 0
    assert data["fraud_rate"]["value"] == 0
    assert data["total_amount"]["change"] == 0


def test_get_summary_failure(client, monkeypatch):

    def mock_failure(days):
        raise Exception("Database unavailable")

    monkeypatch.setattr(
        routes.crud,
        "current_transactions",
        mock_failure
    )

    response = client.get("/analytics/summary")

    assert response.status_code == 500

    assert response.json()["detail"] == "Failed to generate summary"


# ---------------- Analytics: Month-wise trends ----------------

def test_get_month_trends(client, monkeypatch):

    transactions = [
        {
            "created_at": "2026-12-01T10:00:00",
            "prediction": 1
        },
        {
            "created_at": "2026-12-02T12:00:00",
            "prediction": 1
        }
    ]

    monkeypatch.setattr(
        routes.crud,
        "get_fraud_transactions",
        lambda: transactions
    )

    response = client.get("/analytics/month-wise-trends")

    assert response.status_code == 200
    assert response.json() == {"December 01": 1, "December 02": 1}


def test_get_month_trends_empty(client, monkeypatch):

    monkeypatch.setattr(
        routes.crud,
        "get_fraud_transactions",
        lambda: []
    )

    response = client.get("/analytics/month-wise-trends")

    assert response.status_code == 200
    assert response.json() == {}


# ---------------- Analytics: State-wise trends ----------------

def test_get_state_trends(client, monkeypatch):

    transactions = [
        {"state": "NY", "prediction": 1},
        {"state": "NY", "prediction": 1},
        {"state": "CA", "prediction": 1}
    ]

    monkeypatch.setattr(
        routes.crud,
        "get_fraud_transactions",
        lambda: transactions
    )

    response = client.get("/analytics/state-wise")

    assert response.status_code == 200
    assert response.json() == {"CA": 1, "NY": 2}


def test_get_state_trends_empty(client, monkeypatch):

    monkeypatch.setattr(
        routes.crud,
        "get_fraud_transactions",
        lambda: []
    )

    response = client.get("/analytics/state-wise")

    assert response.status_code == 200
    assert response.json() == {}


# ---------------- Analytics: Category-wise fraud ----------------

def test_get_category_frauds(client, monkeypatch):

    transactions = [
        {"category": "grocery_pos", "prediction": 1},
        {"category": "grocery_pos", "prediction": 1},
        {"category": "shopping_net", "prediction": 1}
    ]

    monkeypatch.setattr(
        routes.crud,
        "get_fraud_transactions",
        lambda: transactions
    )

    response = client.get("/analytics/category-wise-fraud")

    assert response.status_code == 200
    assert response.json() == {
        "grocery_pos": 2,
        "shopping_net": 1
    }


def test_get_category_frauds_empty(client, monkeypatch):

    monkeypatch.setattr(
        routes.crud,
        "get_fraud_transactions",
        lambda: []
    )

    response = client.get("/analytics/category-wise-fraud")

    assert response.status_code == 200
    assert response.json() == {}


# ---------------- Analytics: Hourly transactions ----------------

def test_get_hourly_transactions(client, monkeypatch):

    transactions = [
        {"created_at": "2026-12-01T10:15:00", "amt": 100.0},
        {"created_at": "2026-12-01T10:45:00", "amt": 200.0},
        {"created_at": "2026-12-01T12:30:00", "amt": 150.0}
    ]

    monkeypatch.setattr(
        routes.crud,
        "get_fraud_transactions",
        lambda: transactions
    )

    response = client.get("/analytics/hourly-transaction")

    assert response.status_code == 200
    assert response.json() == {
        "10": 300.0,
        "12": 150.0
    }


def test_get_hourly_transactions_empty(client, monkeypatch):

    monkeypatch.setattr(
        routes.crud,
        "get_fraud_transactions",
        lambda: []
    )

    response = client.get("/analytics/hourly-transaction")

    assert response.status_code == 200
    assert response.json() == {}


from unittest.mock import MagicMock


# ---------------- System Health ----------------

def test_system_health_success(client, monkeypatch):

    mock_connection = MagicMock()
    mock_connection.is_connected.return_value = True

    mock_producer = MagicMock()
    mock_model = MagicMock()

    monkeypatch.setattr(
        routes,
        "get_connection",
        lambda: mock_connection
    )

    monkeypatch.setattr(
        routes,
        "KafkaProducer",
        lambda **kwargs: mock_producer
    )

    monkeypatch.setattr(
        routes.mlflow.sklearn,
        "load_model",
        lambda model_uri: mock_model
    )

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "api": True,
        "database": True,
        "kafka": True,
        "model": True
    }

    mock_producer.close.assert_called_once()


def test_system_health_database_failure(client, monkeypatch):

    monkeypatch.setattr(
        routes,
        "get_connection",
        lambda: (_ for _ in ()).throw(
            Exception("DB unavailable")
        )
    )

    monkeypatch.setattr(
        routes,
        "KafkaProducer",
        lambda **kwargs: MagicMock()
    )

    monkeypatch.setattr(
        routes.mlflow.sklearn,
        "load_model",
        lambda model_uri: MagicMock()
    )

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["database"] is False
    assert response.json()["kafka"] is True
    assert response.json()["model"] is True


def test_system_health_kafka_failure(client, monkeypatch):

    mock_connection = MagicMock()
    mock_connection.is_connected.return_value = True

    monkeypatch.setattr(
        routes,
        "get_connection",
        lambda: mock_connection
    )

    monkeypatch.setattr(
        routes,
        "KafkaProducer",
        lambda **kwargs: (_ for _ in ()).throw(
            Exception("Kafka unavailable")
        )
    )

    monkeypatch.setattr(
        routes.mlflow.sklearn,
        "load_model",
        lambda model_uri: MagicMock()
    )

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["database"] is True
    assert response.json()["kafka"] is False
    assert response.json()["model"] is True


def test_system_health_model_failure(client, monkeypatch):

    mock_connection = MagicMock()
    mock_connection.is_connected.return_value = True

    monkeypatch.setattr(
        routes,
        "get_connection",
        lambda: mock_connection
    )

    monkeypatch.setattr(
        routes,
        "KafkaProducer",
        lambda **kwargs: MagicMock()
    )

    monkeypatch.setattr(
        routes.mlflow.sklearn,
        "load_model",
        lambda model_uri: (_ for _ in ()).throw(
            Exception("Model unavailable")
        )
    )

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["database"] is True
    assert response.json()["kafka"] is True
    assert response.json()["model"] is False


# ---------------- Fraud Alerts ----------------

def test_get_alerts(client, monkeypatch):

    mock_alerts = [
        {
            "trans_num": "transaction_001",
            "fraud_probability": 0.98,
            "risk_level": "High"
        },
        {
            "trans_num": "transaction_002",
            "fraud_probability": 0.75,
            "risk_level": "Medium"
        }
    ]

    monkeypatch.setattr(
        routes.crud,
        "get_alert_transactions",
        lambda: mock_alerts
    )

    response = client.get("/alerts")

    assert response.status_code == 200
    assert response.json() == mock_alerts


def test_get_alerts_empty(client, monkeypatch):

    monkeypatch.setattr(
        routes.crud,
        "get_alert_transactions",
        lambda: []
    )

    response = client.get("/alerts")

    assert response.status_code == 200
    assert response.json() == []
    

def test_get_alerts_failure(client, monkeypatch):

    def mock_failure():
        raise Exception("Database unavailable")

    monkeypatch.setattr(
        routes.crud,
        "get_alert_transactions",
        mock_failure
    )

    response = client.get("/alerts")

    assert response.status_code == 500
    assert response.json()["detail"] == "Failed to fetch alerts"


# ---------------- High-Risk Alerts ----------------

def test_get_high_alerts(client, monkeypatch):

    mock_alerts = [
        {
            "trans_num": "high_001",
            "fraud_probability": 0.99,
            "risk_level": "High"
        }
    ]

    monkeypatch.setattr(
        routes.crud,
        "get_high_alert_transactions",
        lambda: mock_alerts
    )

    response = client.get("/alerts/high")

    assert response.status_code == 200
    assert response.json() == mock_alerts


def test_get_high_alerts_empty(client, monkeypatch):

    monkeypatch.setattr(
        routes.crud,
        "get_high_alert_transactions",
        lambda: []
    )

    response = client.get("/alerts/high")

    assert response.status_code == 200
    assert response.json() == []


def test_get_high_alerts_failure(client, monkeypatch):

    def mock_failure():
        raise Exception("Database unavailable")

    monkeypatch.setattr(
        routes.crud,
        "get_high_alert_transactions",
        mock_failure
    )

    response = client.get("/alerts/high")

    assert response.status_code == 500
    assert response.json()["detail"] == "Failed to fetch high risk alerts"


# ---------------- Medium-Risk Alerts ----------------

def test_get_medium_alerts(client, monkeypatch):

    mock_alerts = [
        {
            "trans_num": "medium_001",
            "fraud_probability": 0.80,
            "risk_level": "Medium"
        }
    ]

    monkeypatch.setattr(
        routes.crud,
        "get_medium_alert_transactions",
        lambda: mock_alerts
    )

    response = client.get("/alerts/medium")

    assert response.status_code == 200
    assert response.json() == mock_alerts


def test_get_medium_alerts_empty(client, monkeypatch):

    monkeypatch.setattr(
        routes.crud,
        "get_medium_alert_transactions",
        lambda: []
    )

    response = client.get("/alerts/medium")

    assert response.status_code == 200
    assert response.json() == []


def test_get_medium_alerts_failure(client, monkeypatch):

    def mock_failure():
        raise Exception("Database unavailable")

    monkeypatch.setattr(
        routes.crud,
        "get_medium_alert_transactions",
        mock_failure
    )

    response = client.get("/alerts/medium")

    assert response.status_code == 500
    assert response.json()["detail"] == "Failed to fetch medium risk alerts"


# ---------------- Alert Statistics ----------------

def test_get_alert_stats(client, monkeypatch):

    monkeypatch.setattr(
        routes.crud, "todays_transactions",
        lambda: {"todays_transactions": 100, "total_amt_today": 50000}
    )
    monkeypatch.setattr(
        routes.crud, "yesterdays_transactions",
        lambda: {"yesterdays_transactions": 80, "total_amt_yesterday": 40000}
    )
    monkeypatch.setattr(
        routes.crud, "todays_fraud_transactions",
        lambda: {"todays_fraud": 10}
    )
    monkeypatch.setattr(
        routes.crud, "yesterdays_fraud_transactions",
        lambda: {"yesterdays_fraud": 5}
    )
    monkeypatch.setattr(
        routes.crud, "todays_high_risk",
        lambda: {"todays_high_risk": 4}
    )
    monkeypatch.setattr(
        routes.crud, "yesterdays_high_risk",
        lambda: {"yesterdays_high_risk": 2}
    )

    response = client.get("/alerts/stats")

    assert response.status_code == 200
    assert response.json() == {
        "transactions_today": {"value": 100, "change": 25.0},
        "flagged_transactions": {"value": 10, "change": 100.0},
        "high_risk": {"value": 4, "change": 100.0},
        "total_amount": {"value": 50000, "change": 25.0}
    }


def test_get_alert_stats_zero_previous_values(client, monkeypatch):

    monkeypatch.setattr(
        routes.crud, "todays_transactions",
        lambda: {"todays_transactions": 0, "total_amt_today": 0}
    )
    monkeypatch.setattr(
        routes.crud, "yesterdays_transactions",
        lambda: {"yesterdays_transactions": 0, "total_amt_yesterday": 0}
    )
    monkeypatch.setattr(
        routes.crud, "todays_fraud_transactions",
        lambda: {"todays_fraud": 0}
    )
    monkeypatch.setattr(
        routes.crud, "yesterdays_fraud_transactions",
        lambda: {"yesterdays_fraud": 0}
    )
    monkeypatch.setattr(
        routes.crud, "todays_high_risk",
        lambda: {"todays_high_risk": 0}
    )
    monkeypatch.setattr(
        routes.crud, "yesterdays_high_risk",
        lambda: {"yesterdays_high_risk": 0}
    )

    response = client.get("/alerts/stats")

    assert response.status_code == 200
    assert all(
        item["change"] == 0
        for item in response.json().values()
    )


def test_get_alert_stats_failure(client, monkeypatch):

    def mock_failure():
        raise Exception("Database unavailable")

    monkeypatch.setattr(
        routes.crud, "todays_transactions", mock_failure
    )

    response = client.get("/alerts/stats")

    assert response.status_code == 500
    assert response.json()["detail"] == "Failed to fetch alert statistics"
