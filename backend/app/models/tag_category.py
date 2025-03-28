from backend.app.config import Settings, get_settings
from typing import TYPE_CHECKING, Optional, List
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from backend.app.models.repository import Tag

settings: Settings = get_settings()

class TagCategory(SQLModel, table=True):
    __tablename__ = settings.tag_category_table
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True, max_length=255)
    
    tags: List["Tag"] = Relationship(back_populates="category")