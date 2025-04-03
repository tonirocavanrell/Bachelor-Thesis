import os
import logging
from  functools import lru_cache
from pydantic_settings import BaseSettings

log = logging.getLogger('uvicorn')

class Settings(BaseSettings):
    SWAGGER_TITLE: str = 'ML-AssetetSelection API'
    version: str = '0.1.0'
    
    # Database
    db_user: str = os.getenv('DB_USER', 'mariadbetemp')
    db_password: str = os.getenv('DB_PASSWORD', 'mariadbetemp')
    db_host: str = os.getenv('DB_HOST', 'localhost')
    db_port: int = os.getenv('DB_PORT', '3306')
    db_name: str = os.getenv('DB_NAME', 'mariadbtemp')
    
    @property
    def db_url(self) -> str:
        return f"mariadb+aiomysql://{self.db_user}:{self.db_password}@localhost:{self.db_port}/{self.db_name}"

    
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