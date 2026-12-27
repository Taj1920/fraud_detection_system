from pydantic_settings import BaseSettings,SettingsConfigDict
from pydantic import SecretStr
from pathlib import Path
from typing import ClassVar

class Settings(BaseSettings):
    #kafka variables
    kafka_bootstrap_servers : str = "kafka server"

    topic_name :str = "transactions"

    output_topic :str = "prediction_results"

    group_id: str = "fraud_group"

    cluster_id:str = "your_cluster_id"

    stream_delay:float = 0.5
    
    #mysql- database

    db_host : str = "db-host-name"
    db_user : str = "user_name"
    db_password : str = SecretStr.get_secret_value
    db_name : str  = "db_name"
    db_port : int = 3306

    #root path
    ROOT : ClassVar[Path] =  Path(__file__).resolve().parents[3]

    #mlflow

    mlflow_experiment_name:str = "fraud_detection_system_docker"
    
    mlflow_model_name: str = "fraud_detection_model"

    mlflow_tracking_uri: str = "sqlite:///mlflow.db"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()