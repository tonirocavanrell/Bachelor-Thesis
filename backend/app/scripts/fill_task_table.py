import csv
import json
import sys;
import requests
from sqlalchemy import text
from sqlmodel import Session, SQLModel, select
from backend.app.db import engine
from backend.app.models.repository import Task, RepositoryTaskLink


def process_repository_tasks(csv_file_path: str):
    """
    Fill task table.
    """
    with Session(engine) as session:
        with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                repo_task = row["se_tasks_found"]
                repo_activity = row["mapped_activity"]
                
                repo_stmt = select(Task).where(
                    Task.name == repo_task
                )
                repo = session.exec(repo_stmt).first()
                if not repo:
                    # Create a new Task instance
                    new_task = Task(name=repo_task, activity=repo_activity)
                    session.add(new_task)
                    session.commit()
                
        
def main():
    # Create tables if they do not exist.
    SQLModel.metadata.create_all(engine)
    
    csv_path_dataset = "C:/1. Universitat/TFG/PTMs&D4SE-replication_package/PTMs&D4SE-replication_package/data/Preprocessed/ds_with_tasks_preprocessed_mapped_HF_merged_LLM.csv"
    csv_path_model = "C:/1. Universitat/TFG/PTMs&D4SE-replication_package/PTMs&D4SE-replication_package/data/Preprocessed/mdls_with_tasks_preprocessed_mapped_HF_merged_LLM.csv"
    
    process_repository_tasks(csv_path_dataset)
    process_repository_tasks(csv_path_model)
    

if __name__ == "__main__":
    main()