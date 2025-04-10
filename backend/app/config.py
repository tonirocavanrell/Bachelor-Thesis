import os
import logging
from  functools import lru_cache
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator, ConfigDict

log = logging.getLogger('uvicorn')

class Settings(BaseSettings):
    
    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    SWAGGER_TITLE: str = 'ML-AssetetSelection API'
    version: str = '0.1.0'

    db_user: str = Field(default="mlasset", env="POSTGRES_USER")
    db_password: str = Field(default="mlasset", env="POSTGRES_PASSWORD")
    db_host: str = Field(default="localhost", env="DB_HOST")
    db_port: int = Field(default=5432, env="DB_PORT")
    db_name: str = Field(default="mlasset", env="POSTGRES_DB")
    db_url: Optional[str] = Field(default=None, env="DATABASE_URL")

    @field_validator("db_url", mode="before")
    def set_db_url(cls, v, info):
        if v is not None:
            return v
        values = info.data
        # assegurem que els altres valors s'han llegit
        db_user = values.get("db_user", "mlasset")
        db_password = values.get("db_password", "mlasset")
        db_host = values.get("db_host", "db")
        db_port = values.get("db_port", 5432)
        db_name = values.get("db_name", "mlasset")
        return f"postgresql+asyncpg://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

    # Table names
    tag_table: str = os.getenv('TAG_TABLE', 'tag')
    repository_table: str = os.getenv('REPOSITORY_TABLE', 'repository')
    repository_tag_link_table: str = os.getenv('REPOSITORY_TAG_TABLE', 'repository_tag_link')
    repository_task_link_table: str = os.getenv('REPOSITORY_TASK_TABLE', 'repository_task_link')
    task_table: str = os.getenv('TASK_TABLE', 'task')
    model_table: str = os.getenv('MODEL_TABLE', 'model')
    dataset_table: str = os.getenv('DATASET_TABLE', 'dataset')

@lru_cache
def get_settings():
    log.info('Loading config settings from the environment...')
    return Settings()