from collections import defaultdict
from datetime import datetime
import logging
from typing import Dict, List, Optional
from fastapi.responses import StreamingResponse
from fastapi import APIRouter, Query, status
from sqlalchemy.orm import aliased

from app.config import Settings, get_settings
from app.models.sql_models import CategoryFilter, Dataset, DatasetResponse, FilterDatasetResponse, FilterModelResponse, Model, ModelResponse, Repository, RepositoryTagLink, RepositoryTaskLink, RepositoryTypeEnum, SortField, SortOrder, Tag, Task, TaskGroup, TaskWithReasoning

from app.dao import repository_dao
from app.service import repository_service
from app.db import db

log = logging.getLogger('uvicorn')

settings: Settings = get_settings()
router = APIRouter(prefix="/filter", tags=["Filter"])


@router.get("/models", status_code=status.HTTP_200_OK)
async def filter_models(
    search_text: Optional[str] = Query(None, description="Search text to filter models by name"),
    regions: Optional[List[str]] = Query(None),
    licences: Optional[List[str]] = Query(None),
    languages: Optional[List[str]] = Query(None),
    libraries: Optional[List[str]] = Query(None),
    tasks: Optional[List[str]] = Query(None),
    pipeline_tags: Optional[List[str]] = Query(None),
    other_tags: Optional[List[str]] = Query(None),
    datasets: Optional[List[str]] = Query(None),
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

    # Base query for models
    query = repository_service.build_model_query(search_text, regions, licences, languages, libraries,
                            tasks, pipeline_tags, other_tags, datasets,
                            date_min, date_max, downloads_min, downloads_max,
                            likes_min, likes_max, sort_field, sort_order)

    total_count = await repository_dao.get_total_count(query)

    query = repository_dao.add_limit(query, offset=offset, limit=limit)

    rows = await repository_dao.get_rows_from_query(query)
    
    repo_ids = [r.repository_id for r in rows]
    
    if repo_ids:
        stmt = await repository_dao.fetch_tasks_links(repo_ids)
        result = await db.session.execute(stmt)
        task_rows = result.all()
        task_map: dict[int, list[TaskWithReasoning]] = defaultdict(list)
        for repo, name, reasoning in task_rows:
            task_map[repo].append(TaskWithReasoning(name=name, reasoning=reasoning))
    else:
        task_map = {}

    result_models = FilterModelResponse(
        total_count=total_count,
        list_models=[
            ModelResponse(
                model_id=r.model_id,
                size=r.size,
                repository_id=r.repository_id,
                downloads=r.downloads,
                likes=r.likes,
                created_at=r.created_at,
                tasks=task_map.get(r.repository_id, []),
            )
            for r in rows
        ]
    )

    return result_models


@router.get("/datasets", status_code=status.HTTP_200_OK)
async def filter_datasets(
    search_text: Optional[str] = Query(None, description="Search text to filter models by name"),
    licences: Optional[List[str]] = Query(None),
    languages: Optional[List[str]] = Query(None),
    libraries: Optional[List[str]] = Query(None),
    disciplines: Optional[List[str]] = Query(None),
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
) -> FilterDatasetResponse:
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
        query = repository_dao.add_filter(repo_tag_link_alias_9, tag_alias_9, 'dataset', 'task_ids', tasks_ids, query)

    # Filter by tasks
    if tasks:
        query = repository_dao.filter_by_tasks(tasks, query)

    if search_text and search_text != '':
        query = repository_dao.get_search_query(search_text, Dataset, query)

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
    search_text: Optional[str] = Query(None, description="Search text to filter models by name"),
    regions: Optional[List[str]] = Query(None),
    licences: Optional[List[str]] = Query(None),
    languages: Optional[List[str]] = Query(None),
    libraries: Optional[List[str]] = Query(None),
    tasks: Optional[List[str]] = Query(None),
    pipeline_tags: Optional[List[str]] = Query(None),
    other_tags: Optional[List[str]] = Query(None),
    datasets: Optional[List[str]] = Query(None),
    date_min: Optional[datetime] = Query(None),
    date_max: Optional[datetime] = Query(None),
    downloads_min: Optional[int] = Query(None),
    downloads_max: Optional[int] = Query(None),
    likes_min: Optional[int] = Query(None),
    likes_max: Optional[int] = Query(None),
    sort_field: SortField = Query(
        SortField.repository_id,
        description="Field to sort by",
    ),
    sort_order: SortOrder = Query(
        SortOrder.asc,
        description="Sort order (asc or desc)",
    ),
) -> StreamingResponse:
    """
    Streams a CSV where each row is one unique (model_id, SE Task),
    and `all_tags` is a semicolon-separated list of every tag for that model.
    """
    # 1) Get base query
    base_query = repository_service.build_model_query(search_text, regions, licences, languages, libraries,
                            tasks, pipeline_tags, other_tags, datasets,
                            date_min, date_max, downloads_min, downloads_max,
                            likes_min, likes_max, sort_field, sort_order)

    # 2) base_query returns now Model.repository_id, Model.model_id, Model.size, Repository.downloads, Repository.likes, Repository.created_at
    #      • JOIN RepositoryTaskLink → Task  (every model has exactly one “SE Task” link)
    #      • OUTER JOIN RepositoryTagLink → Tag (to grab zero‐or‐more tags)

    repo = Repository
    m = Model
    rtl = RepositoryTaskLink
    tas = Task
    rtag = RepositoryTagLink
    tg  = Tag

    # Step‐A: Convert “base_query” into a subquery, then select from it,
    #         and immediately join to (RepositoryTaskLink, Task, RepositoryTagLink, Tag).
    #
    # We use .lateral or subquery approach to avoid re-introducing filters; but in SQLModel/SQLAlchemy
    # you can also just keep “base_query” as-is and do:
    #      base_query.join(...) .with_only_columns([...])
    #
    # For clarity, we’ll reuse base_query directly and add the joins. In SQLModel you can simply do:

    query_with_joins = (
        base_query
        # JOIN to RepositoryTaskLink → Task
        .join(rtl, rtl.repository_id == m.repository_id)
        .join(tas, tas.task_id == rtl.task_id)
        # OUTER JOIN to RepositoryTagLink → Tag
        .outerjoin(rtag, rtag.repository_id == m.repository_id)
        .outerjoin(tg, tg.id == rtag.tag_id)
        # Only select exactly the desired columns
        .with_only_columns(
            m.model_id.label("model_id"),
            tas.name.label("se_task"),
            tas.activity.label("se_activity"),
            rtl.reasoning.label("reasoning"),
            tg.category_name.label("tag_category"),
            tg.value.label("tag_name"),
            repo.created_at.label("created_at"),
            repo.downloads.label("downloads"),
            repo.likes.label("likes"),
        )
    )

    raw_rows = await repository_dao.get_rows_from_query(query_with_joins)

    # 5) Group by (model_id, se_task) in Python and collect a set of tag_name per group.
    grouped: dict[tuple[str, str, str, str, datetime, int, int], set[str]] = {}
    for row in raw_rows:
        model_id = row["model_id"]
        se_task = row["se_task"]
        se_activity = row["se_activity"]
        reasoning = row["reasoning"] or ""
        tag_category = row["tag_category"]
        tag_name = row["tag_name"]
        created_at = row["created_at"]
        downloads = row["downloads"]
        likes = row["likes"]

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

    groups: dict[str, set[str]] = {}
    for activity, name in rows:
        key = activity or "No category"

        # normalize to lowercase then title-case
        clean = name.strip().lower().title()
        groups.setdefault(key, set()).add(clean)

    # build your TaskGroup list
    task_groups: list[TaskGroup] = [
        TaskGroup(name=activity, chips=sorted(chip_set))
        for activity, chip_set in groups.items()
    ]
    
    # Desired order: SDLC
    desired_order = [
        "Requirements Engineering",
        "Software Design",
        "Software Implementation",
        "Software Quality Assurance",
        "Software Maintenance",
    ]
    
    order_map = {name: idx for idx, name in enumerate(desired_order)}
    
    order_map = {name: idx for idx, name in enumerate(desired_order)}

    # Sort task_groups by the index in desired_order; those not in the list go after, in alphabetical order (or keep existing order).
    def sort_key(tg: TaskGroup):
        # If exact match:
        if tg.name in order_map:
            return (0, order_map[tg.name])
        return (1, tg.name.lower())

    task_groups.sort(key=sort_key)

    # 3) Sort by number of chips, descending
    # task_groups.sort(key=lambda tg: len(tg.chips), reverse=True)
    
    return task_groups


@router.get(
    "/tag-filters",
    response_model=List[CategoryFilter],
    summary="Get all tag-based filters for a specific repository type",
)
async def get_tag_filters(
    type: RepositoryTypeEnum
) -> List[CategoryFilter]:
    """
    Returns a list of CategoryFilter, one per Tag.category_name,
    each containing a map of tag-value → tag-label for tags used
    by at least one repository of type MODEL.
    """
    rows = await repository_dao.fetch_tag_filters(type)

    # Group into a dict[category_name, dict[value, label]]
    groups: Dict[str, Dict[str, str]] = {}
    for category_name, value, label in rows:
        groups.setdefault(category_name, {})[value] = label

    # Build the response list
    return [
        CategoryFilter(category=cat, options=opts)
        for cat, opts in groups.items()
    ]