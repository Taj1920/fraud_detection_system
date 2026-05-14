import pandas as pd
import joblib
from fastapi import APIRouter
from backend.app.services.inference_service import model_prediction
from backend.app.schemas.transaction import Transaction 
from backend.app.schemas.response import ModelResponse
from backend.app.db import crud
from pathlib import Path
from backend.app.db.db import get_connection
from backend.app.kafka.config import KAFKA_BOOTSTRAP_SERVERS
from kafka import KafkaProducer
from utils.logger import setup_logger

router = APIRouter()

#setup logger
ROOT_DIR = Path(__file__).resolve().parents[3]
log_file = ROOT_DIR / "logs" / "api.log"
logger = setup_logger("fastapi",log_file)

#utility
def conv_to_df(data):
    df = pd.DataFrame(data)
    return df

#fraud prediction
@router.post("/predict",response_model=ModelResponse)
def predict(data: Transaction):
    result =  model_prediction(data.model_dump())
    return result


#transactions
@router.get("/transactions")
def get_all_transactions():
    data= crud.get_transactions()
    return data

@router.get("/transactions/sample_transactions/{n_samples}")
def get_sample_data(n_samples:int=10):
    samples = crud.get_samples(n_samples)
    return samples

@router.get("/transactions/fraud")
def get_fraud():
    data = crud.get_transactions() or []
    df = conv_to_df(data)
    if df.empty or "prediction" not in df.columns:
        return []
    fraud_data = df[df["prediction"].astype(str).str.startswith("Fraud", na=False)]
    return fraud_data.to_dict(orient="records")

@router.get("/transactions/not_fraud")
def get_non_fraud():
    data = crud.get_transactions() or []
    df = conv_to_df(data)
    if df.empty or "prediction" not in df.columns:
        return []
    non_fraud_data = df[df["prediction"].astype(str).str.startswith("Not", na=False)]
    return non_fraud_data.to_dict(orient="records")

@router.get("/transactions/{trans_num}")
def get_specific_transaction(trans_num:str):
    data = crud.get_transaction(trans_num)
    return data


#analytics
@router.get("/analytics/summary")
def get_summary():
    data = crud.get_transactions() or []
    df = conv_to_df(data)
    total_transactions = int(len(df))
    fraud_transactions = int(df["prediction"][df["prediction"].str.startswith("Fraud", na=False)].count())
    non_fraud_transactions = int(df["prediction"][df["prediction"].str.startswith("Not", na=False)].count())
    fraud_rate = float((fraud_transactions / total_transactions) * 100) if total_transactions else 0.0
    todays_trans = int(crud.current_transactions_count() or 0)
    return {
        "total_transactions": total_transactions,
        "fraud_transactions": fraud_transactions,
        "non_fraud_transactions": non_fraud_transactions,
        "fraud_rate": fraud_rate,
        "todays_transactions": todays_trans,
    }

@router.get("/analytics/month-wise-trends")
def get_trends():
    #month wise fraud count
    data = crud.get_transactions()
    df = conv_to_df(data)
    df = df[df["prediction"].str.startswith("Fraud",na=False)]
    df["created_at"] = pd.to_datetime(df["created_at"])
    df["month"] = df["created_at"].dt.month_name()
    data = df.groupby("month")["prediction"].count()
    return data.to_dict()

@router.get("/analytics/state-wise")
def get_trends():
    #state wise fraud count
    data = crud.get_transactions()
    df = conv_to_df(data)
    df = df[df["prediction"].str.startswith("Not",na=False)]
    data = df.groupby("state")["prediction"].count()
    return data.to_dict()


#system health
@router.get("/health")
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
        health_status["database"]=str(e)

    #kafka
    try:
        producer = KafkaProducer(bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS)
        health_status["kafka"]="running"
    except Exception as e:
        health_status["kafka"]=str(e)

    #model
    try:
        ROOT_DIR = Path(__file__).resolve().parents[3]
        best_model_path = ROOT_DIR / "models" / "artifacts" / "best_model" / "model.pkl"
        joblib.load(best_model_path)
        health_status["model"]="loaded"
    except Exception as e:
        health_status["model"]=str(e)
    
    return health_status



# fraud alerts
@router.get("/alerts")
def get_alerts():
    data = crud.get_transactions() or []
    df = conv_to_df(data)
    if df.empty:
        return []
    alerts_df = df[(df["prediction"].str.startswith("Fraud")) & (df["fraud_probability"]>=0.7)]
    return alerts_df.to_dict(orient="records")

@router.get("/alerts/high")
def get_high_alerts():
    data = crud.get_transactions() or []
    df = conv_to_df(data)
    if df.empty:
        return []
    high_alerts = df[(df["prediction"].str.startswith("Fraud")) & (df["fraud_probability"]>=0.9)]
    return high_alerts.to_dict(orient="records")

@router.get("/alerts/medium")
def get_high_alerts():
    data =  crud.get_transactions() or []
    df = conv_to_df(data)
    if df.empty:
        return []
    med_alerts = df[(df["prediction"].str.startswith("Fraud")) & (df["fraud_probability"].between(0.7,0.89))]
    return med_alerts.to_dict(orient="records")


@router.get("/alerts/stats")
def get_stats():
    data = crud.get_transactions() or []
    df = conv_to_df(data)
    if df.empty:
        return []
    alerts_df = df[(df["prediction"].str.startswith("Fraud")) & (df["fraud_probability"]>=0.7)]
    high_alerts = df[(df["prediction"].str.startswith("Fraud")) & (df["fraud_probability"]>=0.9)]
    med_alerts = df[(df["prediction"].str.startswith("Fraud")) & (df["fraud_probability"].between(0.7,0.89))]
    total_alerts = int(len(alerts_df))
    high_alerts = int(len(high_alerts))
    med_alerts = int(len(med_alerts))
    return {"total_alerts":total_alerts,"high_alerts":high_alerts,"med_alerts":med_alerts}

