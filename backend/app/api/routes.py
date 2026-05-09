import pandas as pd
from fastapi import APIRouter
from backend.app.services.inference_service import model_prediction
from backend.app.schemas.transaction import Transaction 
from backend.app.schemas.response import ModelResponse
from backend.app.db import crud
from pathlib import Path

router = APIRouter()


@router.post("/predict",response_model=ModelResponse)
def predict(data: Transaction):
    result =  model_prediction(data.model_dump())
    return result



@router.get("/transactions")
def get_all_transactions():
    data=crud.get_transactions()
    return data

@router.get("transactions/sample_transactions/{n_samples}")
def get_sample_data(n_samples:int=10):
    samples = crud.get_samples(n_samples)
    return samples



def conv_to_df(data):
    df = pd.DataFrame(data)
    return df

@router.get("/transactions/fraud")
def get_fraud():
    data=crud.get_transactions()
    df = conv_to_df(data)
    return df[df["prediction"].str.startswith("Fraud")].to_dict(orient="records")

@router.get("/transactions/not_fraud")
def get_non_fraud():
    data=crud.get_transactions()
    df = conv_to_df(data)
    return df[df["prediction"].str.startswith("Not")].to_dict(orient="records")

@router.get("/transactions/{trans_num}")
def get_specific_transaction(trans_num:str):
    data = crud.get_transaction(trans_num)
    return data


@router.get("/analytics/summary")
def get_summary():
    data=crud.get_transactions()
    df = conv_to_df(data)
    total_transactions = len(df)
    fraud_transactions = df["prediction"][df["prediction"].str.startswith("Fraud")].count()
    non_fraud_transactions = df["prediction"][df["prediction"].str.startswith("Not")].count()
    fraud_rate = (fraud_transactions/total_transactions)*100
    todays_trans = crud.current_transactions_count()
    return {"total_transactions":total_transactions,
            "fraud_transactions":fraud_transactions,
            "non_fraud_transactions":non_fraud_transactions,
            "fraud_rate":fraud_rate,
            "todays_transactions":todays_trans} 

@router.get("/analytics/trends")
def get_trends():
    #month wise fraud count
    pass

@router.get("/analytics/state-wise")
def get_trends():
    #state wise fraud count
    pass


@router.get("/health")
def get_system_health():
    pass

@router.get("/alerts")
def get_fraud_alerts():
    pass