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

@router.get("/sample_transactions/{n_samples}")
def get_sample_data(n_samples:int=10):
    samples = crud.get_samples(n_samples)
    return samples

@router.get("/get_all_transactions")
def get_all_transactions():
    data=crud.get_transactions()
    return data

def conv_to_df(data):
    df = pd.DataFrame(data)
    return df

@router.get("/get_fraud_transactions")
def get_fraud():
    data=crud.get_transactions()
    df = conv_to_df(data)
    return df[df["prediction"].str.startswith("Fraud")].to_dict(orient="records")

@router.get("/get_non_fraud_transactions")
def get_non_fraud():
    data=crud.get_transactions()
    df = conv_to_df(data)
    return df[df["prediction"].str.startswith("Not")].to_dict(orient="records")

