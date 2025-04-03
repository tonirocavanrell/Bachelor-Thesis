import csv
from sqlmodel import Session, SQLModel, select
from backend.app.db import engine
from backend.app.models.repository import Repository, RepositoryTaskLink, Task


def process_repository_tasks(csv_file_path: str, type: str):
    """
    Reads a CSV file containing repository data with a tasks column.
    For each row, links the repository with each task (if the link does not already exist)
    by inserting rows into the RepositoryTaskLink table.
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
                repo = session.exec(repo_stmt).first()
                if not repo:
                    print(f"Repository {repo_id} not found. Skipping row.")
                    continue
                
                task = row["se_tasks_found"]
                task_stmt = select(Task).where(
                    Task.name == task
                )
                task_instance = session.exec(task_stmt).first()
                if not task_instance:
                    print(f"Task {task} not found. Skipping row.")
                    continue
                
                link_stmt = select(RepositoryTaskLink).where(
                    RepositoryTaskLink.repository_id == repo.repository_id,
                    RepositoryTaskLink.task_id == task_instance.task_id
                )
                repo_task_link = session.exec(link_stmt).first()
                if not repo_task_link:
                    # Create a new RepositoryTaskLink instance
                    new_link = RepositoryTaskLink(
                        repository_id=repo.repository_id,
                        task_id=task_instance.task_id
                    )
                    session.add(new_link)
                    session.commit()
        
def main():
    # Create tables if they do not exist.
    SQLModel.metadata.create_all(engine)
    
    csv_path_dataset = "C:/1. Universitat/TFG/PTMs&D4SE-replication_package/PTMs&D4SE-replication_package/data/Preprocessed/ds_with_tasks_preprocessed_mapped_HF_merged_LLM.csv"
    csv_path_model = "C:/1. Universitat/TFG/PTMs&D4SE-replication_package/PTMs&D4SE-replication_package/data/Preprocessed/mdls_with_tasks_preprocessed_mapped_HF_merged_LLM.csv"
    
    process_repository_tasks(csv_path_dataset, 'dataset')
    process_repository_tasks(csv_path_model, 'model')
    

if __name__ == "__main__":
    main()