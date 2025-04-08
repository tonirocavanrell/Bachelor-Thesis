import csv
import json
import requests
from sqlalchemy import text
from sqlmodel import Session, SQLModel, select

import asyncio
import os
import sys

script_dir = os.path.dirname(os.path.abspath(__file__))
backend_root = os.path.abspath(os.path.join(script_dir, "../.."))
sys.path.append(backend_root)

from app.db import db
from app.models.repository import Task


async def process_repository_tasks(csv_file_path: str):
    """
    Fill task table.
    """
    with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            repo_task = row["se_tasks_found"]
            repo_activity = row["mapped_activity"]
            
            repo_stmt = select(Task).where(
                Task.name == repo_task
            )
            repo = await db.session.execute(repo_stmt)
            exists = repo.first()
            if not exists:
                # Create a new Task instance
                new_task = Task(name=repo_task, activity=repo_activity)
                db.session.add(new_task)
                await db.session.commit()
                
        
def main():
    # Create tables if they do not exist.
    # db.init()
    # db.create_all()

    
    csv_path_dataset = "C:/1. Universitat/TFG/PTMs&D4SE-replication_package/PTMs&D4SE-replication_package/data/Preprocessed/ds_with_tasks_preprocessed_mapped_HF_merged_LLM.csv"
    csv_path_model = "C:/1. Universitat/TFG/PTMs&D4SE-replication_package/PTMs&D4SE-replication_package/data/Preprocessed/mdls_with_tasks_preprocessed_mapped_HF_merged_LLM.csv"
    
    db.init()
    asyncio.run(process_repository_tasks(csv_path_dataset))
    db.init()
    asyncio.run(process_repository_tasks(csv_path_model))
    

if __name__ == "__main__":
    main()