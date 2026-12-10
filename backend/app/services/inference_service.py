import os
import numpy as np
import pandas as pd
import mlflow.sklearn
from pathlib import Path
from fraud_detection.features.build_features import engineer_features,extract_features
from backend.app.services.rules_engine import apply_rules
from fraud_detection.utils.logger import setup_logger
from dotenv import load_dotenv
load_dotenv()

#logger
ROOT_DIR = Path(__file__).resolve().parents[3]
LOG_FILE = ROOT_DIR / "logs" / "prediction.log"
logger = setup_logger("prediction",LOG_FILE)

#mlflow
TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI")
mlflow.set_tracking_uri(TRACKING_URI)

def load_best_model():
    try:
        # best_model_path = ROOT_DIR / "models" / "artifacts" / "best_model" / "model.pkl"
        # return joblib.load(best_model_path)
        model = mlflow.sklearn.load_model("models:/fraud_detection_model@production")
        return model
    except Exception as e:
        logger.error(f"Model not found in artifacts folder {e}")

#load best model
model = load_best_model()

def model_prediction(inp_data):
    try:
        logger.info(f"User input: {inp_data}")
        logger.info("preprocessing...")
        #convert to dataframe
        df = pd.DataFrame(inp_data if isinstance(inp_data,list) else [inp_data])
        trans_num = df["trans_num"][0]
        #feature engineering
        df = engineer_features(df)
        #extract features
        df = extract_features(df)
        #predict fraud
        logger.info("model predicting...")
        pred_class = model.predict(df)[0]
        prob = model.predict_proba(df)[0][1]
        

        #rules engine
        prediction = apply_rules(df,pred_class,prob)

        logger.info(f"trans_num: {trans_num} predicted: {prediction}, fraud_probability: {prob}")

        df["trans_num"]=trans_num
        df["prediction"]=prediction
        df["fraud_probability"]=float(prob)
        return df.to_dict(orient="records")[0]

    except Exception as e:
        logger.error(f"Error during prediction {str(e)}")
        raise 


if __name__=="__main__":
    test_path = ROOT_DIR / "data" / "fraudTest.csv"
    df = pd.read_csv(test_path,index_col=0)
    sam = df[df["is_fraud"]==1].sample().to_dict(orient="records")
    print(sam)
    print(model_prediction(sam))



 