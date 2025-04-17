


import logging
from typing import List, Optional
from sqlalchemy import asc, distinct, exists, func
from sqlmodel import select
from fastapi import APIRouter, Query, status
from sqlalchemy.orm import aliased

from app.config import Settings, get_settings
from app.models.repository import Dataset, DatasetResponse, Model, ModelResponse, Repository, RepositoryTagLink, RepositoryTaskLink, Tag, Task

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
    limit: int = Query(10, ge=1),  # default to 10 results
    offset: int = Query(0, ge=0),  # default to no offset
)->List[ModelResponse]:
    
    
    # ALIAS REPOTAGLINK
    repo_tag_link_alias_1 = aliased(RepositoryTagLink)
    repo_tag_link_alias_2 = aliased(RepositoryTagLink)
    repo_tag_link_alias_3 = aliased(RepositoryTagLink)
    repo_tag_link_alias_4 = aliased(RepositoryTagLink)
    
    # ALIAS REPOTASKLINK
    repo_task_link_alias_1 = aliased(RepositoryTaskLink)
    
    # ALIAS TAG
    tag_alias_1 = aliased(Tag)
    tag_alias_2 = aliased(Tag)
    tag_alias_3 = aliased(Tag)
    tag_alias_4 = aliased(Tag)
    
    # ALIAS TASK
    task_alias_1 = aliased(Task)
    
    query = select(Model).join(Repository).where(Repository.repository_type == "model").distinct()
    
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
        # query = (
        #     query.join(repo_tag_link_alias_2, repo_tag_link_alias_2.repository_id == Repository.repository_id)
        #     .join(tag_alias_2, tag_alias_2.id == repo_tag_link_alias_2.tag_id)
        #     .where(tag_alias_2.category_name == "license", tag_alias_2.value.in_(license))
        #     .group_by(Model)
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
    if languages:
        # query = (
        #     query.join(repo_tag_link_alias_3, repo_tag_link_alias_3.repository_id == Repository.repository_id)
        #     .join(tag_alias_3, tag_alias_3.id == repo_tag_link_alias_3.tag_id)
        #     .where(tag_alias_3.category_name == "language", tag_alias_3.value.in_(language))
        #     .group_by(Model)
        #     .having(func.count(distinct(tag_alias_3.id)) == len(language))
        # )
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
        # query = (
        #     query.join(repo_tag_link_alias_4, repo_tag_link_alias_4.repository_id == Repository.repository_id)
        #     .join(tag_alias_4, tag_alias_4.id == repo_tag_link_alias_4.tag_id)
        #     .where(tag_alias_4.category_name == "library", tag_alias_4.value.in_(libraries))
        #     .group_by(Model)
        #     .having(func.count(distinct(tag_alias_4.id)) == len(libraries))
        # )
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
        
    # Filter by tasks
    if tasks:
        # query = (
        #     query.join(repo_task_link_alias_1, repo_task_link_alias_1.repository_id == Repository.repository_id)
        #     .join(task_alias_1, task_alias_1.task_id == repo_task_link_alias_1.task_id)
        #     .where(task_alias_1.name.in_(tasks))
        #     .group_by(Model)
        #     .having(func.count(distinct(task_alias_1.task_id)) == len(tasks))
        # )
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
    
    query = (query.order_by(asc(Model.repository_id)))
    
    result = await db.session.execute(query.offset(offset).limit(limit))
    
    models = result.scalars().all()
    return models


@router.get("/datasets", status_code=status.HTTP_200_OK)
async def filter_datasets(
    region: Optional[List[str]] = Query(None),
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
    
    if region:
        query = (
            query.join(repo_tag_link_alias_1, repo_tag_link_alias_1.repository_id == Repository.repository_id)
            .join(tag_alias_1, tag_alias_1.id == repo_tag_link_alias_1.tag_id)
            .where(tag_alias_1.category_name == "region", tag_alias_1.value.in_(region))
            .group_by(Dataset)
            .having(func.count(distinct(tag_alias_1.id)) == len(region))
        )
    
    # Filter by license
    if license:
        query = (
            query.join(repo_tag_link_alias_2, repo_tag_link_alias_2.repository_id == Repository.repository_id)
            .join(tag_alias_2, tag_alias_2.id == repo_tag_link_alias_2.tag_id)
            .where(tag_alias_2.category_name == "license", tag_alias_2.value.in_(license))
            .group_by(Dataset)
            .having(func.count(distinct(tag_alias_2.id)) == len(license))
        )
    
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

