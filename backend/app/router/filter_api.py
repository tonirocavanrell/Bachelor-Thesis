from datetime import datetime
import logging
from typing import List, Optional
from sqlalchemy import asc, exists, func, desc
from sqlmodel import select
from fastapi import APIRouter, Query, status
from sqlalchemy.orm import aliased

from app.config import Settings, get_settings
from app.models.sql_models import DatasetResponse, FilterDatasetResponse, FilterModelResponse, Model, ModelResponse, OtherTag, PipelineTag, Repository, RepositoryTagLink, RepositoryTaskLink, SortField, SortOrder, Tag, Task

from app.db import db
from app.crud import repository_crud

log = logging.getLogger('uvicorn')

settings: Settings = get_settings()
router = APIRouter(prefix="/filter", tags=["Filter"])


@router.get("/models", status_code=status.HTTP_200_OK)
async def filter_models(
    regions: Optional[List[str]] = Query(None),
    licences: Optional[List[str]] = Query(None),
    languages: Optional[List[str]] = Query(None),
    libraries: Optional[List[str]] = Query(None),
    tasks: Optional[List[str]] = Query(None),
    pipeline_tags: Optional[List[PipelineTag]] = Query(None),
    other_tags:     Optional[List[OtherTag]]   = Query(None),
    datasets:       Optional[List[str]]        = Query(None),
    date_min: Optional[datetime] = Query(None),
    date_max: Optional[datetime] = Query(None),
    downloads_min: Optional[int] = Query(None),
    downloads_max: Optional[int] = Query(None),
    likes_min: Optional[int] = Query(None),
    likes_max: Optional[int] = Query(None),
    sort_field: SortField = Query(
        SortField.repository_id,
        description="Field to select the sorting"
    ),
    sort_order: SortOrder = Query(
        SortOrder.asc,
        description="Field to select the sorting order (asc of desc)"
    ),
    limit: int = Query(10, ge=1),  # default to 10 results
    offset: int = Query(0, ge=0),  # default to no offset
) -> FilterModelResponse:
    
    
    # ALIAS REPOTAGLINK
    repo_tag_link_alias_1 = aliased(RepositoryTagLink)
    repo_tag_link_alias_2 = aliased(RepositoryTagLink)
    repo_tag_link_alias_3 = aliased(RepositoryTagLink)
    repo_tag_link_alias_4 = aliased(RepositoryTagLink)
    repo_tag_link_alias_5 = aliased(RepositoryTagLink)
    repo_tag_link_alias_6 = aliased(RepositoryTagLink)
    repo_tag_link_alias_7 = aliased(RepositoryTagLink)
        
    # ALIAS TAG
    tag_alias_1 = aliased(Tag)
    tag_alias_2 = aliased(Tag)
    tag_alias_3 = aliased(Tag)
    tag_alias_4 = aliased(Tag)
    tag_alias_5 = aliased(Tag)
    tag_alias_6 = aliased(Tag)
    tag_alias_7 = aliased(Tag)
        
    # Base query for models
    query = repository_crud.get_models_query_base()
    
    # Filter by date range
    query = repository_crud.filter_by_date(query, date_min, date_max)
    
    # Filter by download range
    query = repository_crud.filter_range(query, "downloads", downloads_min, downloads_max)

    # Filter by likes range
    query = repository_crud.filter_range(query, "likes", likes_min, likes_max)
    
    # Filter by regions
    if regions:
        query = repository_crud.filter_by(repo_tag_link_alias_1, tag_alias_1, 'model', 'region', regions, query)
    
    # Filter by license
    if licences:
        query = repository_crud.filter_by(repo_tag_link_alias_2, tag_alias_2, 'model', 'license', licences, query)
    
    # Filter by language
    if languages:
        query = repository_crud.filter_by(repo_tag_link_alias_3, tag_alias_3, 'model', 'language', languages, query)
        
    # Filter by libraries
    if libraries:
        query = repository_crud.filter_by(repo_tag_link_alias_4, tag_alias_4, 'model', 'library', libraries, query)
    
    # Filter by pipeline tags
    if pipeline_tags:
        query = repository_crud.filter_by(repo_tag_link_alias_5, tag_alias_5, 'model', 'pipeline_tag', pipeline_tags, query)
    
    # Filter by other tags
    if other_tags:
        query = repository_crud.filter_by(repo_tag_link_alias_6, tag_alias_6, 'model', 'other', other_tags, query)
    
    # Filter by datasets
    if datasets:
        query = repository_crud.filter_by(repo_tag_link_alias_7, tag_alias_7, 'model', 'dataset', datasets, query)
    
    # Filter by tasks
    if tasks:
        query = repository_crud.filter_by_tasks(tasks, query)
    
    total_count = await repository_crud.get_total_count(query)
        
    rows = await repository_crud.get_sorted_results(query, sort_field, sort_order, offset, limit)
    
    result_models = FilterModelResponse(
        total_count=total_count,
        list_models=[ModelResponse(**r) for r in rows]
    )
    
    return result_models


@router.get("/datasets", status_code=status.HTTP_200_OK)
async def filter_datasets(
    licences: Optional[List[str]] = Query(None),
    languages: Optional[List[str]] = Query(None),
    libraries: Optional[List[str]] = Query(None),
    disciplines: Optional[List[str]] = Query(None), # Other tags in the database
    task_categories: Optional[List[str]] = Query(None),
    size_categories: Optional[List[str]] = Query(None),
    modalities: Optional[List[str]] = Query(None),
    formats: Optional[List[str]] = Query(None),
    tasks_ids: Optional[List[str]] = Query(None),
    tasks: Optional[List[str]] = Query(None),
    date_min: Optional[datetime] = Query(None),
    date_max: Optional[datetime] = Query(None),
    downloads_min: Optional[int] = Query(None),
    downloads_max: Optional[int] = Query(None),
    likes_min: Optional[int] = Query(None),
    likes_max: Optional[int] = Query(None),
    sort_field: SortField = Query(
        SortField.repository_id,
        description="Field to select the sorting"
    ),
    sort_order: SortOrder = Query(
        SortOrder.asc,
        description="Field to select the sorting order (asc of desc)"
    ),
    limit: int = Query(10, ge=1),  # default to 10 results
    offset: int = Query(0, ge=0),  # default to no offset
)->FilterDatasetResponse:
    
    
    # ALIAS REPOTAGLINK
    repo_tag_link_alias_1 = aliased(RepositoryTagLink)
    repo_tag_link_alias_2 = aliased(RepositoryTagLink)
    repo_tag_link_alias_3 = aliased(RepositoryTagLink)
    repo_tag_link_alias_4 = aliased(RepositoryTagLink)
    repo_tag_link_alias_5 = aliased(RepositoryTagLink)
    repo_tag_link_alias_6 = aliased(RepositoryTagLink)
    repo_tag_link_alias_7 = aliased(RepositoryTagLink)
    repo_tag_link_alias_8 = aliased(RepositoryTagLink)
    repo_tag_link_alias_9 = aliased(RepositoryTagLink)
        
    # ALIAS TAG
    tag_alias_1 = aliased(Tag)
    tag_alias_2 = aliased(Tag)
    tag_alias_3 = aliased(Tag)
    tag_alias_4 = aliased(Tag)
    tag_alias_5 = aliased(Tag)
    tag_alias_6 = aliased(Tag)
    tag_alias_7 = aliased(Tag)
    tag_alias_8 = aliased(Tag)
    tag_alias_9 = aliased(Tag)
        
    # Base query for datasets
    query = repository_crud.get_dataset_query_base()
    
    # Filter by date range
    query = repository_crud.filter_by_date(query, date_min, date_max)
    
    # Filter by download range
    query = repository_crud.filter_range(query, "downloads", downloads_min, downloads_max)

    # Filter by likes range
    query = repository_crud.filter_range(query, "likes", likes_min, likes_max)
    
    # Filter by disciplines
    if disciplines:
        query = repository_crud.filter_by(repo_tag_link_alias_1, tag_alias_1, 'dataset', 'other', disciplines, query)
    
    # Filter by license
    if licences:
        query = repository_crud.filter_by(repo_tag_link_alias_2, tag_alias_2, 'dataset', 'license', licences, query)
    
    # Filter by language
    if languages:
        query = repository_crud.filter_by(repo_tag_link_alias_3, tag_alias_3, 'dataset', 'language', languages, query)
        
    # Filter by libraries
    if libraries:
        query = repository_crud.filter_by(repo_tag_link_alias_4, tag_alias_4, 'dataset', 'library', libraries, query)
    
    # Filter by task categories
    if task_categories:
        query = repository_crud.filter_by(repo_tag_link_alias_5, tag_alias_5, 'dataset', 'task_categories', task_categories, query)
    
    # Filter by size category
    if size_categories:
        query = repository_crud.filter_by(repo_tag_link_alias_6, tag_alias_6, 'dataset', 'size_categories', size_categories, query)
    
    # Filter by modalities
    if modalities:
        query = repository_crud.filter_by(repo_tag_link_alias_7, tag_alias_7, 'dataset', 'modality', modalities, query)
    
    # Filter by formats
    if formats:
        query = repository_crud.filter_by(repo_tag_link_alias_8, tag_alias_8, 'dataset', 'format', formats, query)
    
    # Filter by tasks_ids
    if tasks_ids:
        query = repository_crud.filter_by(repo_tag_link_alias_9, tag_alias_9, 'dataset', 'tasks_ids', tasks_ids, query)
    
    # Filter by tasks
    if tasks:
        query = repository_crud.filter_by_tasks(tasks, query)
    
    
    total_count = await repository_crud.get_total_count(query)
        
    rows = await repository_crud.get_sorted_results(query, sort_field, sort_order, offset, limit)
    
    result_models = FilterDatasetResponse(
        total_count=total_count,
        list_datasets=[DatasetResponse(**r) for r in rows]
    )
    
    return result_models
