import ast
import csv
from sqlmodel import Session, SQLModel, select

import asyncio
import os
import sys

script_dir = os.path.dirname(os.path.abspath(__file__))
backend_root = os.path.abspath(os.path.join(script_dir, "../.."))
sys.path.append(backend_root)

from app.db import db
from app.models.sql_models import Repository, RepositoryTagLink, RepositoryTaskLink, Tag, Task


def parse_tag(raw_tag: str) -> str:
    """
    If raw_tag looks like 'category:value', split it.
    Otherwise, default category_name = 'other' (or something appropriate).
    """
    if ":" in raw_tag:
        category_name, tag_value = raw_tag.split(":", 1)
        # Trim whitespace, if needed
        tag_value = tag_value
    else:
        return None, raw_tag
    return category_name, tag_value

async def process_repository_tags(csv_file_path: str, type: str):
    """
    Reads a CSV file containing repository data with a "tags" column.
    For each repository, the script parses the tag strings, looks up the Tag records,
    and inserts rows into the RepositoryTagLink table if the link doesn't already exist.
    """
    with open(csv_file_path, newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            if type == 'dataset':
                repo_id = row["dataset_id"]
            if type == 'model':
                repo_id = row['model_id']
            
            repo_stmt = select(Repository).where(Repository.external_id == repo_id)
            repository_qry = await db.session.execute(repo_stmt)
            repository = repository_qry.scalars().first()
            if not repository:
                print(f"Repository {repo_id} not found. Skipping row.")
                continue
            
            tags_str = row["tags"]
            if tags_str.strip() == "":
                print(f"No tags found for repository {repo_id}. Skipping row.")
                continue
            
            tags_list = ast.literal_eval(tags_str)
            # tags_list = [t.strip().strip("'").strip('"') for t in tags_str.split(",") if t.strip()]
            parsed_tags = [parse_tag(tag) for tag in tags_list]
            
            for raw_tag in parsed_tags:
                # Expecting the tag to be in the format "category:value".
                                
                # Look up the corresponding Tag record.
                if not raw_tag.category_name:
                    tag_stmt = select(Tag).where(
                        Tag.tag_type == type,
                        Tag.value == raw_tag.tag_value
                    )
                else:
                    tag_stmt = select(Tag).where(
                        Tag.tag_type == type,
                        Tag.category_name == raw_tag.category_name,
                        Tag.value == raw_tag.tag_value
                    )
                tag_obj = await db.session.execute(tag_stmt)
                tag = tag_obj.scalars().first()
                if not tag:
                    print(f"Tag '{raw_tag}' not found in the database. Skipping it.")
                    continue
                
                # Check if the link already exists to avoid duplicates.
                link_stmt = select(RepositoryTagLink).where(
                    RepositoryTagLink.repository_id == repository.repository_id,
                    RepositoryTagLink.tag_id == tag.id
                )
                link_obj = await db.session.execute(link_stmt)
                existing_link = link_obj.scalars().first()
                if not existing_link:
                    # Create and add the link between the repository and the tag.
                    link = RepositoryTagLink(
                        repository_id=repository.repository_id,
                        tag_id=tag.id
                    )
                    db.session.add(link)
            # Commit the changes after processing each repository row.
            await db.session.commit()
        
def main():
    # Create tables if they do not exist.
    # db.init()
    # db.create_all()
    
    csv_path_dataset = "/app/csv-files/ds_with_tasks_preprocessed_mapped_HF_merged_LLM.csv"
    csv_path_model = "/app/csv-files/mdls_with_tasks_preprocessed_mapped_HF_merged_LLM.csv"
    
    db.init()
    asyncio.run(process_repository_tags(csv_path_dataset, 'dataset'))
    db.init()
    asyncio.run(process_repository_tags(csv_path_model, 'model'))
    

if __name__ == "__main__":
    main()