import os
import logging
from  functools import lru_cache
from pydantic_settings import BaseSettings

log = logging.getLogger('uvicorn')

class Settings(BaseSettings):
    # Database
    db_user: str = os.getenv('DB_USER')
    db_password: str = os.getenv('DB_PASSWORD')
    db_host: str = os.getenv('DB_HOST')
    db_port: int = os.getenv('DB_PORT')
    db_name: str = os.getenv('DB_NAME')
    
    @property
    def db_url(self) -> str:
        return f"mariadb+pymysql://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"

    
    # Table names
    tag_table: str = os.getenv('TAG_TABLE', 'tag')
    tag_category_table: str = os.getenv('TAG_CATEGORY_TABLE', 'tag_category')
    repository_table: str = os.getenv('REPOSITORY_TABLE', 'repository')
    model_table: str = os.getenv('MODEL_TABLE', 'model')
    dataset_table: str = os.getenv('DATASET_TABLE', 'dataset')
    
@lru_cache
def get_settings():
    log.info('Loading config settings from the environment...')
    return Settings()