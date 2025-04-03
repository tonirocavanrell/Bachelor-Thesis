import requests
import json
from sqlmodel import Session, SQLModel, create_engine, select
from backend.app.models.repository import Tag
from backend.app.db import engine

def fetch_tags(endpoint_url):
    """
    Fetch tags from a given endpoint.
    Returns the parsed JSON data or an empty dict on failure.
    """
    response = requests.get(endpoint_url)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Error fetching data from {endpoint_url}: {response.status_code}")
        return {}
    
def parse_tag(raw_tag: str) -> str:
    """
    If raw_tag looks like 'category:value', split it.
    Otherwise, default category_name = 'other' (or something appropriate).
    """
    if ":" in raw_tag:
        category_name, tag_value = raw_tag.split(":", 1)
        tag_value = tag_value
    else:
        return raw_tag
    return tag_value    

def process_tags(data: dict, session: Session, tag_type: str):
    """
    Given a dictionary of {category: [tag_value]},
    insert the Tag tables.
    """
    for category_name, tags_list in data.items():        
        for tag in tags_list:
            tag_id = parse_tag(tag["id"])
            tag_label = tag["label"]
            statement = select(Tag).where(
                Tag.category_name == category_name,
                Tag.value == tag_id,
                Tag.tag_type == tag_type
            )
            exists = session.exec(statement).first()
            if not exists:
                new_tag = Tag(category_name=category_name, value=tag_id, tag_type=tag_type, label=tag_label)
                session.add(new_tag)
        session.commit()
        
def main():
    # Create tables if they do not exist.
    SQLModel.metadata.create_all(engine)
    
    # Define the endpoint for model tags.
    endpoints = [
        {
            "url": "https://huggingface.co/api/models-tags-by-type",
            "tag_type": "model"
        },
        {
            "url": "https://huggingface.co/api/datasets-tags-by-type",
            "tag_type": "dataset"
        }
    ]
    for endpoint in endpoints:
        print(f"Fetching tags for {endpoint['tag_type']}...")
        tags_data = fetch_tags(endpoint["url"])
        if tags_data:
            with Session(engine) as session:
                process_tags(tags_data, session, endpoint["tag_type"])
            print(f"{endpoint['tag_type'].capitalize()} tags have been successfully fetched and stored.")
        else:
            print(f"No tag data was retrieved for {endpoint['tag_type']}.")

if __name__ == "__main__":
    main()