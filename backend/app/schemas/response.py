from pydantic import BaseModel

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