import sys;
print(sys.path)
import requests
from sqlmodel import Session, SQLModel, select
from backend.app.db import engine
from backend.app.models.tag_category import TagCategory
from backend.app.models.repository import Tag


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
    
def process_tags(data: dict, session: Session):
    """
    Given a dictionary of {category: [tag_value]},
    insert the TagCategory and Tag tables.
    """
    for category_name, tags_list in data.items():
        statement = select(TagCategory).where(TagCategory.name == category_name)
        category = session.exec(statement).first()

        if not category:
            category = TagCategory(name=category_name)
            session.add(category)
            session.commit()
            session.refresh(category)

        for tag in tags_list:
            tag_id = tag["id"]
            tag_stmt = select(Tag).where(
                Tag.category_id == category.id, Tag.value == tag_id
            )
            exists = session.exec(tag_stmt).first()

            if not exists:
                new_tag = Tag(category_id=category.id, value=tag_id)
                session.add(new_tag)

        session.commit()
        
def main():
    # Create tables if they do not exist.
    SQLModel.metadata.create_all(engine)
    
    # Define the endpoint for model tags.
    models_tags_url = "https://huggingface.co/api/models-tags-by-type"
    print("Fetching model tags...")
    tags_data = fetch_tags(models_tags_url)
    if tags_data:
        with Session(engine) as session:
            process_tags(tags_data, session)
        print("Tags have been successfully fetched and stored in the database.")
    else:
        print("No tag data was retrieved.")

if __name__ == "__main__":
    main()