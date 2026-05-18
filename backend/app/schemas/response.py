from pydantic import BaseModel
from datetime import datetime

class ModelResponse(BaseModel):
    category:str
    amt: float
    gender:str
    state: str
    city_pop:int
    age:int
    hour:int
    day:int
    distance:float
    trans_num:str
    prediction: str
    fraud_probability: float


class SystemHealth(BaseModel):
    api:str
    database:str
    kafka:str
    model:str

class TransactionResponse(BaseModel):
    id: int
    category: str
    amt: float
    gender: str
    state: str
    city_pop: int
    age: int
    hour: int
    day: int
    distance: float
    trans_num: str
    prediction: str
    fraud_probability: float
    created_at: datetime