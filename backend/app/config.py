import os
import logging
from  functools import lru_cache
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator

log = logging.getLogger('uvicorn')
class Settings(BaseSettings):

    SWAGGER_TITLE: str = 'ML-AssetetSelection API'
    version: str = '0.1.0'

    db_user: str = os.getenv("POSTGRES_USER", "mlasset")
    db_password: str = os.getenv("POSTGRES_PASSWORD", "mlasset")
    db_host: str = os.getenv("DB_HOST", "db")
    db_port: int = os.getenv("DB_PORT", "5432")
    db_name: str = os.getenv("POSTGRES_DB", "mlasset")
    # db_url: str = f"postgresql+asyncpg://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
    db_url: str = "postgresql+asyncpg://db_user:fLfMeJ0EsRP4bs@db:5432/mlasset_selection_db"
    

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