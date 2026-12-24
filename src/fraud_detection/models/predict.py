import pandas as pd
from fraud_detection.utils.logger import get_logger
from sklearn.base import ClassifierMixin

#logger
logger = get_logger(__name__)

class Predictor:
    def __init__(self,model: ClassifierMixin,threshold:float=0.76):
        logger.info("Initializing trained model...")

        if not 0<=threshold<=1:
            raise ValueError("Threshold must be between 0 and 1")
        
        self.model = model
        self.threshold = threshold

    def predict(self,data:pd.DataFrame):
        logger.info("Predicting fraud..")
        try:
            #fraud probability
            fraud_probability = self.model.predict_proba(data)[:,1]

            #prediction based on applied threshold
            prediction = (fraud_probability>=self.threshold).astype(int)

            #fraud class 
            prediction = "Fraud" if prediction==1 else "Not Fraud"

            results = pd.DataFrame({"fraud_probability":fraud_probability,
                    "prediction":prediction})
            logger.info(f"Prediction completed. Total transaction: {len(results)}")
            return results
        
        except Exception:
            logger.exception("model prediciton failed")
            raise

