import os
import sys
from sqlalchemy import text

script_dir = os.path.dirname(os.path.abspath(__file__))
backend_root = os.path.abspath(os.path.join(script_dir, "../.."))
sys.path.append(backend_root)

from app.db import db


def migrate_tag_category_to_name():

    db.session.execute(text("""
        ALTER TABLE tag
        ADD COLUMN IF NOT EXISTS category_name VARCHAR(255)
    """))

    db.session.execute(text("""
        UPDATE tag
        INNER JOIN tag_category ON tag.category_id = tag_category.id
        SET tag.category_name = tag_category.name
    """))

    db.session.execute(text("ALTER TABLE tag DROP COLUMN category_id"))
    db.session.commit()
    
    db.session.execute(text("DROP TABLE IF EXISTS tag_category"))
    db.session.commit()


if __name__ == "__main__":
    migrate_tag_category_to_name()