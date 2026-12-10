from fraud_detection.utils.logger import get_logger
from numpy import ndarray
from pandas import DataFrame
from sklearn.base import ClassifierMixin


#logger
logger = get_logger( __name__)


class Trainer:

    def __init__(self,model:ClassifierMixin):
        logger.info("Initializing the classifier model...")
        self.model = model
  
    def train_model(self, X_train : DataFrame | ndarray,
                    y_train : DataFrame | ndarray) -> ClassifierMixin:         

        logger.info(f"Model Training initiated ...")
        try:
            logger.info(f"Training dataset size: {X_train.shape}")
            self.model.fit(X_train,y_train)
            logger.info(f"Model Training completed successfully!")
            return self.model
        except Exception:
            logger.exception("Model training failed")
            raise