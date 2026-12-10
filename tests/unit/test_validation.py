import pandas as pd
import pytest

from fraud_detection.data.validation import DataValidator


EXPECTED_COLUMNS = [
    "trans_date_trans_time",
    "cc_num",
    "merchant",
    "category",
    "amt",
    "first",
    "last",
    "gender",
    "street",
    "city",
    "state",
    "zip",
    "lat",
    "long",
    "city_pop",
    "job",
    "dob",
    "trans_num",
    "unix_time",
    "merch_lat",
    "merch_long",
    "is_fraud"
]


def test_validate_columns_success():

    df = pd.DataFrame(columns=EXPECTED_COLUMNS)

    validator = DataValidator(df)

    assert validator.validate_columns() is True


def test_validate_columns_missing_column():

    df = pd.DataFrame(columns=EXPECTED_COLUMNS)
    df = df.drop(columns=["merchant"])

    validator = DataValidator(df)

    with pytest.raises(ValueError, match="Missing columns"):
        validator.validate_columns()


def test_validate_columns_unexpected_column():

    df = pd.DataFrame(columns=EXPECTED_COLUMNS + ["extra_column"])

    validator = DataValidator(df)

    with pytest.raises(ValueError, match="Unexpected columns"):
        validator.validate_columns()




def test_validate_data_types_success():

    df = pd.DataFrame({
        "amt": [100.5, 200.0],
        "lat": [17.38, 18.52],
        "long": [78.48, 73.85],
        "city_pop": [10000, 20000],
        "unix_time": [1577836800, 1577836900],
        "merch_lat": [17.40, 18.55],
        "merch_long": [78.50, 73.90],
        "is_fraud": [0, 1]
    })

    validator = DataValidator(df)

    assert validator.validate_data_types() is True


def test_validate_data_types_invalid():

    df = pd.DataFrame({
        "amt": ["invalid", "200"],
        "lat": [17.38, 18.52],
        "long": [78.48, 73.85],
        "city_pop": [10000, 20000],
        "unix_time": [1577836800, 1577836900],
        "merch_lat": [17.40, 18.55],
        "merch_long": [78.50, 73.90],
        "is_fraud": [0, 1]
    })

    validator = DataValidator(df)

    with pytest.raises(TypeError, match="Invalid data types"):
        validator.validate_data_types()

def test_validate_missing_values_success():

    df = pd.DataFrame({
        "amt": [100.5, 200.0],
        "trans_num": ["TXN001", "TXN002"]
    })

    validator = DataValidator(df)

    assert validator.validate_missing_values() is True


def test_validate_missing_values_failure():

    df = pd.DataFrame({
        "amt": [100.5, None],
        "trans_num": ["TXN001", "TXN002"]
    })

    validator = DataValidator(df)

    with pytest.raises(ValueError, match="Missing values detected"):
        validator.validate_missing_values()


def test_validate_duplicates_success():

    df = pd.DataFrame({
        "trans_num": ["TXN001", "TXN002", "TXN003"]
    })

    validator = DataValidator(df)

    assert validator.validate_duplicates() is True


def test_validate_duplicates_failure():

    df = pd.DataFrame({
        "trans_num": ["TXN001", "TXN002", "TXN001"]
    })

    validator = DataValidator(df)

    with pytest.raises(ValueError, match="duplicate transaction IDs"):
        validator.validate_duplicates()

def test_validate_target_success():

    df = pd.DataFrame({
        "is_fraud": [0, 1, 0, 1, 0]
    })

    validator = DataValidator(df)

    assert validator.validate_target() is True


def test_validate_target_invalid_values():

    df = pd.DataFrame({
        "is_fraud": [0, 1, 2, 0]
    })

    validator = DataValidator(df)

    with pytest.raises(ValueError, match="Invalid target values"):
        validator.validate_target()


def test_validate_target_missing_values():

    df = pd.DataFrame({
        "is_fraud": [0, 1, None, 0]
    })

    validator = DataValidator(df)

    with pytest.raises(ValueError, match="missing values"):
        validator.validate_target()


def test_validate_target_missing_column():

    df = pd.DataFrame({
        "fraud": [0, 1, 0]
    })

    validator = DataValidator(df)

    with pytest.raises(ValueError, match="Target column"):
        validator.validate_target()


def test_validate_target_empty_dataset():

    df = pd.DataFrame({
        "is_fraud": pd.Series(dtype="int64")
    })

    validator = DataValidator(df)

    with pytest.raises(ValueError, match="Dataset is empty"):
        validator.validate_target()