import joblib
import pandas as pd
from fastapi import FastAPI,APIRouter,status,HTTPException,Request,Depends
from fastapi.concurrency import run_in_threadpool
from contextlib import asynccontextmanager
from fraud_detection.pipelines.inference_pipeline import InferencePipeline
from backend.app.schemas.transaction import Transaction 
from backend.app.schemas.response import ModelResponse,SystemHealth,TransactionResponse
from backend.app.db import crud
from pathlib import Path
from backend.app.db.db import get_connection
from fraud_detection.utils.settings import settings
from kafka import KafkaProducer
from fraud_detection.utils.logger import get_logger
from typing import List


#setup logger
logger = get_logger("Fraud_detection_system-api")


#---lifespan----
@asynccontextmanager
async def lifespan(app:FastAPI):
    logger.info("Initializing Fraud-detection-system...")
    try:
        app.state.inference_pipeline = InferencePipeline()
        logger.info("Inference pipeline initialized successfully")
        yield
    except Exception:
        logger.exception("Application lifecycle failed.")
        raise
    finally:
        logger.info("Shutting down Fraud-detection-system...")


router = APIRouter()

#initialize inference pipeline
def get_inference_pipeline(request: Request)->InferencePipeline:
    return request.app.state.inference_pipeline

#utility
def conv_to_df(data):
    if not data:
        return pd.DataFrame()
    return pd.DataFrame(data)

#fraud prediction
@router.post("/predict",response_model=ModelResponse,status_code=status.HTTP_200_OK)
async def predict(data: Transaction,
            inference_pipeline : InferencePipeline = Depends(get_inference_pipeline)):
    try:
        df = conv_to_df([data.model_dump()])
        # result = inference_pipeline.predict(df)
        result = await run_in_threadpool(inference_pipeline.predict,df)
        return ModelResponse(
            fraud_probability=float(result["fraud_probability"][0]),
            prediction=str(result["prediction"][0])
            )
    except HTTPException:
        raise
    except Exception:
        logger.exception(f"Prediction Failed!")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occured during prediction"
        )

#transactions
@router.get("/transactions",status_code=status.HTTP_200_OK)
def get_all_transactions():
    try:
        data= crud.get_all_transactions()
        return data or []
    except Exception as e:
        logger.error(f"Database error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database connection error"
        )

@router.get("/transactions/recent_transactions",response_model=List[TransactionResponse])
def get_recent_data(n_samples:int=10):
    try:
        if n_samples<=0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail="n_samples must be greater than zero")
        samples = crud.get_recent_transactions(n_samples)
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
        data = crud.get_fraud_transactions() or []
        return data
    except Exception as e:
        logger.error(f"Error processing fraud transactions: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error processing transaction data"
        )

@router.get("/transactions/not_fraud",status_code=status.HTTP_200_OK,response_model=List[TransactionResponse])
def get_non_fraud():
    try:
        data = crud.get_non_fraud_transactions() or []
        return data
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
        data = crud.get_fraud_transactions()
        df = conv_to_df(data)
        if df.empty or "prediction" not in df.columns:
            return {}
        
        df["created_at"] = pd.to_datetime(df["created_at"])
        df["month"] = df["created_at"].dt.strftime("%B %d")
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
        data = crud.get_fraud_transactions()
        df = conv_to_df(data)
        if df.empty or "prediction" not in df.columns:
            return {}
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
        data = crud.get_fraud_transactions()
        df = conv_to_df(data)
        if df.empty or "prediction" not in df.columns:
            return {}

        category = df.groupby("category")["prediction"].count()
        return category.to_dict()
    except Exception as e:
        logger.error(f"Error fetching category wise analytics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch category wise frauds"
        )

@router.get("/analytics/hourly-transaction",status_code=status.HTTP_200_OK)
def get_hourly_transaction():
    try:
        data = crud.get_fraud_transactions() or []
        df = conv_to_df(data)
        if df.empty or "created_at" not in df.columns:
            return {}
        df["created_at"] = pd.to_datetime(df["created_at"])
        df["time"]=df["created_at"].dt.hour
        hour = df.groupby("time")["amt"].sum()  
        return  hour.to_dict()
    except Exception as e:
        logger.error(f"Error fetching hourly transactions: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch hourly transactins"
        )

#system health
@router.get("/health",status_code=status.HTTP_200_OK,response_model=SystemHealth)
def get_system_health():
    health_status = {
        "api": True,
        "database": False,
        "kafka": False,
        "model": False
    }
    
    #mysql-database
    try:
        conn=get_connection()
        if conn.is_connected():
            health_status["database"] = True
    except Exception as e:
        logger.error(f"Health check DB error: {str(e)}")
        health_status["database"]=str(e)

    #kafka
    try:
        producer = KafkaProducer(bootstrap_servers=settings.kafka_bootstrap_servers)
        health_status["kafka"]=True
        producer.close()
    except Exception as e:
        logger.error(f"Health check Kafka error: {str(e)}")
        health_status["kafka"]=str(e)

    #model
    try:
        ROOT_DIR = Path(__file__).resolve().parents[3]
        best_model_path = ROOT_DIR / "models" / "artifacts" / "best_model" / "model.pkl"
        joblib.load(best_model_path)
        health_status["model"]=True
    except Exception as e:
        logger.error(f"Health check model error: {str(e)}")
        health_status["model"]=str(e)
    
    return health_status



# fraud alerts
@router.get("/alerts",status_code=status.HTTP_200_OK)
def get_alerts():
    try:
        data = crud.get_alert_transactions() or []
        return data
    except Exception as e:
        logger.error(f"Error fetching alerts: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail = "Failed to fetch alerts"
        )


@router.get("/alerts/high",status_code=status.HTTP_200_OK)
def get_high_alerts():
    try:
        data = crud.get_high_alert_transactions() or []
        return data
    except Exception as e:
        logger.error(f"Error fetching high risk alerts: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail = "Failed to fetch high risk alerts"
        )

@router.get("/alerts/medium",status_code=status.HTTP_200_OK)
def get_med_alerts():
    try:
        data =  crud.get_medium_alert_transactions() or []
        return data
    except Exception as e:
        logger.error(f"Error fetching medium risk alerts: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail = "Failed to fetch medium risk alerts"
        )



@router.get("/alerts/stats",status_code=status.HTTP_200_OK)
def get_stats():
    try:
        #Transactions today and percentage change
        todays_total_transactions = crud.todays_transactions()["todays_transactions"] or 0
        yesterdays_total_transactions = crud.yesterdays_transactions()["yesterdays_transactions"] or 0
        total_change = round(
            ((todays_total_transactions-yesterdays_total_transactions)/yesterdays_total_transactions)*100,
            2
        ) if yesterdays_total_transactions!=0 else 0
        #flagged transactions and percentage change
        todays_fraud  = crud.todays_fraud_transactions()["todays_fraud"] or 0
        yesterdays_fraud = crud.yesterdays_fraud_transactions()["yesterdays_fraud"] or 0
        fraud_change = round(
            ((todays_fraud-yesterdays_fraud)/yesterdays_fraud)*100,
            2
        ) if yesterdays_fraud!=0 else 0

        #high risk transactions and percentage change
        todays_high = crud.todays_high_risk()["todays_high_risk"] or 0
        yesterdays_high = crud.yesterdays_high_risk()["yesterdays_high_risk"] or 0
        high_risk_change = round(
            ((todays_high-yesterdays_high)/yesterdays_high)*100,
            2
        ) if yesterdays_high!=0 else 0

        #total amount and percentage change
        todays_amount = crud.todays_transactions()["total_amt_today"] or 0
        yesterdays_amount = crud.yesterdays_transactions()["total_amt_yesterday"] or 0
        amount_change = round(
            ((todays_amount-yesterdays_amount)/yesterdays_amount)*100,
            2
        ) if yesterdays_amount!=0 else 0

        return {
            "transactions_today":{
              "value":todays_total_transactions,
              "change":total_change
              },

            "flagged_transactions":{
                "value":todays_fraud,
             "change":fraud_change
             }, 
            
            "high_risk":{
                "value":todays_high,
                "change":high_risk_change
            },

            "total_amount":{
                "value":todays_amount,
                "change":amount_change
            }
            }
    except Exception as e:
        logger.error(f"Error fetching alerts stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail = "Failed to fetch alert statistics"
        )

