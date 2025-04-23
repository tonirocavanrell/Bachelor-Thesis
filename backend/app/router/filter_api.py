


from datetime import datetime, time
import logging
from typing import List, Optional
from sqlalchemy import asc, distinct, exists, func, desc
from sqlmodel import select
from fastapi import APIRouter, Query, status
from sqlalchemy.orm import aliased

from app.config import Settings, get_settings
from app.models.sql_models import Dataset, DatasetResponse, FilterModelResponse, Model, ModelResponse, OtherTag, PipelineTag, Repository, RepositoryTagLink, RepositoryTaskLink, SortField, SortOrder, Tag, Task

from app.db import db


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
    
    # ALIAS REPOTASKLINK
    repo_task_link_alias_1 = aliased(RepositoryTaskLink)
    
    # ALIAS TAG
    tag_alias_1 = aliased(Tag)
    tag_alias_2 = aliased(Tag)
    tag_alias_3 = aliased(Tag)
    tag_alias_4 = aliased(Tag)
    tag_alias_5 = aliased(Tag)
    tag_alias_6 = aliased(Tag)
    tag_alias_7 = aliased(Tag)
    
    # ALIAS TASK
    task_alias_1 = aliased(Task)
    
    query = select(Model.repository_id, Model.model_id, Model.size,
                   Repository.downloads, Repository.likes, Repository.created_at).join(Repository).where(Repository.repository_type == "model")
    
    if date_min is not None:
        dt_start = date_min.replace(hour=00, minute=00, second=00, microsecond=000000)
        query = query.where(Repository.created_at >= dt_start)
    if date_max is not None:
        dt_end = date_max.replace(hour=23, minute=59, second=59, microsecond=999999)
        query = query.where(Repository.created_at <= dt_end)
        
    if downloads_min is not None:
        query = query.where(Repository.downloads >= downloads_min)
    if downloads_max is not None:
        query = query.where(Repository.downloads <= downloads_max)

    if likes_min is not None:
        query = query.where(Repository.likes >= likes_min)
    if likes_max is not None:
        query = query.where(Repository.likes <= likes_max)
    
    if regions:
        for region in regions:
            subq = (
                select(1)
                .select_from(repo_tag_link_alias_1)
                .join(tag_alias_1, tag_alias_1.id == repo_tag_link_alias_1.tag_id)
                .where(
                    repo_tag_link_alias_1.repository_id == Repository.repository_id,
                    tag_alias_1.category_name == "region",
                    tag_alias_1.value == region
                )
            )
            query = query.where(exists(subq))
    
    # Filter by license
    if licences:
        subq = (
            select(1)
            .select_from(repo_tag_link_alias_2)
            .join(tag_alias_2, tag_alias_2.id == repo_tag_link_alias_2.tag_id)
            .where(
                repo_tag_link_alias_2.repository_id == Repository.repository_id,
                tag_alias_2.category_name == "license",
                tag_alias_2.value == license
            )
        )
        query = query.where(exists(subq))
    
    # Filter by language
    if languages:
        for language in languages:
            subq = (
                select(1)
                .select_from(repo_tag_link_alias_3)
                .join(tag_alias_3, tag_alias_3.id == repo_tag_link_alias_3.tag_id)
                .where(
                    repo_tag_link_alias_3.repository_id == Repository.repository_id,
                    tag_alias_3.category_name == "language",
                    tag_alias_3.value == language
                )
            )
            query = query.where(exists(subq))
        
    # Filter by libraries
    if libraries:
        for library in libraries:
            subq = (
                select(1)
                .select_from(repo_tag_link_alias_4)
                .join(tag_alias_4, tag_alias_4.id == repo_tag_link_alias_4.tag_id)
                .where(
                    repo_tag_link_alias_4.repository_id == Repository.repository_id,
                    tag_alias_4.category_name == "library",
                    tag_alias_4.value == library
                )
            )
            query = query.where(exists(subq))
            
    if pipeline_tags:
        for ptag in pipeline_tags:
            sub = (
                select(1)
                .select_from(repo_tag_link_alias_5)
                .join(tag_alias_5, tag_alias_5.id == repo_tag_link_alias_5.tag_id)
                .where(
                    repo_tag_link_alias_5.repository_id == Repository.repository_id,
                    tag_alias_5.category_name == "pipeline_tag",
                    tag_alias_5.value == ptag.value          # Enum -> str
                )
            )
            query = query.where(exists(sub))
            
    if other_tags:
        for otag in other_tags:
            sub = (
                select(1)
                .select_from(repo_tag_link_alias_6)
                .join(tag_alias_6, tag_alias_6.id == repo_tag_link_alias_6.tag_id)
                .where(
                    repo_tag_link_alias_6.repository_id == Repository.repository_id,
                    tag_alias_6.category_name == "other",
                    tag_alias_6.value == otag.value
                )
            )
            query = query.where(exists(sub))
            
    if datasets:
        for dname in datasets:
            sub = (
                select(1)
                .select_from(repo_tag_link_alias_7)          # or RepositoryDatasetLink
                .join(tag_alias_7, tag_alias_7.id == repo_tag_link_alias_7.tag_id)
                .where(
                    repo_tag_link_alias_7.repository_id == Repository.repository_id,
                    tag_alias_7.category_name == "dataset",
                    tag_alias_7.value == dname
                )
            )
            query = query.where(exists(sub))
        
    # Filter by tasks
    if tasks:
        for task_name in tasks:
            subq = (
                select(1)
                .select_from(repo_task_link_alias_1)
                .join(task_alias_1, task_alias_1.task_id == repo_task_link_alias_1.task_id)
                .where(
                    repo_task_link_alias_1.repository_id == Repository.repository_id,
                    task_alias_1.name == task_name
                )
            )
            query = query.where(exists(subq))
    
    count_query = select(func.count(Model.model_id)).select_from(query.subquery())
    total_count_res = await db.session.execute(count_query)
    total_count = total_count_res.scalar_one()
    
    column = getattr(Repository, sort_field.value)
    query = query.order_by( asc(column) if sort_order == SortOrder.asc else desc(column) )
        
    result = await db.session.execute(query.offset(offset).limit(limit))
    
    rows = result.mappings().all()
    
    result_models = FilterModelResponse(
        total_count=total_count,
        list_models=[ModelResponse(**r) for r in rows]
    )
    
    return result_models


@router.get("/datasets", status_code=status.HTTP_200_OK)
async def filter_datasets(
    regions: Optional[List[str]] = Query(None),
    license: Optional[List[str]] = Query(None),
    language: Optional[List[str]] = Query(None),
    library: Optional[List[str]] = Query(None),
    tasks: Optional[List[str]] = Query(None),
    limit: int = Query(10, ge=1),  # default to 10 results
    offset: int = Query(0, ge=0),  # default to no offset
)->List[DatasetResponse]:
    
    
    # ALIAS REPOTAGLINK
    repo_tag_link_alias_1 = aliased(RepositoryTagLink)
    repo_tag_link_alias_2 = aliased(RepositoryTagLink)
    repo_tag_link_alias_3 = aliased(RepositoryTagLink)
    repo_tag_link_alias_4 = aliased(RepositoryTagLink)
    
    # ALIAS TAG
    
    tag_alias_1 = aliased(Tag)
    tag_alias_2 = aliased(Tag)
    tag_alias_3 = aliased(Tag)
    tag_alias_4 = aliased(Tag)
    
    # Base query for datasets
    query = select(Dataset).join(Repository).where(Repository.repository_type == "dataset").distinct()
    
    if regions:
        # query = (
        #     query.join(repo_tag_link_alias_1, repo_tag_link_alias_1.repository_id == Repository.repository_id)
        #     .join(tag_alias_1, tag_alias_1.id == repo_tag_link_alias_1.tag_id)
        #     .where(tag_alias_1.category_name == "region", tag_alias_1.value.in_(region))
        #     .group_by(Dataset)
        #     .having(func.count(distinct(tag_alias_1.id)) == len(region))
        # )
        
        for region in regions:
            subq = (
                select(1)
                .select_from(repo_tag_link_alias_1)
                .join(tag_alias_1, tag_alias_1.id == repo_tag_link_alias_1.tag_id)
                .where(
                    repo_tag_link_alias_1.repository_id == Repository.repository_id,
                    tag_alias_1.category_name == "region",
                    tag_alias_1.value == region
                )
            )
            query = query.where(exists(subq))
    
    # Filter by license
    if license:
        # query = (
        #     query.join(repo_tag_link_alias_2, repo_tag_link_alias_2.repository_id == Repository.repository_id)
        #     .join(tag_alias_2, tag_alias_2.id == repo_tag_link_alias_2.tag_id)
        #     .where(tag_alias_2.category_name == "license", tag_alias_2.value.in_(license))
        #     .group_by(Dataset)
        #     .having(func.count(distinct(tag_alias_2.id)) == len(license))
        # )
        subq = (
            select(1)
            .select_from(repo_tag_link_alias_2)
            .join(tag_alias_2, tag_alias_2.id == repo_tag_link_alias_2.tag_id)
            .where(
                repo_tag_link_alias_2.repository_id == Repository.repository_id,
                tag_alias_2.category_name == "license",
                tag_alias_2.value == license
            )
        )
        query = query.where(exists(subq))
    
    # Filter by language
    if language:
        query = (
            query.join(repo_tag_link_alias_3, repo_tag_link_alias_3.repository_id == Repository.repository_id)
            .join(tag_alias_3, tag_alias_3.id == repo_tag_link_alias_3.tag_id)
            .where(tag_alias_3.category_name == "language", tag_alias_3.value.in_(language))
            .group_by(Dataset)
            .having(func.count(distinct(tag_alias_3.id)) == len(language))
        )
        
    # Filter by library
    if library:
        query = (
            query.join(repo_tag_link_alias_4, repo_tag_link_alias_4.repository_id == Repository.repository_id)
            .join(tag_alias_4, tag_alias_4.id == repo_tag_link_alias_4.tag_id)
            .where(tag_alias_4.category_name == "library", tag_alias_4.value.in_(library))
            .group_by(Dataset)
            .having(func.count(distinct(tag_alias_4.id)) == len(library))
        )
        
    # Filter by tasks
    if tasks:
        query = (
            query.join(RepositoryTaskLink, RepositoryTaskLink.repository_id == Repository.repository_id)
            .join(Task, Task.task_id == RepositoryTaskLink.task_id)
            .where(Task.name.in_(library))
            .group_by(Dataset)
            .having(func.count(distinct(Task.task_id)) == len(tasks))
        )
    
    query = (query.order_by(asc(Dataset.repository_id)))
    
    result = await db.session.execute(query.offset(offset).limit(limit))
    
    datasets = result.scalars().all()
    return datasets

