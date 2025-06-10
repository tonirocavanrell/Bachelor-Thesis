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
        ALTER TABLE tag
        ADD COLUMN IF NOT EXISTS category_name VARCHAR(255)
    """))

    await db.session.execute(text("""
        UPDATE tag
        INNER JOIN tag_category ON tag.category_id = tag_category.id
        SET tag.category_name = tag_category.name
    """))

    await db.session.execute(text("ALTER TABLE tag DROP COLUMN category_id"))
    await db.session.commit()
    
    await db.session.execute(text("DROP TABLE IF EXISTS tag_category"))
    await db.session.commit()


if __name__ == "__main__":
    db.init()
    asyncio.run(migrate_tag_category_to_name())