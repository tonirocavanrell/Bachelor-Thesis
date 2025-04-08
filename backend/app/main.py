from fastapi import FastAPI

from app.config import Settings, get_settings
from app.db import db
from app.router import filter_api, search_api

settings: Settings = get_settings()

def init_app():
    db.init()
    
    app = FastAPI(
        title=settings.SWAGGER_TITLE,
        version=settings.version
    )
    
    @app.on_event("startup")
    async def startup():
        await db.create_all()
        
    app.include_router(filter_api.router)
    app.include_router(search_api.router)
    return app

app = init_app()
