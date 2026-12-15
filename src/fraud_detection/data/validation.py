import pandas as pd
import json
from pathlib import Path
class DataValidator:

    def __init__(self, df : pd.DataFrame):

        self.df = df.copy()

    def validate_columns(self):
        EXPECTED_COLUMNS = {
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
        }

        actual_columns = set(self.df.columns)

        missing_columns = EXPECTED_COLUMNS - actual_columns

        unexpected_columns = actual_columns - EXPECTED_COLUMNS

        if missing_columns or unexpected_columns:
            raise ValueError(
                f"Missing columns : {missing_columns}, "
                f"Unexpected columns : {unexpected_columns}, "
            )

        return True

    def validate_data_types(self):

        NUMERIC_COLUMNS = [
            "amt",
            "lat",
            "long",
            "city_pop",
            "unix_time",
            "merch_lat",
            "merch_long"
        ]

        INTEGER_COLUMNS = [
            "is_fraud"
        ]

        invalid_columns = []

        for col in NUMERIC_COLUMNS:
            if not pd.api.types.is_numeric_dtype(self.df[col]):
                invalid_columns.append(col)

        for col in INTEGER_COLUMNS:
            if not pd.api.types.is_integer_dtype(self.df[col]):
                invalid_columns.append(col)

        if invalid_columns:
            raise TypeError(
                f"Invalid data types in columns: {invalid_columns}"
            )

        return True

    def validate_missing_values(self):

        missing_values = self.df.isnull().sum()

        missing_columns = missing_values[missing_values > 0]

        if not missing_columns.empty:
            raise ValueError(
                f"Missing values detected:\n{missing_columns.to_dict()}"
            )

        return True

    def validate_duplicates(self):

        duplicate_count = self.df["trans_num"].duplicated().sum()

        if duplicate_count > 0:
            raise ValueError(
                f"Found {duplicate_count} duplicate transaction IDs."
            )

        return True

    def validate_target(self):

        if "is_fraud" not in self.df.columns:
            raise ValueError("Target column 'is_fraud' is missing.")

        if self.df["is_fraud"].isnull().any():
            raise ValueError("Target column contains missing values.")

        unique_values = set(self.df["is_fraud"].unique())

        if not unique_values.issubset({0, 1}):
            raise ValueError(
                f"Invalid target values found: {unique_values}"
            )

        if self.df.empty:
            raise ValueError("Dataset is empty.")

        return True

    def validate(self):

        self.validate_columns()
        self.validate_data_types()
        self.validate_missing_values()
        self.validate_duplicates()
        self.validate_target()

        

        report = {
            "status": "success",
            "rows": len(self.df),
            "columns": len(self.df.columns)
        }

        report_path = Path("reports/data_validation.json")
        report_path.parent.mkdir(parents=True, exist_ok=True)

        with open(report_path, "w") as file:
            json.dump(report, file, indent=4)
            
        return True