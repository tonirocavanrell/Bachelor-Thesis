import os
import logging
from  functools import lru_cache
from pydantic_settings import BaseSettings

log = logging.getLogger('uvicorn')

class Settings(BaseSettings):
    SWAGGER_TITLE: str = 'ML-AssetetSelection API'
    version: str = '0.1.0'
    
    db_user: str
    db_password: str
    db_host: str
    db_port: int
    db_name: str
    db_url: str

    class Config:
        env_file = ".env"
        fields = {
            "db_user": {"env": "POSTGRES_USER"},
            "db_password": {"env": "POSTGRES_PASSWORD"},
            "db_host": {"env": "DB_HOST"},
            "db_port": {"env": "DB_PORT"},
            "db_name": {"env": "POSTGRES_DB"},
            "db_url": {"env": "DATABASE_URL"},
        }

    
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