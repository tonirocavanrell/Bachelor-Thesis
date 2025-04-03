import csv
from sqlmodel import Session, create_engine, SQLModel, select

from backend.app.db import engine
from backend.app.models.repository import Dataset, Model, Repository

def process_dataset_models(csv_file_path: str, type: str):
    with Session(engine) as session:
        
        with open(csv_file_path, newline="", encoding="utf-8") as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                if type == 'dataset':
                    repo_name = row["dataset_id"]
                if type == 'model':
                    repo_name = row['model_id']
                    if row["size"] == "":
                        row_size = None
                    else:
                        row_size = float(row["size"])
                    
                stmt = select(Repository).where(Repository.repository_type == type, Repository.external_id == repo_name)
                repository = session.exec(stmt).first()
                
                if not repository:
                    # Handle missing repository: you could log this, create one, or skip.
                    print(f"Repository not found for {repo_name} (type: {type}). Skipping record.")
                    continue
                
                if type == 'dataset':
                    stmt_ds = select(Dataset).where(Dataset.repository_id == repository.repository_id)
                    existing_dataset = session.exec(stmt_ds).first()
                    if existing_dataset:
                        print(f"Dataset {repo_name} already exists. Skipping record.")
                        continue
                    # Create a new Dataset instance
                    child_record = Dataset (
                        repository_id = repository.repository_id,
                        dataset_id = repo_name,
                        author = row["author"]
                    )
                if type == 'model':
                    stmt_mdl = select(Model).where(Model.repository_id == repository.repository_id)
                    existing_model = session.exec(stmt_mdl).first()
                    if existing_model:
                        print(f"Model {repo_name} already exists. Skipping record.")
                        continue
                    # Create a new Model instance
                    child_record = Model (
                        repository_id = repository.repository_id,
                        model_id = repo_name,
                        size = row_size
                    )
                    
                session.add(child_record)
                
            session.commit()
            print(f"Processed {type} records from {csv_file_path}.")
                
        

def main():
    # Create tables if they do not exist.
    SQLModel.metadata.create_all(engine)
    
    csv_path_dataset = "C:/1. Universitat/TFG/PTMs&D4SE-replication_package/PTMs&D4SE-replication_package/data/Preprocessed/ds_with_tasks_preprocessed_mapped_HF_merged_LLM.csv"
    csv_path_model = "C:/1. Universitat/TFG/PTMs&D4SE-replication_package/PTMs&D4SE-replication_package/data/Preprocessed/mdls_with_tasks_preprocessed_mapped_HF_merged_LLM.csv"
    
    process_dataset_models(csv_path_dataset, 'dataset')
    process_dataset_models(csv_path_model, 'model')
    

if __name__ == "__main__":
    main()