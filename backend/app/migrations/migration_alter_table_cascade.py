import asyncio
import os
import sys
from sqlalchemy import text

script_dir = os.path.dirname(os.path.abspath(__file__))
backend_root = os.path.abspath(os.path.join(script_dir, "../.."))
sys.path.append(backend_root)

from app.db import db


async def migrate_add_on_delete_cascade():

    await db.session.execute(text("""
        ALTER TABLE repository_tag_link
        DROP CONSTRAINT repository_tag_link_repository_id_fkey,
        DROP CONSTRAINT repository_tag_link_tag_id_fkey;
    """))
    await db.session.execute(text("""
        ALTER TABLE repository_tag_link
        ADD CONSTRAINT repository_tag_link_repository_id_fkey
            FOREIGN KEY (repository_id)
            REFERENCES repository(repository_id)
            ON DELETE CASCADE,
        ADD CONSTRAINT repository_tag_link_tag_id_fkey
            FOREIGN KEY (tag_id)
            REFERENCES tag(id)
            ON DELETE CASCADE;
    """))

    # repository_task_link: cascade on repository_id and task_id
    await db.session.execute(text("""
        ALTER TABLE repository_task_link
        DROP CONSTRAINT repository_task_link_repository_id_fkey,
        DROP CONSTRAINT repository_task_link_task_id_fkey;
    """))
    await db.session.execute(text("""
        ALTER TABLE repository_task_link
        ADD CONSTRAINT repository_task_link_repository_id_fkey
            FOREIGN KEY (repository_id)
            REFERENCES repository(repository_id)
            ON DELETE CASCADE,
        ADD CONSTRAINT repository_task_link_task_id_fkey
            FOREIGN KEY (task_id)
            REFERENCES task(task_id)
            ON DELETE CASCADE;
    """))

    # model: cascade on repository_id
    await db.session.execute(text("""
        ALTER TABLE model
        DROP CONSTRAINT model_repository_id_fkey;
    """))
    await db.session.execute(text("""
        ALTER TABLE model
        ADD CONSTRAINT model_repository_id_fkey
            FOREIGN KEY (repository_id)
            REFERENCES repository(repository_id)
            ON DELETE CASCADE;
    """))

    # dataset: cascade on repository_id ()
    await db.session.execute(text("""
        ALTER TABLE dataset
        DROP CONSTRAINT dataset_repository_id_fkey;
    """))
    await db.session.execute(text("""
        ALTER TABLE dataset
        ADD CONSTRAINT dataset_repository_id_fkey
            FOREIGN KEY (repository_id)
            REFERENCES repository(repository_id)
            ON DELETE CASCADE;
    """))

    await db.session.commit()


if __name__ == "__main__":
    db.init()
    asyncio.run(migrate_add_on_delete_cascade())