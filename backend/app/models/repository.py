from datetime import datetime
import enum
from backend.app.config import Settings, get_settings
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship, DateTime
from sqlalchemy import Enum, Column

from backend.app.models.tag_category import TagCategory


settings: Settings = get_settings()

class RepositoryTagLink(SQLModel, table=True):
    repository_id: Optional[int] = Field(
        default=None, foreign_key="repository.repository_id", primary_key=True
    )
    tag_id: Optional[int] = Field(
        default=None, foreign_key="tag.id", primary_key=True
    )
    
class RepositoryTypeEnum(enum.Enum):
    model = "model"
    dataset = "dataset"
    
class Repository(SQLModel, table=True):
    __tablename__ = settings.repository_table

    repository_id: Optional[int] = Field(default=None, primary_key=True, index=True)
    se_tasks_found: Optional[str] = Field(default=None, max_length=255)
    mapped_activity: Optional[str] = Field(default=None, max_length=255)
    tags: Optional[str] = Field(default=None, max_length=255)  # You can keep or remove this if you won't use it
    downloads: Optional[int] = Field(default=None)
    likes: Optional[int] = Field(default=None)
    created_at: Optional[datetime] = Field(sa_column=Column(DateTime), default=None)
    normalized_likes: Optional[float] = Field(default=None)
    normalized_downloads: Optional[float] = Field(default=None)
    popularity: Optional[float] = Field(default=None)
    repository_type: RepositoryTypeEnum = Field(sa_column=Column(Enum(RepositoryTypeEnum), nullable=False))
    external_id: Optional[str] = Field(default=None, max_length=255)

    # Many-to-many relationship to Tag via the join table
    tags: List["Tag"] = Relationship(
        back_populates="repositories",
        link_model=RepositoryTagLink
    )
    
class Tag(SQLModel, table=True):
    __tablename__ = "tag"
    id: Optional[int] = Field(default=None, primary_key=True)
    category_id: int = Field(foreign_key=f"{settings.tag_category_table}.id")
    value: str = Field(index=True, max_length=255)
    
    category: Optional[TagCategory] = Relationship(back_populates="tags")
    
    repositories: List["Repository"] = Relationship(
        back_populates="tags",
        link_model=RepositoryTagLink
    )