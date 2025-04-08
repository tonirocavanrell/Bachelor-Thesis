import asyncio
import csv
from datetime import datetime
import os
import sys

script_dir = os.path.dirname(os.path.abspath(__file__))
backend_root = os.path.abspath(os.path.join(script_dir, "../.."))
sys.path.append(backend_root)

from sqlmodel import select
from app.db import db
from app.models.repository import Repository


async def process_repositories(csv_file_path: str, type: str):
    """
    Fill task table.
    """
    with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            if type == "dataset":
                repo_id = row["dataset_id"]
            if type == "model":
                repo_id = row["model_id"]
            
            repo_stmt = select(Repository).where(
                Repository.external_id == repo_id,
                Repository.repository_type == type
            )
            result = await db.session.execute(repo_stmt)
            repo = result.first()
            if not repo:
                dt_str = row["created_at"]
                formatted_dt = datetime.fromisoformat(dt_str)
                formatted_dt_naive = formatted_dt.replace(tzinfo=None)
                downloads = int(row["downloads"])
                likes = int(row["likes"])
                normalized_likes = float(row["normalized_likes"])
                popularity = float(row["popularity"])
                normalized_downloads = float(row["normalized_downloads"])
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
    db.init()
    # asyncio.run(db.create_all())
    
    csv_path_dataset = "C:/1. Universitat/TFG/PTMs&D4SE-replication_package/PTMs&D4SE-replication_package/data/Preprocessed/ds_with_tasks_preprocessed_mapped_HF_merged_LLM.csv"
    csv_path_model = "C:/1. Universitat/TFG/PTMs&D4SE-replication_package/PTMs&D4SE-replication_package/data/Preprocessed/mdls_with_tasks_preprocessed_mapped_HF_merged_LLM.csv"
    
    # asyncio.run(process_repositories(csv_path_dataset, 'dataset'))
    asyncio.run(process_repositories(csv_path_model, 'model'))
    

if __name__ == "__main__":
    main()