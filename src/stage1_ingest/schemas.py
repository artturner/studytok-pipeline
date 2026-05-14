"""Pydantic schemas for Stage 1: Ingest + Structure"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class LessonChunk(BaseModel):
    """Structured representation of a markdown content chunk"""

    chunk_id: str = Field(
        ...,
        description="Unique identifier: {section:02d}_{lesson:02d}_{chunk:03d}"
    )
    source_file: str = Field(
        ...,
        description="Absolute path to source markdown file"
    )

    # Section metadata
    section_number: int = Field(..., ge=1, le=99)
    section_name: str

    # Lesson metadata
    lesson_number: int = Field(..., ge=1, le=999)
    lesson_name: str

    # Content structure
    heading_level: int = Field(..., ge=1, le=6, description="Markdown heading level (1-6)")
    heading_text: str = Field(..., description="The text of the heading")
    content: str = Field(..., min_length=10, description="The content under this heading")

    # Statistics
    word_count: int = Field(..., ge=0)
    char_count: int = Field(..., ge=0)

    # Timestamp
    created_at: datetime = Field(default_factory=datetime.now)

    class Config:
        json_schema_extra = {
            "example": {
                "chunk_id": "02_02_001",
                "source_file": "C:/Users/arttu/studytok-pipeline/Course.../02_Amazon Bedrock Overview.md",
                "section_number": 2,
                "section_name": "Generative AI Fundamentals and Bedrock",
                "lesson_number": 2,
                "lesson_name": "Amazon Bedrock Overview",
                "heading_level": 2,
                "heading_text": "What is Amazon Bedrock",
                "content": "Amazon Bedrock is a fully managed service that provides...",
                "word_count": 342,
                "char_count": 2145,
                "created_at": "2025-12-31T12:00:00"
            }
        }
