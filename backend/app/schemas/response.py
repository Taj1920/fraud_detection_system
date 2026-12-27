from pydantic import BaseModel,Field
from datetime import datetime

class ModelResponse(BaseModel):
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
    prediction: int = Field(ge=0, le=1)
    fraud_probability: float = Field(ge=0.0, le=1.0)


class SystemHealth(BaseModel):
    api:bool
    database:bool
    kafka:bool
    model:bool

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