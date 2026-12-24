import pandas as pd
import time

from fraud_detection.pipelines.inference_pipeline import InferencePipeline


if __name__ == "__main__":

    # Load sample transactions without target column
    data = pd.read_csv("data/raw/FraudTest.csv", nrows=1000)

    data = data.drop(columns=["is_fraud"])

    start = time.time()

    pipeline = InferencePipeline()

    predictions = pipeline.predict(data)

    print(predictions)

    end = time.time()

    print(f"Total time: {end-start}. sec")