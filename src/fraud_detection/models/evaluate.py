from sklearn.metrics import (confusion_matrix,accuracy_score,
                precision_score,recall_score,f1_score,
                average_precision_score,roc_auc_score)

from fraud_detection.utils.logger import get_logger



logger = get_logger(__name__)

class ModelEvaluator:
    
    @staticmethod
    def model_evaluate(model, X_val,y_val, 
                       threshold: float = 0.5,
                       model_name:str ="model") ->dict:

        try:
                logger.info("Model Evaluation started...")

                #prediction
                y_proba = model.predict_proba(X_val)[:,1]

                y_pred = (y_proba>=threshold).astype(int)


                #evaluation metrics
                cm = confusion_matrix(y_val,y_pred,labels=[0,1])
                
                tn, fp, fn, tp = cm.ravel()

                business_cost = int((fp*500)+(fn*5000))
                
                accuracy= accuracy_score(y_val,y_pred)

                precision = precision_score(y_val,y_pred,zero_division=0)

                recall = recall_score(y_val,y_pred,zero_division=0)

                avg_precision = average_precision_score(y_val,y_proba)

                f1 = f1_score(y_val,y_pred,zero_division=0)

                score = roc_auc_score(y_val,y_proba)

                logger.info("Model Evaluation completed")

                metrics = {"model_name":model_name,
                           "threshold":threshold,
                        "confusion_matrix":cm.tolist(),
                        "true_positives":int(tp),
                        "true_negatives":int(tn),
                        "false_positives":int(fp),
                        "false_negatives":int(fn),
                        "business_cost":business_cost,
                        "accuracy":accuracy,
                        "precision":precision,
                        "recall":recall,
                        "f1":f1,
                        "avg_precision":avg_precision,
                        "roc_auc_score":score}
                
                logger.info(f"{metrics}")

                return metrics
        except Exception:
             logger.exception("Model evaluation failed.")
             raise




