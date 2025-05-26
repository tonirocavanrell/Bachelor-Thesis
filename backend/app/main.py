from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings, get_settings
from app.db import db
from app.router import filter_api, search_api
from app.scheduler import start_scheduler

settings: Settings = get_settings()

def init_app():
    db.init()
    
    app = FastAPI(
        title=settings.SWAGGER_TITLE,
        version=settings.version
    )
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[ "*" ], 
        allow_methods=["*"],
        allow_headers=[ "Content-Type", "Authorization" ],
        allow_credentials=True,
    )
    
    @app.on_event("startup")
    async def startup():
        await db.create_all()
        await start_scheduler()
        
    app.include_router(filter_api.router)
    app.include_router(search_api.router)
    return app

app = init_app()
