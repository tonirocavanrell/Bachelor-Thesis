import asyncio
import csv
from datetime import datetime
import os
import sys
from dateutil.parser import isoparse

script_dir = os.path.dirname(os.path.abspath(__file__))
backend_root = os.path.abspath(os.path.join(script_dir, "../../.."))
sys.path.append(backend_root)

from sqlmodel import select
from app.db import db
from app.models.sql_models import Repository


async def process_repositories(csv_file_path: str, type: str):
    """
    Fill task table.
    """
    print(csv_file_path)

    with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            if type == "dataset":
                repo_id = row["Dataset ID"]
            if type == "model":
                repo_id = row["Model ID"]

            repo_stmt = select(Repository).where(
                Repository.external_id == repo_id,
                Repository.repository_type == type
            )
            result = await db.session.execute(repo_stmt)
            repo = result.first()
            if not repo:
                dt_str = row["created_at"]
                formatted_dt_naive = None
                if dt_str != '':
                    formatted_dt = isoparse(dt_str)
                    formatted_dt_naive = formatted_dt.replace(tzinfo=None)
                
                downloads = row["downloads"]
                if downloads == '':
                    downloads = None
                else:
                    downloads = int(float(downloads))

                likes = row["likes"]
                if likes == '':
                    likes = None
                else:
                    likes = int(float(likes))

                normalized_likes = row["normalized_likes"]
                if normalized_likes == '':
                    normalized_likes = None
                else:
                    normalized_likes = float(normalized_likes)

                normalized_downloads = row["normalized_downloads"]
                if normalized_downloads == '':
                    normalized_downloads = None
                else:
                    normalized_downloads = float(normalized_downloads)

                popularity = row["popularity"]
                if popularity == '':
                    popularity = None
                else:
                    popularity = float(popularity)

                # Create a new Task instance
                new_task = Repository(
                    external_id=repo_id,
                    downloads=downloads,
                    likes=likes,
                    created_at=formatted_dt_naive,
                    normalized_likes=normalized_likes,
                    normalized_downloads=normalized_downloads,
                    popularity=popularity,
                    repository_type=type
                )
                db.session.add(new_task)
        await db.session.commit()


def main():
    # Create tables if they do not exist.
    # db.init()
    # asyncio.run(db.create_all())

    csv_path_model = "C:/1. Universitat/TFG/CSVs_files/mdls_with_tasks_and_reasoning.csv"
    db.init()
    asyncio.run(process_repositories(csv_path_model, 'model'))


if __name__ == "__main__":
    main()