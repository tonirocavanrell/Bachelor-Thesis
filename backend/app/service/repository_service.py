import csv
from datetime import datetime
from io import StringIO
from typing import List, Optional

from fastapi import Query
from sqlalchemy.orm import aliased

from app.models.sql_models import Model, OtherTag, PipelineTag, RepositoryTagLink, SortField, SortOrder, Tag
from app.dao import repository_dao


def build_model_query(
    search_text: Optional[str] = Query(None),
    regions: Optional[List[str]] = Query(None),
    licences: Optional[List[str]] = Query(None),
    languages: Optional[List[str]] = Query(None),
    libraries: Optional[List[str]] = Query(None),
    tasks: Optional[List[str]] = Query(None),
    pipeline_tags: Optional[List[PipelineTag]] = Query(None),
    other_tags: Optional[List[OtherTag]] = Query(None),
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
):
    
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

    if search_text and search_text != '':
        query = repository_dao.get_search_query(search_text, Model, query)
        
    query = repository_dao.add_sorting(query=query, sort_field=sort_field, sort_order=sort_order)
    
    return query


def csv_generator(grouped):
    buffer = StringIO()
    writer = csv.writer(buffer)

    # Write header row:
    writer.writerow([
        "model_id",
        "se_task",
        "se_activity",
        "reasoning",
        "all_tags",
        "created_at",
        "downloads",
        "likes"
    ])
    yield buffer.getvalue()
    buffer.seek(0)
    buffer.truncate(0)

    # Write one CSV row per (model_id, se_task)
    for (model_id, se_task, se_activity, reasoning, created_at, downloads, likes), tag_set in grouped.items():
        # Join tags by semicolon. If no tags, leave cell empty.
        tag_list_str = ";".join(sorted(tag_set)) if tag_set else ""

        # Safely handle created_at possibly being None
        if created_at is None:
            created_str = ""
        else:
            created_str = created_at.isoformat()

        writer.writerow([
            model_id,
            se_task,
            se_activity,
            reasoning or "",
            tag_list_str,
            created_str,
            downloads,
            likes
        ])
        yield buffer.getvalue().encode("utf-8")
        buffer.seek(0)
        buffer.truncate(0)
