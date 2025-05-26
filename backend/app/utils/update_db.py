import uuid
from app.utils.scripts.get_mdls_tasks_readme import get_models_tasks
from app.utils.scripts.get_mdls_tasks_abstract import get_models_abstract_tasks
from app.utils.scripts.clean_mdls_no_tasks import clean_empty_tasks


async def update_db():
    
    run_id = uuid.uuid4()
    # await get_models_tasks(run_id)
    await get_models_abstract_tasks('56c3c296-a4c1-4878-afcc-e5594b05f6f7')
    await clean_empty_tasks('56c3c296-a4c1-4878-afcc-e5594b05f6f7')
    
    return