import pytest
import pytest_asyncio
from datetime import datetime

from app.models.sql_models import (
    Repository,
    Model,
    Tag,
    RepositoryTagLink,
    RepositoryTaskLink,
    Task,
    SortField,
    SortOrder,
)
from app.service.repository_service import build_model_query, csv_generator


@pytest_asyncio.fixture
async def service_seed(async_session):
    """
    Seed data specifically for testing build_model_query.
    We'll create two 'model' repositories with various tags, plus one 'dataset' to ensure filtering works.
    """
    # Repositories
    repo1 = Repository(
        repository_id=1,
        repository_type="model",
        downloads=100,
        likes=10,
        created_at=datetime(2022, 1, 15, 12, 0, 0),
    )
    repo2 = Repository(
        repository_id=2,
        repository_type="model",
        downloads=50,
        likes=5,
        created_at=datetime(2022, 2, 20, 8, 30, 0),
    )
    repo3 = Repository(
        repository_id=3,
        repository_type="dataset",
        downloads=200,
        likes=20,
        created_at=datetime(2022, 3, 5, 14, 45, 0),
    )

    # Models and Dataset
    model1 = Model(repository_id=1, model_id="AlphaModel", size=1234)
    model2 = Model(repository_id=2, model_id="BetaModel", size=5678)
    # We don't need a Dataset row for this test beyond ensuring repo3 is ignored

    # Tags: language 'Python' on repo1; region 'us-east' on repo1; license 'Apache-2.0' on repo2
    tag_lang_py = Tag(id=1, category_name="language", value="Python", tag_type="model", label="Python")
    tag_region_us = Tag(id=2, category_name="region", value="us-east", tag_type="model", label="us-east")
    tag_license_apache = Tag(id=3, category_name="license", value="Apache-2.0", tag_type="model", label="Apache-2.0")
    # Another tag on repo2: language 'JavaScript'
    tag_lang_js = Tag(id=4, category_name="language", value="JavaScript", tag_type="model", label="JavaScript")

    # Link tags to repos
    rtl1 = RepositoryTagLink(repository_id=1, tag_id=1)  # Python → repo1
    rtl2 = RepositoryTagLink(repository_id=1, tag_id=2)  # us-east → repo1
    rtl3 = RepositoryTagLink(repository_id=2, tag_id=3)  # Apache-2.0 → repo2
    rtl4 = RepositoryTagLink(repository_id=2, tag_id=4)  # JavaScript → repo2

    # No tasks needed for these tests, but we add one to ensure tasks filter works later
    task_text = Task(task_id=1, name="TextClassification", activity="NLP")
    rtk1 = RepositoryTaskLink(repository_id=1, task_id=1)

    async_session.add_all([
        repo1, repo2, repo3,
        model1, model2,
        tag_lang_py, tag_region_us, tag_license_apache, tag_lang_js,
        rtl1, rtl2, rtl3, rtl4,
        task_text, rtk1,
    ])
    await async_session.flush()
    yield
    # teardown happens via async_session.rollback()


@pytest.mark.asyncio
async def test_build_model_query_no_filters(service_seed, async_session):
    """
    Calling build_model_query with no filters should return all models.
    We seeded two model repositories: repo1 and repo2.
    """
    # Call build_model_query without any parameters (all None/default)
    query = build_model_query(
        search_text=None,
        regions=None,
        licences=None,
        languages=None,
        libraries=None,
        tasks=None,
        pipeline_tags=None,
        other_tags=None,
        datasets=None,
        date_min=None,
        date_max=None,
        downloads_min=None,
        downloads_max=None,
        likes_min=None,
        likes_max=None,
        sort_field=SortField.repository_id,
        sort_order=SortOrder.asc,
    )
    result = await async_session.execute(query)
    rows = result.all()

    # We expect both AlphaModel and BetaModel
    returned_ids = {row.model_id for row in rows}
    assert returned_ids == {"AlphaModel", "BetaModel"}


@pytest.mark.asyncio
async def test_build_model_query_language_and_region_filter(service_seed, async_session):
    """
    Filter by language='Python' and region='us-east' should return only repo1 (AlphaModel).
    """
    # Build query with both language and region filters
    query = build_model_query(
        search_text=None,
        regions=["us-east"],
        licences=None,
        languages=["Python"],
        libraries=None,
        tasks=None,
        pipeline_tags=None,
        other_tags=None,
        datasets=None,
        date_min=None,
        date_max=None,
        downloads_min=None,
        downloads_max=None,
        likes_min=None,
        likes_max=None,
        sort_field=SortField.repository_id,
        sort_order=SortOrder.asc,
    )
    result = await async_session.execute(query)
    rows = result.all()

    assert len(rows) == 1
    assert rows[0].model_id == "AlphaModel"


@pytest.mark.asyncio
async def test_build_model_query_license_and_search_text(service_seed, async_session):
    """
    Filter by licence='Apache-2.0' and search_text='Beta' should return only BetaModel.
    """
    query = build_model_query(
        search_text="Beta",
        regions=None,
        licences=["Apache-2.0"],
        languages=None,
        libraries=None,
        tasks=None,
        pipeline_tags=None,
        other_tags=None,
        datasets=None,
        date_min=None,
        date_max=None,
        downloads_min=None,
        downloads_max=None,
        likes_min=None,
        likes_max=None,
        sort_field=SortField.repository_id,
        sort_order=SortOrder.asc,
    )
    result = await async_session.execute(query)
    rows = result.all()

    assert len(rows) == 1
    assert rows[0].model_id == "BetaModel"


@pytest.mark.asyncio
async def test_build_model_query_date_and_downloads_range(service_seed, async_session):
    """
    Filter by date_min and downloads_min should correctly pick repo2 only.
    repo1 created 2022-01-15 with downloads=100; repo2 created 2022-02-20 with downloads=50.
    If we ask for date_min=2022-02-01 and downloads_min=60, no repo matches; downloads_max=60 should pick repo2.
    """
    # date_min=2022-02-01 (repo2 only) and downloads_min=60 (repo1 only) → no overlap
    query1 = build_model_query(
        search_text=None,
        regions=None,
        licences=None,
        languages=None,
        libraries=None,
        tasks=None,
        pipeline_tags=None,
        other_tags=None,
        datasets=None,
        date_min=datetime(2022, 2, 1),
        date_max=None,
        downloads_min=60,
        downloads_max=None,
        likes_min=None,
        likes_max=None,
        sort_field=SortField.repository_id,
        sort_order=SortOrder.asc,
    )
    rows1 = (await async_session.execute(query1)).all()
    assert len(rows1) == 0

    # date_min=2022-02-01 and downloads_max=60 → repo2 only
    query2 = build_model_query(
        search_text=None,
        regions=None,
        licences=None,
        languages=None,
        libraries=None,
        tasks=None,
        pipeline_tags=None,
        other_tags=None,
        datasets=None,
        date_min=datetime(2022, 2, 1),
        date_max=None,
        downloads_min=None,
        downloads_max=60,
        likes_min=None,
        likes_max=None,
        sort_field=SortField.repository_id,
        sort_order=SortOrder.asc,
    )
    rows2 = (await async_session.execute(query2)).all()
    assert len(rows2) == 1
    assert rows2[0].model_id == "BetaModel"


def test_csv_generator_empty():
    """
    If grouped is empty, csv_generator yields only the header row.
    """
    gen = csv_generator({})
    header_chunk = next(gen)
    assert isinstance(header_chunk, str)
    assert header_chunk.startswith(
        "model_id,se_task,se_activity,reasoning,all_tags,created_at,downloads,likes"
    )

    # No further chunks:
    with pytest.raises(StopIteration):
        next(gen)


def test_csv_generator_single_and_multiple_rows():
    """
    Test that csv_generator correctly formats:
      - one row with a tag set
      - one row with no tags and None values
    """
    # Prepare two entries in 'grouped' dict
    key1 = (
        "AlphaModel",
        "TextClassification",
        "NLP",
        None,
        datetime(2022, 1, 15, 12, 0, 0),
        100,
        10,
    )
    tags1 = {"python", "ai"}  # will sort to "ai;python"

    key2 = (
        "BetaModel",
        "ImageRecognition",
        "CV",
        "some_reason",
        None,  # created_at None => empty string
        50,
        5,
    )
    tags2 = set()  # no tags => empty cell

    grouped = {
        key1: tags1,
        key2: tags2,
    }

    gen = csv_generator(grouped)
    header = next(gen)
    assert isinstance(header, str)
    assert header.strip() == "model_id,se_task,se_activity,reasoning,all_tags,created_at,downloads,likes"

    # The first data row can come in any order, but we check both possibilities:
    data_chunks = [next(gen).decode("utf-8").strip(), next(gen).decode("utf-8").strip()]
    assert len(data_chunks) == 2

    # Check that one line matches key1 formatting:
    expected1 = "AlphaModel,TextClassification,NLP,,ai;python,2022-01-15T12:00:00,100,10"
    # And one line matches key2 formatting (two empty fields: tags and created_at):
    expected2 = "BetaModel,ImageRecognition,CV,some_reason,,,50,5"

    assert expected1 in data_chunks
    assert expected2 in data_chunks

    with pytest.raises(StopIteration):
        next(gen)