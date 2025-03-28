from sqlmodel import create_engine
from backend.app.config import Settings, get_settings


settings: Settings = get_settings()

print(settings.db_url)

engine = create_engine(settings.db_url, echo = True)