import pandas as pd
import joblib
from fastapi import APIRouter,status,HTTPException
from backend.app.services.inference_service import model_prediction
from backend.app.schemas.transaction import Transaction 
from backend.app.schemas.response import ModelResponse,SystemHealth,TransactionResponse
from backend.app.db import crud
from pathlib import Path
from backend.app.db.db import get_connection
from backend.app.kafka.config import KAFKA_BOOTSTRAP_SERVERS
from kafka import KafkaProducer
from utils.logger import setup_logger
from typing import List
from datetime import datetime

router = APIRouter()

#setup logger
ROOT_DIR = Path(__file__).resolve().parents[3]
log_file = ROOT_DIR / "logs" / "api.log"
logger = setup_logger("fastapi",log_file)

#utility
def conv_to_df(data):
    if not data:
        return pd.DataFrame()
    return pd.DataFrame(data)

#fraud prediction
@router.post("/predict",response_model=ModelResponse,status_code=status.HTTP_200_OK)
def predict(data: Transaction):
    try:
        result =  model_prediction(data.model_dump())
        return result
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occured during prediction"
        )

#transactions
@router.get("/transactions",status_code=status.HTTP_200_OK)
def get_all_transactions():
    try:
        data= crud.get_transactions()
        return data or []
    except Exception as e:
        logger.error(f"Database error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database connection error"
        )

@router.get("/transactions/sample_transactions/{n_samples}",response_model=List[TransactionResponse])
def get_sample_data(n_samples:int=10):
    try:
        if n_samples<=0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail="n_samples must be greater than zero")
        samples = crud.get_samples(n_samples)
        return samples or []
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching sample transactions: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail = "Failed to fetch sample data"
        )

@router.get("/transactions/fraud",status_code=status.HTTP_200_OK,response_model=List[TransactionResponse])
def get_fraud():
    try:
        data = crud.get_transactions() or []
        df = conv_to_df(data)
        if df.empty or "prediction" not in df.columns:
            return []
        fraud_data = df[df["prediction"].astype(str).str.startswith("Fraud", na=False)]
        return fraud_data.to_dict(orient="records")
    except Exception as e:
        logger.error(f"Error processing fraud transactions: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error processing transaction data"
        )

@router.get("/transactions/not_fraud",status_code=status.HTTP_200_OK,response_model=List[TransactionResponse])
def get_non_fraud():
    try:
        data = crud.get_transactions() or []
        df = conv_to_df(data)
        if df.empty or "prediction" not in df.columns:
            return []
        non_fraud_data = df[df["prediction"].astype(str).str.startswith("Not", na=False)]
        return non_fraud_data.to_dict(orient="records")
    except Exception as e:
        logger.error(f"Error processing non fraud transactions: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error processing transaction data"
        )

@router.get("/transactions/{trans_num}",status_code=status.HTTP_200_OK)
def get_specific_transaction(trans_num:str):
    try:
        data = crud.get_transaction(trans_num)
        if not data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"transaction {trans_num} not found"
            )
        return data
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching transaction: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error"
        )



#analytics
@router.get("/analytics/summary",status_code=status.HTTP_200_OK)
def get_summary(days:int=7):
    try:
        
        current_result = crud.current_transactions(days) or {}
        previous_result = crud.prev_transactions(days) or {}
        #Extract values
        current_total = current_result["total_transactions"] or 0
        previous_total = previous_result["total_transactions"] or 0

        current_amount = current_result["total_amount"] or 0
        previous_amount = previous_result["total_amount"] or 0

        current_fraud = current_result["fraud_transactions"] or 0
        previous_fraud = previous_result["fraud_transactions"] or 0
        
        #percentage calculation
        def percentage_change(current,previous):
            if previous==0:
                return 0
            return round(
                ((current-previous)/previous)*100,
                2
                )
        
        total_change = percentage_change(current_total,previous_total)
        amount_change = percentage_change(current_amount,previous_amount)
        fraud_change = percentage_change(current_fraud,previous_fraud)

        #fraud rate
        current_fraud_rate = round(
                        (current_fraud/current_total)*100,
                        2) if current_total!=0 else 0
        previous_fraud_rate = round(
                        (previous_fraud/previous_total)*100,
                        2) if previous_total!=0 else 0
        fraud_rate_change = round(
            ((current_fraud_rate-previous_fraud_rate)/previous_fraud_rate)*100,
            2
        )  if previous_fraud_rate!=0 else 0

        return {
            "time_range":f"{days} days",
            "total_transactions": {
                "value":current_total,
                "change":total_change
            },
            "fraud_transactions": {
                "value":current_fraud,
                "change":fraud_change
            },
            "fraud_rate": {
                "value":current_fraud_rate,
                "change":fraud_rate_change
            },
            "total_amount": {
                "value":round(current_amount,2),
                "change":amount_change
            },
        }
    except Exception as e:
        logger.error(f"Error generating summary analytics {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail = "Failed to generate summary"
        )

@router.get("/analytics/month-wise-trends",status_code=status.HTTP_200_OK)
def get_month_trends():
    try:
        #month wise fraud count
        data = crud.get_transactions()
        df = conv_to_df(data)
        if df.empty or "prediction" not in df.columns:
            return {}
        
        df = df[df["prediction"].str.startswith("Fraud",na=False)]
        df["created_at"] = pd.to_datetime(df["created_at"])
        df["month"] = df["created_at"].dt.month_name()
        data = df.groupby("month")["prediction"].count()
        return data.to_dict()
    except Exception as e:
        logger.error(f"Error fetching month wise analytics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail = "Failed to fetch month wise trends"
        )

@router.get("/analytics/state-wise",status_code=status.HTTP_200_OK)
def get_state_trends():
    try:
        #state wise fraud count
        data = crud.get_transactions()
        df = conv_to_df(data)
        if df.empty or "prediction" not in df.columns:
            return {}
        df = df[df["prediction"].str.startswith("Not",na=False)]
        data = df.groupby("state")["prediction"].count()
        return data.to_dict()
    except Exception as e:
        logger.error(f"Error fetching state wise analytics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail = "Failed to fetch state wise trends"
        )

@router.get("/analytics/category-wise-fraud",status_code=status.HTTP_200_OK)
def get_frauds_by_category():
    try:
        data = crud.get_transactions()
        df = conv_to_df(data)
        if df.empty or "prediction" not in df.columns:
            return {}

        df = df[df["prediction"].str.startswith("Fraud",na=False)]
        category = df.groupby("category")["prediction"].count()
        return category.to_dict()
    except Exception as e:
        logger.error(f"Error fetching category wise analytics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch category wise frauds"
        )
        

#system health
@router.get("/health",status_code=status.HTTP_200_OK,response_model=SystemHealth)
def get_system_health():
    health_status = {
        "api": "running",
        "database": "disconnected",
        "kafka": "disconnected",
        "model": "not loaded"
    }
    
    #mysql-database
    try:
        conn=get_connection()
        if conn.is_connected():
            health_status["database"] = "connected"
    except Exception as e:
        logger.error(f"Health check DB error: {str(e)}")
        health_status["database"]=str(e)

    #kafka
    try:
        producer = KafkaProducer(bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS)
        health_status["kafka"]="running"
        producer.close()
    except Exception as e:
        logger.error(f"Health check Kafka error: {str(e)}")
        health_status["kafka"]=str(e)

    #model
    try:
        ROOT_DIR = Path(__file__).resolve().parents[3]
        best_model_path = ROOT_DIR / "models" / "artifacts" / "best_model" / "model.pkl"
        joblib.load(best_model_path)
        health_status["model"]="loaded"
    except Exception as e:
        logger.error(f"Health check model error: {str(e)}")
        health_status["model"]=str(e)
    
    return health_status



# fraud alerts
@router.get("/alerts",status_code=status.HTTP_200_OK)
def get_alerts():
    try:
        data = crud.get_transactions() or []
        df = conv_to_df(data)
        if df.empty or "prediction" not in df.columns:
            return []
        alerts_df = df[(df["prediction"].str.startswith("Fraud",na=False)) & (df["fraud_probability"]>=0.7)]
        return alerts_df.to_dict(orient="records")
    except Exception as e:
        logger.error(f"Error fetching alerts: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail = "Failed to fetch alerts"
        )


@router.get("/alerts/high",status_code=status.HTTP_200_OK)
def get_high_alerts():
    try:
        data = crud.get_transactions() or []
        df = conv_to_df(data)
        if df.empty or "prediction" not in df.columns:
            return []
        high_alerts = df[(df["prediction"].str.startswith("Fraud",na=False)) & (df["fraud_probability"]>=0.9)]
        return high_alerts.to_dict(orient="records")
    except Exception as e:
        logger.error(f"Error fetching high risk alerts: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail = "Failed to fetch high risk alerts"
        )

@router.get("/alerts/medium",status_code=status.HTTP_200_OK)
def get_med_alerts():
    try:
        data =  crud.get_transactions() or []
        df = conv_to_df(data)
        if df.empty or "prediction" not in df.columns:
            return []
        med_alerts = df[(df["prediction"].str.startswith("Fraud",na=False)) & (df["fraud_probability"].between(0.7,0.89))]
        return med_alerts.to_dict(orient="records")
    except Exception as e:
        logger.error(f"Error fetching medium risk alerts: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail = "Failed to fetch medium risk alerts"
        )



@router.get("/alerts/stats",status_code=status.HTTP_200_OK)
def get_stats():
    try:
        data = crud.get_transactions() or []
        df = conv_to_df(data)
        if df.empty or "prediction" not in df.columns:
            return {"total_alerts":0,"high_alerts":0,"med_alerts":0}
        alerts_df = df[(df["prediction"].str.startswith("Fraud",na=False)) & (df["fraud_probability"]>=0.7)]
        high_alerts = df[(df["prediction"].str.startswith("Fraud",na=False)) & (df["fraud_probability"]>=0.9)]
        med_alerts = df[(df["prediction"].str.startswith("Fraud",na=False)) & (df["fraud_probability"].between(0.7,0.89))]
        total_alerts = int(len(alerts_df))
        high_alerts = int(len(high_alerts))
        med_alerts = int(len(med_alerts))
        return {"total_alerts":total_alerts,
                "high_alerts":high_alerts,
                "med_alerts":med_alerts}
    except Exception as e:
        logger.error(f"Error fetching alerts stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail = "Failed to fetch alert statistics"
        )

