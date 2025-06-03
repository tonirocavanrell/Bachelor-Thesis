from datetime import datetime
import logging
from typing import Dict, List, Optional
from fastapi.responses import StreamingResponse
from sqlalchemy import asc, exists, func, desc
from sqlmodel import select
from fastapi import APIRouter, Query, status
from sqlalchemy.orm import aliased

from app.config import Settings, get_settings
from app.models.sql_models import DatasetResponse, FilterDatasetResponse, FilterModelResponse, Model, ModelResponse, OtherTag, PipelineTag, Repository, RepositoryTagLink, RepositoryTaskLink, SortField, SortOrder, Tag, Task, TaskGroup

from app.db import db
from app.dao import repository_dao
from app.service import repository_service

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
    query = repository_dao.get_models_query_base()
    
    # Filter by date range
    query = repository_dao.filter_by_date(query, date_min, date_max)
    
    # Filter by download range
    query = repository_dao.filter_range(query, "downloads", downloads_min, downloads_max)

    # Filter by likes range
    query = repository_dao.filter_range(query, "likes", likes_min, likes_max)
    
    # Filter by regions
    if regions:
        query = repository_dao.add_filter(repo_tag_link_alias_1, tag_alias_1, 'model', 'region', regions, query)
    
    # Filter by license
    if licences:
        query = repository_dao.add_filter(repo_tag_link_alias_2, tag_alias_2, 'model', 'license', licences, query)
    
    # Filter by language
    if languages:
        query = repository_dao.add_filter(repo_tag_link_alias_3, tag_alias_3, 'model', 'language', languages, query)
        
    # Filter by libraries
    if libraries:
        query = repository_dao.add_filter(repo_tag_link_alias_4, tag_alias_4, 'model', 'library', libraries, query)
    
    # Filter by pipeline tags
    if pipeline_tags:
        query = repository_dao.add_filter(repo_tag_link_alias_5, tag_alias_5, 'model', 'pipeline_tag', pipeline_tags, query)
    
    # Filter by other tags
    if other_tags:
        query = repository_dao.add_filter(repo_tag_link_alias_6, tag_alias_6, 'model', 'other', other_tags, query)
    
    # Filter by datasets
    if datasets:
        query = repository_dao.add_filter(repo_tag_link_alias_7, tag_alias_7, 'model', 'dataset', datasets, query)
    
    # Filter by tasks
    if tasks:
        query = repository_dao.filter_by_tasks(tasks, query)
    
    total_count = await repository_dao.get_total_count(query)

    query = repository_dao.add_sorting(query, sort_field, sort_order)
    query = repository_dao.add_limit(query, offset=offset, limit=limit)
    
    rows = await repository_dao.get_rows_from_query(query)
    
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
    query = repository_dao.get_dataset_query_base()
    
    # Filter by date range
    query = repository_dao.filter_by_date(query, date_min, date_max)
    
    # Filter by download range
    query = repository_dao.filter_range(query, "downloads", downloads_min, downloads_max)

    # Filter by likes range
    query = repository_dao.filter_range(query, "likes", likes_min, likes_max)
    
    # Filter by disciplines
    if disciplines:
        query = repository_dao.add_filter(repo_tag_link_alias_1, tag_alias_1, 'dataset', 'other', disciplines, query)
    
    # Filter by license
    if licences:
        query = repository_dao.add_filter(repo_tag_link_alias_2, tag_alias_2, 'dataset', 'license', licences, query)
    
    # Filter by language
    if languages:
        query = repository_dao.add_filter(repo_tag_link_alias_3, tag_alias_3, 'dataset', 'language', languages, query)
        
    # Filter by libraries
    if libraries:
        query = repository_dao.add_filter(repo_tag_link_alias_4, tag_alias_4, 'dataset', 'library', libraries, query)
    
    # Filter by task categories
    if task_categories:
        query = repository_dao.add_filter(repo_tag_link_alias_5, tag_alias_5, 'dataset', 'task_categories', task_categories, query)
    
    # Filter by size category
    if size_categories:
        query = repository_dao.add_filter(repo_tag_link_alias_6, tag_alias_6, 'dataset', 'size_categories', size_categories, query)
    
    # Filter by modalities
    if modalities:
        query = repository_dao.add_filter(repo_tag_link_alias_7, tag_alias_7, 'dataset', 'modality', modalities, query)
    
    # Filter by formats
    if formats:
        query = repository_dao.add_filter(repo_tag_link_alias_8, tag_alias_8, 'dataset', 'format', formats, query)
    
    # Filter by tasks_ids
    if tasks_ids:
        query = repository_dao.add_filter(repo_tag_link_alias_9, tag_alias_9, 'dataset', 'tasks_ids', tasks_ids, query)
    
    # Filter by tasks
    if tasks:
        query = repository_dao.filter_by_tasks(tasks, query)
    
    
    total_count = await repository_dao.get_total_count(query)
        
    query = repository_dao.add_sorting(query, sort_field, sort_order)
    query = repository_dao.add_limit(query, offset=offset, limit=limit)
    
    rows = await repository_dao.get_rows_from_query(query)
    
    result_models = FilterDatasetResponse(
        total_count=total_count,
        list_datasets=[DatasetResponse(**r) for r in rows]
    )
    
    return result_models


@router.get("/models/export_csv", status_code=status.HTTP_200_OK)
async def export_csv_models(
    regions:       Optional[List[str]]       = Query(None),
    licences:      Optional[List[str]]       = Query(None),
    languages:     Optional[List[str]]       = Query(None),
    libraries:     Optional[List[str]]       = Query(None),
    tasks:         Optional[List[str]]       = Query(None),
    pipeline_tags: Optional[List[str]]       = Query(None),
    other_tags:    Optional[List[str]]       = Query(None),
    datasets:      Optional[List[str]]       = Query(None),
    date_min:      Optional[datetime]        = Query(None),
    date_max:      Optional[datetime]        = Query(None),
    downloads_min: Optional[int]             = Query(None),
    downloads_max: Optional[int]             = Query(None),
    likes_min:     Optional[int]             = Query(None),
    likes_max:     Optional[int]             = Query(None),
    sort_field:    SortField  = Query(
        SortField.repository_id,
        description="Field to sort by",
    ),
    sort_order:    SortOrder  = Query(
        SortOrder.asc,
        description="Sort order (asc or desc)",
    ),
) -> StreamingResponse:
    """
    Streams a CSV where each row is one unique (model_id, SE Task),
    and `all_tags` is a semicolon-separated list of every tag for that model.
    """
    # 1) Get base query
    base_query = repository_service.build_model_query(regions, licences, languages, libraries,
                            tasks, pipeline_tags, other_tags, datasets,
                            date_min, date_max, downloads_min, downloads_max,
                            likes_min, likes_max, sort_field, sort_order)
    
    # 2) base_query returns now Model.repository_id, Model.model_id, Model.size, Repository.downloads, Repository.likes, Repository.created_at
    #      • JOIN RepositoryTaskLink → Task  (every model has exactly one “SE Task” link)
    #      • OUTER JOIN RepositoryTagLink → Tag (to grab zero‐or‐more tags)
    
    repo = Repository
    m   = Model
    rtl = RepositoryTaskLink
    tas = Task
    rtag = RepositoryTagLink
    tg   = Tag

    # Step‐A: Convert “base_query” into a subquery, then select from it,
    #         and immediately join to (RepositoryTaskLink, Task, RepositoryTagLink, Tag).
    #
    # We use .lateral or subquery approach to avoid re-introducing filters; but in SQLModel/SQLAlchemy
    # you can also just keep “base_query” as-is and do:
    #      base_query.join(...) .with_only_columns([...])
    #
    # For clarity, we’ll reuse base_query directly and add the joins. In SQLModel you can simply do:
    #
    query_with_joins = (
        base_query
        # JOIN to RepositoryTaskLink → Task
        .join(rtl, rtl.repository_id == m.repository_id)
        .join(tas, tas.task_id          == rtl.task_id)
        # OUTER JOIN to RepositoryTagLink → Tag
        .outerjoin(rtag, rtag.repository_id == m.repository_id)
        .outerjoin(tg,   tg.id          == rtag.tag_id)
        # Only select exactly three columns: model_id, se_task, tag_name
        .with_only_columns(
                m.model_id.label("model_id"),
                tas.name.label("se_task"),
                tas.activity.label("se_activity"),
                rtl.reasoning.label("reasoning"),
                tg.category_name.label("tag_category"),
                tg.value.label("tag_name"),
                repo.created_at.label("created_at"),
                repo.downloads.label("downloads"),
                repo.likes.label("likes")
        )
    )

    # ─────────────────────────────────────────────────────────────────────────────
    # 4) Execute that SELECT. We’ll get rows like:
    #       ("bert-base-uncased", "Text_Classification", "transformers")
    #       ("bert-base-uncased", "Text_Classification", "huggingface")
    #       ("bert-base-uncased", "Text_Classification", None)   <-- if no tags
    #       ("gpt4all-13b",       "Question_Answering",   "quantization")
    #       …
    #
    raw_rows = await repository_dao.get_rows_from_query(query_with_joins)
    # ─────────────────────────────────────────────────────────────────────────────

    # ─────────────────────────────────────────────────────────────────────────────
    # 5) Group by (model_id, se_task) in Python and collect a set of tag_name per group.
    grouped: dict[tuple[str, str, str, str, datetime, int, int], set[str]] = {}
    for row in raw_rows:
        model_id     = row["model_id"]
        se_task      = row["se_task"]
        se_activity  = row["se_activity"]
        reasoning    = row["reasoning"] or ""
        tag_category = row["tag_category"]
        tag_name     = row["tag_name"]
        created_at   = row["created_at"]
        downloads    = row["downloads"]
        likes        = row["likes"]

        key = (model_id, se_task, se_activity, reasoning, created_at, downloads, likes)
        if key not in grouped:
            grouped[key] = set()

        if tag_name and tag_category:
            # Combine them as "category:value"
            combined = f"{tag_category}:{tag_name}"
            grouped[key].add(combined)
            
    return StreamingResponse(
        content=repository_service.csv_generator(grouped),
        media_type="text/csv",
        headers={
            "Content-Disposition": 'attachment; filename="models_with_tasks_and_tags.csv"'
        },
    )

@router.get("/task-filterable")
async def get_task_filters() -> List[TaskGroup]:
    rows = await repository_dao.get_task_filters()
    # rows tiene elementos (actividad, nombre)

    groups: dict[str, list[str]] = {}
    for activity, name in rows:
        key = activity or "No category"
        groups.setdefault(key, []).append(name)

    task_groups: list[TaskGroup] = []
    for activity, names in groups.items():
        names.sort()
        task_groups.append(TaskGroup(name=activity, chips=names))

    return task_groups