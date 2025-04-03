import logging
from typing import List, Optional
from sqlalchemy import asc, func
from sqlmodel import Session, select
from fastapi import APIRouter, Query, status
from sqlalchemy.orm import aliased

from backend.app.config import Settings, get_settings
from backend.app.models.repository import Dataset, DatasetResponse, Model, ModelResponse, Repository

from backend.app.db import db


log = logging.getLogger('uvicorn')

settings: Settings = get_settings()
router = APIRouter(prefix="/search", tags=["Search"])

@router.get("/models", status_code=status.HTTP_200_OK)
async def search_by_name(
    model_id: str,
    limit: int = Query(10, ge=1),  # default to 10 results
    offset: int = Query(0, ge=0),  # default to no offset
) ->List[ModelResponse]:
    query = select(Model).where(Model.model_id.contains(model_id))
    
    # Execute the query
    result = await db.session.execute(query.offset(offset).limit(limit))
    
    # Fetch and return the results
    models = result.scalars().all()
    return models

@router.get("/datasets", status_code=status.HTTP_200_OK)
async def search_by_name(
    dataset_id: str,
    limit: int = Query(10, ge=1),  # default to 10 results
    offset: int = Query(0, ge=0),  # default to no offset
) ->List[DatasetResponse]:
    query = select(Dataset).where(Dataset.dataset_id.contains(dataset_id))
    
    # Execute the query
    result = await db.session.execute(query.offset(offset).limit(limit))
    
    # Fetch and return the results
    models = result.scalars().all()
    return models