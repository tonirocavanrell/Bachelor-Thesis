from fastapi import FastAPI
from sqlmodel import SQLModel, create_engine
from contextlib import asynccontextmanager

from backend.app.config import Settings, get_settings
from backend.app.db import db
from backend.app.router import filter_api, search_api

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
