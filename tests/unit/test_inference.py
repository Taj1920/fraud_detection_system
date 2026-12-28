import pandas as pd
import time
from pathlib import Path

from fraud_detection.pipelines.inference_pipeline import InferencePipeline


if __name__ == "__main__":

    fixture_path = Path(__file__).parents[1] / "fixtures" / "synthetic_fraud.csv"
    data = pd.read_csv(fixture_path, index_col=[0])
    data = data.drop(columns=["is_fraud"])

    start = time.time()

    pipeline = InferencePipeline()

    predictions = pipeline.predict(data)

    print(predictions)

    end = time.time()

    print(f"Total time: {end-start}. sec")