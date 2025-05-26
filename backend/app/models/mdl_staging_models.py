from typing import List, Optional
import uuid
from datetime import datetime

from sqlmodel import SQLModel, Field, Column, UniqueConstraint, DateTime
from sqlalchemy import INTEGER
from sqlalchemy.dialects.postgresql import UUID, JSONB, TIMESTAMP, TEXT, FLOAT

class HFModelStaging(SQLModel, table=True):
    __tablename__ = "hf_models_staging"

    # Surrogate primary key for unique rows
    id: Optional[int] = Field(default=None, primary_key=True)

    # HuggingFace model identifier
    model_id: str = Field(
        sa_column=Column(TEXT, nullable=False, index=True),
        description="HuggingFace model ID"
    )

    # Why this model was selected as SE-relevant
    reasoning: Optional[str] = Field(
        sa_column=Column(TEXT),
        description="Filtering/selection reasoning"
    )

    # Raw tags list from HF
    tags: List[str] = Field(
        sa_column=Column(JSONB, nullable=False, default=list),
        description="HuggingFace tags"
    )

    # ML tasks inferred
    ml_tasks: List[str] = Field(
        sa_column=Column(JSONB, nullable=False, default=list),
        description="List of ML tasks mentioned"
    )

    # Model file size in bytes
    size: Optional[float] = Field(
        sa_column=Column(FLOAT),
        description="Model size (bytes)"
    )

    # Associated datasets
    dataset: List[str] = Field(
        sa_column=Column(JSONB, nullable=False, default=list),
        description="Dataset name(s)"
    )

    # ArXiv identifiers
    arxiv: List[str] = Field(
        sa_column=Column(JSONB, nullable=False, default=list),
        description="Linked arXiv paper ID(s)"
    )

    # Geographical region tags
    region: List[str] = Field(
        sa_column=Column(JSONB, nullable=False, default=list),
        description="Region metadata"
    )

    # HF popularity metrics
    downloads: Optional[float] = Field(
        sa_column=Column(FLOAT),
        description="Total download count"
    )
    likes: Optional[float] = Field(
        sa_column=Column(FLOAT),
        description="Total like count"
    )

    # Framework or library name
    library_name: Optional[str] = Field(
        sa_column=Column(TEXT),
        description="Library used by model"
    )

    # When the model was created on HF
    created_at: Optional[datetime] = Field(
        sa_column=Column(TIMESTAMP(timezone=True)),
        description="HF creation timestamp"
    )

    # Normalized metrics for better comparison
    normalized_likes: Optional[float] = Field(
        sa_column=Column(FLOAT),
        description="Likes normalized per day"
    )
    normalized_downloads: Optional[float] = Field(
        sa_column=Column(FLOAT),
        description="Downloads normalized per day"
    )

    # Composite popularity score
    popularity: Optional[float] = Field(
        sa_column=Column(FLOAT),
        description="Computed popularity score"
    )

    # SE-specific columns
    se_task: Optional[str] = Field(
        sa_column=Column(TEXT),
        description="Identified SE task"
    )
    similar_models: List[str] = Field(
        sa_column=Column(JSONB, nullable=False, default=list),
        description="List of similar model IDs"
    )
    activity: str = Field(max_length=255)

    # ETL run metadata
    fetched_at: Optional[datetime] = Field(sa_column=Column(DateTime(timezone=False)), default=datetime.now())
    run_id: uuid.UUID = Field(
        nullable=False,
        default=uuid.uuid4,
        index=True,
        description="UUID for this pipeline run"
    )


class HFModelRaw(SQLModel, table=True):
    __tablename__ = "hf_models_raw"
    __table_args__ = (UniqueConstraint("model_id", "se_task"),)

    id: Optional[int] = Field(default=None, primary_key=True)
    model_id: str = Field(index=True, nullable=False, description="HF model ID")
    se_task: Optional[str] = Field(
        sa_column=Column(TEXT),
        description="Identified SE task"
    )
    fetched_at: Optional[datetime] = Field(sa_column=Column(DateTime(timezone=False)), default=datetime.now())
    run_id: uuid.UUID = Field(
        nullable=False,
        default=uuid.uuid4,
        index=True,
        description="UUID for this pipeline run"
    )