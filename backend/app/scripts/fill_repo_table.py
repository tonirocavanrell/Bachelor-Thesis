import csv
import json
from dateutil import parser
from sqlalchemy import text
from sqlmodel import Session, SQLModel, select
from backend.app.db import engine
from backend.app.models.repository import Repository


def process_repositories(csv_file_path: str, type: str):
    """
    Fill task table.
    """
    with Session(engine) as session:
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
                dt_str = row["created_at"]
                dt = parser.isoparse(dt_str)
                naive_dt = dt.replace(tzinfo=None)
                formatted_dt = naive_dt.strftime("%Y-%m-%d %H:%M:%S")
                repo = session.exec(repo_stmt).first()
                if not repo:
                    # Create a new Task instance
                    new_task = Repository(external_id=repo_id, downloads=row["downloads"], likes=row["likes"], created_at=formatted_dt, normalized_likes=row["normalized_likes"], normalized_downloads=row["normalized_downloads"], popularity=row["popularity"], repository_type=type)
                    session.add(new_task)
                    session.commit()
                
        
def main():
    # Create tables if they do not exist.
    SQLModel.metadata.create_all(engine)
    
    csv_path_dataset = "C:/1. Universitat/TFG/PTMs&D4SE-replication_package/PTMs&D4SE-replication_package/data/Preprocessed/ds_with_tasks_preprocessed_mapped_HF_merged_LLM.csv"
    csv_path_model = "C:/1. Universitat/TFG/PTMs&D4SE-replication_package/PTMs&D4SE-replication_package/data/Preprocessed/mdls_with_tasks_preprocessed_mapped_HF_merged_LLM.csv"
    
    process_repositories(csv_path_dataset, 'dataset')
    process_repositories(csv_path_model, 'model')
    

if __name__ == "__main__":
    main()