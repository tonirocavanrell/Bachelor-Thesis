from datetime import datetime
import enum

from pydantic import BaseModel
from app.config import Settings, get_settings
from typing import Dict, Optional, List
from sqlmodel import TEXT, VARCHAR, SQLModel, Field, Relationship, DateTime, UniqueConstraint
from sqlalchemy import Enum, Column

settings: Settings = get_settings()


"""
    Enumeration for repository types.
    This is used to differentiate between models and datasets.
"""

class RepositoryTypeEnum(enum.Enum):
    model = "model"
    dataset = "dataset"


"""
    Tag table to store information about tags.
    Many-to-many relationship is established through the RepositoryTagLink table.
"""
class RepositoryTagLink(SQLModel, table=True):
    __tablename__ = settings.repository_tag_link_table
    
    repository_id: Optional[int] = Field(
        default=None, foreign_key="repository.repository_id", primary_key=True, ondelete="CASCADE"
    )
    tag_id: Optional[int] = Field(
        default=None, foreign_key="tag.id", primary_key=True, ondelete="CASCADE"
    )


class Tag(SQLModel, table=True):
    __tablename__ = settings.tag_table
    id: Optional[int] = Field(default=None, primary_key=True)
    category_name: str = Field(max_length=255)
    value: str = Field(index=True, max_length=255)
    tag_type: RepositoryTypeEnum = Field(sa_column=Column(Enum(RepositoryTypeEnum), nullable=False))
    label: str = Field(max_length=255, index=True)
    
    repositories: List["Repository"] = Relationship(
        back_populates="tags",
        link_model=RepositoryTagLink
    )
    
class CategoryFilter(SQLModel):
    category: str
    options: Dict[str, str]

    
"""
    Task table to store information about tasks.
    Many-to-many relationship is established through the RepositoryTaskLink table.
"""
class RepositoryTaskLink(SQLModel, table=True):
    __tablename__ = settings.repository_task_link_table
    repository_id: int = Field(foreign_key="repository.repository_id", primary_key=True, ondelete="CASCADE")
    task_id: int = Field(foreign_key="task.task_id", primary_key=True, ondelete="CASCADE")
    reasoning: Optional[str] = Field(sa_column=Column(TEXT), description="Why this model was selected for this task")
    
class Task(SQLModel, table=True):
    __tablename__ = settings.task_table
    task_id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(sa_column=Column("name", VARCHAR(255), unique=True))
    activity: str = Field(max_length=255)

    repositories: List["Repository"] = Relationship(
        back_populates="tasks",
        link_model=RepositoryTaskLink
    )

    
class Repository(SQLModel, table=True):
    __tablename__ = settings.repository_table
    __table_args__ = (
        UniqueConstraint("external_id", "repository_type", name="uq_external_id_repository_type"),
    )

    repository_id: Optional[int] = Field(default=None, primary_key=True, index=True)
    repository_type: RepositoryTypeEnum = Field(sa_column=Column(Enum(RepositoryTypeEnum), nullable=False))
    external_id: Optional[str] = Field(default=None, max_length=255)
    downloads: Optional[int] = Field(default=None)
    likes: Optional[int] = Field(default=None)
    created_at: Optional[datetime] = Field(sa_column=Column(DateTime), default=None)
    normalized_likes: Optional[float] = Field(default=None)
    normalized_downloads: Optional[float] = Field(default=None)
    popularity: Optional[float] = Field(default=None)

    # Many-to-many relationship to Tag via the join table
    tags: List["Tag"] = Relationship(
        back_populates="repositories",
        link_model=RepositoryTagLink
    )
    tasks: List["Task"] = Relationship(
        back_populates="repositories",
        link_model=RepositoryTaskLink
    )
    
    models: List["Model"] = Relationship(back_populates="repository")
    datasets: List["Dataset"] = Relationship(back_populates="repository")


"""
    Child tables for models and datasets.
"""
class Model(SQLModel, table=True):
    """
    Model table to store information about models.
    """
    __tablename__ = settings.model_table
    repository_id: int = Field(foreign_key="repository.repository_id", primary_key=True, ondelete="CASCADE")
    model_id: str = Field(index=True, max_length=255)
    size: Optional[float] = Field(default=None)

    repository: Optional[Repository] = Relationship(back_populates="models")


class TaskWithReasoning(SQLModel):
    name: str
    reasoning: Optional[str]


class ModelResponse(BaseModel):
    model_id: str
    size: Optional[float]
    repository_id: int
    downloads: Optional[int]
    likes: Optional[int]
    created_at: Optional[datetime]
    tasks: List[TaskWithReasoning]

    class Config:
        from_attributes = True
        
class FilterModelResponse(BaseModel):
    total_count: int
    list_models: List[ModelResponse]
    
class Dataset(SQLModel, table=True):
    """
    Dataset table to store information about datasets.
    """
    __tablename__ = settings.dataset_table
    repository_id: int = Field(foreign_key="repository.repository_id", primary_key=True, ondelete="CASCADE")
    dataset_id: str = Field(index=True, max_length=255)
    author: Optional[str] = Field(default=None, max_length=255)
    
    repository: Optional[Repository] = Relationship(back_populates="datasets")
    
class DatasetResponse(BaseModel):
    dataset_id: str
    author: Optional[str]
    repository_id: int
    downloads: Optional[int]
    likes: Optional[int]
    created_at: Optional[datetime]

    class Config:
        from_attributes = True

class FilterDatasetResponse(BaseModel):
    total_count: int
    list_datasets: List[DatasetResponse]
    
class TaskGroup(BaseModel):
    name: str
    chips: List[str]


class SortField(str, enum.Enum):
    repository_id = "repository_id"
    created_at = "created_at"
    downloads = "downloads"
    likes = "likes"

class SortOrder(str, enum.Enum):
    asc  = "asc"
    desc = "desc"