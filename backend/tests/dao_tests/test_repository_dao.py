import pytest
from datetime import datetime
from sqlalchemy.orm import aliased

import pytest_asyncio


from app.dao.repository_dao import (
    get_models_query_base,
    filter_range,
    filter_by_date,
    add_filter,
    filter_by_tasks,
    get_total_count,
    add_sorting,
    add_limit,
    get_rows_from_query,
    get_search_query
)
from app.models.sql_models import (
    Repository,
    Model,
    Dataset,
    Tag,
    Task,
    RepositoryTagLink,
    RepositoryTaskLink,
    SortField,
    SortOrder
)


@pytest_asyncio.fixture
async def seed_data(async_session):
    """
    Insert a few Repositories, Models, Tags, Tasks, and their linking rows
    so that our DAO functions can be exercised against them.
    """
    # 1) Create repositories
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
    # 2) Corresponding Model and Dataset rows
    model1 = Model(repository_id=1, model_id="AlphaModel", size=1234)
    model2 = Model(repository_id=2, model_id="BetaModel", size=5678)
    dataset1 = Dataset(repository_id=3, dataset_id="DataSetX", author="Alice")

    # 3) Create two Tags: e.g. category_name="language"
    tag_lang_py  = Tag(
        id=1,
        category_name="language",
        value="Python",
        tag_type="model",
        label="Python"        # <-- must supply a non‐null label
    )
    tag_lang_js  = Tag(
        id=2,
        category_name="language",
        value="JavaScript",
        tag_type="model",
        label="JavaScript"    # <-- supply a label
    )
    # A third Tag with category_name="other"
    tag_other_ai = Tag(
        id=3,
        category_name="other",
        value="AI",
        tag_type="model",
        label="AI"            # <-- supply a label
    )

    # 4) Link repo1 and repo2 to language tags
    rtl1 = RepositoryTagLink(repository_id=1, tag_id=1)  # Python
    rtl2 = RepositoryTagLink(repository_id=2, tag_id=2)  # JavaScript
    rtl3 = RepositoryTagLink(repository_id=2, tag_id=3)  # AI on repo2

    # 5) Create two Tasks
    task_text = Task(task_id=1, name="TextClassification", activity="NLP")
    task_vision = Task(task_id=2, name="ImageRecognition", activity="CV")

    # 6) Link repo1 to “TextClassification”, repo2 to “ImageRecognition”
    rtk1 = RepositoryTaskLink(repository_id=1, task_id=1)
    rtk2 = RepositoryTaskLink(repository_id=2, task_id=2)

    # Add everything to the session
    async_session.add_all([
        repo1, repo2, repo3,
        model1, model2, dataset1,
        tag_lang_py, tag_lang_js, tag_other_ai,
        rtl1, rtl2, rtl3,
        task_text, task_vision,
        rtk1, rtk2,
    ])
    await async_session.flush()

    yield  # back to the test


@pytest.mark.asyncio
async def test_get_models_query_base_returns_only_models(seed_data, async_session):
    """
    get_models_query_base() should return only repository_type='model' rows.
    """
    base_q = get_models_query_base()
    # This is a SELECT returning columns: Model.repository_id, Model.model_id, Model.size,
    # Repository.downloads, Repository.likes, Repository.created_at
    result = await async_session.execute(base_q)
    rows = result.all()
    # We seeded repo1 (model), repo2 (model), repo3 (dataset). So base_q should only fetch 2 rows.
    assert len(rows) == 2

    # Check that the model IDs returned are exactly {"AlphaModel", "BetaModel"}
    returned_model_ids = {row.model_id for row in rows}
    assert returned_model_ids == {"AlphaModel", "BetaModel"}


@pytest.mark.asyncio
async def test_filter_range_on_downloads(seed_data, async_session):
    """
    filter_range(query, 'downloads', min, max) should correctly apply >= and <= filters.
    """
    base_q = get_models_query_base()
    # Only those with downloads >= 60
    q1 = filter_range(base_q, "downloads", min_value=60)
    rows1 = (await async_session.execute(q1)).all()
    # repo1 has downloads=100; repo2 has downloads=50 → only repo1 returned
    assert len(rows1) == 1
    assert rows1[0].repository_id == 1

    # Only those with downloads <= 60
    q2 = filter_range(base_q, "downloads", max_value=60)
    rows2 = (await async_session.execute(q2)).all()
    # repo1=100 (no), repo2=50 (yes) → only repo2
    assert len(rows2) == 1
    assert rows2[0].repository_id == 2

    # Between 40 and 120
    q3 = filter_range(base_q, "downloads", min_value=40, max_value=120)
    rows3 = (await async_session.execute(q3)).all()
    assert {r.repository_id for r in rows3} == {1, 2}


@pytest.mark.asyncio
async def test_filter_by_date(seed_data, async_session):
    """
    filter_by_date() should only return models whose created_at is within range.
    """
    base_q = get_models_query_base()
    # Seed: repo1 created 2022-01-15; repo2 created 2022-02-20.
    # If we ask for date_min = 2022-02-01, only repo2 should appear.
    dt_min = datetime(2022, 2, 1)
    q = filter_by_date(base_q, date_min=dt_min, date_max=None)
    rows = (await async_session.execute(q)).all()
    assert len(rows) == 1
    assert rows[0].repository_id == 2

    # If we ask for date_max = 2022-01-31, only repo1 appears
    dt_max = datetime(2022, 1, 31)
    q2 = filter_by_date(base_q, date_min=None, date_max=dt_max)
    rows2 = (await async_session.execute(q2)).all()
    assert len(rows2) == 1
    assert rows2[0].repository_id == 1

    # If range covers both, both appear
    dt_start = datetime(2022, 1, 1)
    dt_end = datetime(2022, 2, 28)
    q3 = filter_by_date(base_q, date_min=dt_start, date_max=dt_end)
    rows3 = (await async_session.execute(q3)).all()
    assert {r.repository_id for r in rows3} == {1, 2}


@pytest.mark.asyncio
async def test_add_filter_tags(seed_data, async_session):
    """
    add_filter() should only return models that have the given tag value.
    We seeded:
      - repo1 has Tag(value='Python', category_name='language')
      - repo2 has Tag(value='JavaScript', category_name='language') AND Tag(value='AI', category_name='other')
    """
    base_q = get_models_query_base()

    # Create fresh aliases for RepositoryTagLink and Tag
    rtl_alias_py = aliased(RepositoryTagLink)
    tag_alias_py = aliased(Tag)

    # 1) Filter by language = 'Python'
    q_py = add_filter(
        repo_tag_link_alias=rtl_alias_py,
        tag_alias=tag_alias_py,
        tag_type="model",
        tag_category="language",
        values=["Python"],
        query=base_q
    )
    rows_py = (await async_session.execute(q_py)).all()
    assert len(rows_py) == 1
    assert rows_py[0].model_id == "AlphaModel"

    # If you want to test "language IN ('Python','JavaScript')",
    # you can create new aliases (they must be distinct each time):
    rtl_alias_multi = aliased(RepositoryTagLink)
    tag_alias_multi = aliased(Tag)
    q_multi = add_filter(
        repo_tag_link_alias=rtl_alias_multi,
        tag_alias=tag_alias_multi,
        tag_type="model",
        tag_category="language",
        values=["Python", "JavaScript"],
        query=base_q
    )
    rows_multi = (await async_session.execute(q_multi)).all()
    # Because add_filter ANDs the values, no repo has both Python AND JavaScript.
    assert len(rows_multi) == 0

    # 3) Filter by other = 'AI'
    rtl_alias_ai = aliased(RepositoryTagLink)
    tag_alias_ai = aliased(Tag)
    q_ai = add_filter(
        repo_tag_link_alias=rtl_alias_ai,
        tag_alias=tag_alias_ai,
        tag_type="model",
        tag_category="other",
        values=["AI"],
        query=base_q
    )
    rows_ai = (await async_session.execute(q_ai)).all()
    assert len(rows_ai) == 1
    assert rows_ai[0].model_id == "BetaModel"


@pytest.mark.asyncio
async def test_filter_by_tasks(seed_data, async_session):
    """
    filter_by_tasks() should only return repositories whose Task.name matches.
      - repo1 is linked to TextClassification
      - repo2 is linked to ImageRecognition
    """
    base_q = get_models_query_base()

    # 1) Filter by ["TextClassification"]
    q1 = filter_by_tasks(tasks=["TextClassification"], query=base_q)
    rows1 = (await async_session.execute(q1)).all()
    assert len(rows1) == 1
    assert rows1[0].model_id == "AlphaModel"

    # 2) Filter by ["ImageRecognition"]
    q2 = filter_by_tasks(tasks=["ImageRecognition"], query=base_q)
    rows2 = (await async_session.execute(q2)).all()
    assert len(rows2) == 1
    assert rows2[0].model_id == "BetaModel"

    # 3) Filter by both → no repo has both tasks, so zero rows
    q_both = filter_by_tasks(tasks=["ImageRecognition", "TextClassification"], query=base_q)
    rows_both = (await async_session.execute(q_both)).all()
    assert len(rows_both) == 0


@pytest.mark.asyncio
async def test_get_search_query_case_insensitive(seed_data, async_session):
    """
    get_search_query() should perform a case-insensitive match on model_id.
    We have “AlphaModel” and “BetaModel”. Searching “alph” (lowercase) should match AlphaModel.
    """
    base_q = get_models_query_base()

    # 1) Lowercase substring “alpha” → matches “AlphaModel”
    q_lower = get_search_query("alpha", Model, base_q)
    rows_lower = (await async_session.execute(q_lower)).all()
    assert len(rows_lower) == 1
    assert rows_lower[0].model_id == "AlphaModel"

    # 2) Uppercase substring “BET” → matches “BetaModel”
    q_upper = get_search_query("BET", Model, base_q)
    rows_upper = (await async_session.execute(q_upper)).all()
    assert len(rows_upper) == 1
    assert rows_upper[0].model_id == "BetaModel"

    # 3) Substring that doesn’t appear → zero results
    q_none = get_search_query("Gamma", Model, base_q)
    rows_none = (await async_session.execute(q_none)).all()
    assert len(rows_none) == 0


@pytest.mark.asyncio
async def test_add_sorting_and_limit(seed_data, async_session):
    """
    Test that add_sorting() orders by the chosen SortField & SortOrder, and add_limit() respects offset/limit.
    """

    base_q = get_models_query_base()
    # Our seed repos:
    #  - repo1 has downloads=100, likes=10
    #  - repo2 has downloads=50, likes=5
    # If we sort by downloads ascending, repo2 comes first; descending → repo1 first.

    # 1) Sort by downloads ASC
    q1 = add_sorting(base_q, SortField.downloads, SortOrder.asc)
    rows1 = (await async_session.execute(q1)).all()
    assert [r.repository_id for r in rows1] == [2, 1]

    # 2) Sort by likes DESC
    q2 = add_sorting(base_q, SortField.likes, SortOrder.desc)
    rows2 = (await async_session.execute(q2)).all()
    assert [r.repository_id for r in rows2] == [1, 2]

    # 3) Apply limit and offset
    q_limited = add_limit(q1, offset=1, limit=1)
    rows3 = (await async_session.execute(q_limited)).all()
    # q1 was sorted by downloads ASC → [repo2, repo1]. offset=1, limit=1 → only [repo1]
    assert len(rows3) == 1
    assert rows3[0].repository_id == 1


@pytest.mark.asyncio
async def test_get_total_count_returns_correct_number(seed_data, async_session):
    """
    get_total_count() should return the count of rows the query would produce.
    """

    base_q = get_models_query_base()
    # Two model rows (AlphaModel, BetaModel) → total_count=2
    count = await get_total_count(base_q)
    assert count == 2

    # If we add a filter (downloads >= 90), only 1 row (repo1) remains
    q_filtered = filter_range(base_q, "downloads", min_value=90)
    count2 = await get_total_count(q_filtered)
    assert count2 == 1


@pytest.mark.asyncio
async def test_get_rows_from_query_returns_mapping_list(seed_data, async_session):
    """
    get_rows_from_query() should return a list of dict-like rows, where each row's keys correspond to selected columns.
    """

    base_q = get_models_query_base()
    rows = await get_rows_from_query(base_q)
    # Should be a list of two “mapping” objects
    assert isinstance(rows, list)
    assert all(hasattr(r, "repository_id") for r in rows)
    assert all(hasattr(r, "model_id") for r in rows)
    assert {r.model_id for r in rows} == {"AlphaModel", "BetaModel"}
