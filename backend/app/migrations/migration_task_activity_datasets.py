import asyncio
import os
import sys
from sqlalchemy import text

script_dir = os.path.dirname(os.path.abspath(__file__))
backend_root = os.path.abspath(os.path.join(script_dir, "../.."))
sys.path.append(backend_root)

from app.db import db


async def migrate_tag_category_to_name():

    await db.session.execute(text("""
        UPDATE task
           SET activity = 'Software implementation'
         WHERE activity = 'Software development';
    """))

    await db.session.commit()


if __name__ == "__main__":
    db.init()
    asyncio.run(migrate_tag_category_to_name())