import pandas as pd
import pytest

from fraud_detection.data.ingestion import DataIngestion
from fraud_detection.utils.settings import settings


DATA_PATH = settings.ROOT / "data" / "raw" / "FraudTrain.csv"


def test_load_data_success():
    ingestion = DataIngestion(DATA_PATH)

    df = ingestion.load_data()

    assert isinstance(df, pd.DataFrame)
    assert not df.empty
    assert "is_fraud" in df.columns


def test_load_data_file_not_found(monkeypatch):
    ingestion = DataIngestion(DATA_PATH)

    monkeypatch.setattr(
        ingestion,
        "data_path",
        ingestion.data_path / "missing.csv"
    )

    with pytest.raises(FileNotFoundError):
        ingestion.load_data()
