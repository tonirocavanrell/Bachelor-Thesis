from datetime import datetime
import enum

from pydantic import BaseModel
from app.config import Settings, get_settings
from typing import Optional, List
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
        default=None, foreign_key="repository.repository_id", primary_key=True
    )
    tag_id: Optional[int] = Field(
        default=None, foreign_key="tag.id", primary_key=True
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
    
"""
    Task table to store information about tasks.
    Many-to-many relationship is established through the RepositoryTaskLink table.
"""
class RepositoryTaskLink(SQLModel, table=True):
    __tablename__ = settings.repository_task_link_table
    repository_id: int = Field(foreign_key="repository.repository_id", primary_key=True)
    task_id: int = Field(foreign_key="task.task_id", primary_key=True)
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
    repository_id: int = Field(foreign_key="repository.repository_id", primary_key=True)
    model_id: str = Field(index=True, max_length=255)
    size: Optional[float] = Field(default=None)

    repository: Optional[Repository] = Relationship(back_populates="models")
    
class ModelResponse(BaseModel):
    model_id: str
    size: Optional[float]
    repository_id: int
    downloads: Optional[int]
    likes: Optional[int]
    created_at: Optional[datetime]    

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
    repository_id: int = Field(foreign_key="repository.repository_id", primary_key=True)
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
        
        
"""
TAG CATEGORIES FOR BETTER FILTERING
"""
class OtherTag(str, enum.Enum):
    endpoints_compatible      = "endpoints_compatible"
    autotrain_compatible      = "autotrain_compatible"
    eight_bit                 = "8-bit"
    four_bit                  = "4-bit"
    moe                       = "moe"
    text_generation_inference = "text-generation-inference"
    model_index               = "model-index"
    merge                     = "merge"
    custom_code               = "custom_code"
    text_embeddings_inference = "text-embeddings-inference"
    co2_eq_emissions          = "co2_eq_emissions"
    
class PipelineTag(str, enum.Enum):
    text_classification          = "text-classification"
    token_classification         = "token-classification"
    table_question_answering     = "table-question-answering"
    question_answering           = "question-answering"
    zero_shot_classification     = "zero-shot-classification"
    translation                  = "translation"
    summarization                = "summarization"
    feature_extraction           = "feature-extraction"
    text_generation              = "text-generation"
    text2text_generation         = "text2text-generation"
    fill_mask                    = "fill-mask"
    sentence_similarity          = "sentence-similarity"
    text_to_speech               = "text-to-speech"
    text_to_audio                = "text-to-audio"
    automatic_speech_recognition = "automatic-speech-recognition"
    audio_to_audio               = "audio-to-audio"
    audio_classification         = "audio-classification"
    audio_text_to_text           = "audio-text-to-text"
    voice_activity_detection     = "voice-activity-detection"
    depth_estimation             = "depth-estimation"
    image_classification         = "image-classification"
    object_detection             = "object-detection"
    image_segmentation           = "image-segmentation"
    text_to_image                = "text-to-image"
    image_to_text                = "image-to-text"
    image_to_image               = "image-to-image"
    image_to_video               = "image-to-video"
    unconditional_image_generation = "unconditional-image-generation"
    video_classification         = "video-classification"
    reinforcement_learning       = "reinforcement-learning"
    robotics                     = "robotics"
    tabular_classification       = "tabular-classification"
    tabular_regression           = "tabular-regression"
    text_ranking                 = "text-ranking"
    time_series_forecasting      = "time-series-forecasting"
    text_to_video                = "text-to-video"
    image_text_to_text           = "image-text-to-text"
    visual_question_answering    = "visual-question-answering"
    document_question_answering  = "document-question-answering"
    zero_shot_image_classification = "zero-shot-object-detection"
    graph_ml                     = "graph-ml"
    mask_generation              = "mask-generation"
    zero_shot_object_detection   = "zero-shot-object-detection"
    text_to_3d                   = "text-to-3d"
    image_to_3d                  = "image-to-3d"
    image_feature_extraction     = "image-feature-extraction"
    video_text_to_text           = "video-text-to-text"
    keypoint_detection           = "keypoint-detection"
    visual_document_retrieval    = "visual-document-retrieval"
    any_to_any                   = "any-to-any"
    
class SortField(str, enum.Enum):
    repository_id = "repository_id"
    created_at    = "created_at"
    downloads     = "downloads"
    likes         = "likes"

class SortOrder(str, enum.Enum):
    asc  = "asc"
    desc = "desc"    
