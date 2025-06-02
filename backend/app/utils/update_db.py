import datetime
import uuid
from app.utils.scripts.get_mdls_tasks_readme import get_models_tasks
from app.utils.scripts.get_mdls_tasks_abstract import get_models_abstract_tasks
from app.utils.scripts.filter_and_del_dups import filter_dups
from app.utils.scripts.filter_deb_cod import filter_deb_cod
from app.utils.scripts.populate_general_model_table import populate_staging_from_raw
from app.utils.scripts.upsert_models_from_staging import sync_staging_to_normalized


async def update_db():
    
    run_id = uuid.uuid4()
    cutoff = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=1)
    await get_models_tasks(run_id, cutoff)
    await get_models_abstract_tasks(run_id, cutoff)
    await filter_deb_cod(run_id)
    await filter_dups(run_id)
    await populate_staging_from_raw(run_id)
    await sync_staging_to_normalized(run_id)