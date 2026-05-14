"""Pydantic schemas for Stage 2: Clean + Normalize"""

from pydantic import BaseModel, Field
from typing import List, Optional


class ConceptChunk(BaseModel):
    """Cleaned and normalized concept chunk ready for question generation"""

    concept_id: str = Field(
        ...,
        description="Same as chunk_id from stage 1"
    )
    source_chunk_id: str = Field(
        ...,
        description="Reference to original LessonChunk"
    )

    # Metadata from original chunk
    section_name: str
    lesson_name: str

    # Cleaned content
    cleaned_content: str = Field(
        ...,
        min_length=50,
        description="Cleaned and normalized content"
    )

    # Extracted concepts
    key_concepts: List[str] = Field(
        default_factory=list,
        description="Key technical terms and concepts identified"
    )

    # Statistics
    word_count: int = Field(..., ge=0)
    information_density: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Ratio of technical terms to total words"
    )

    # Flags
    is_hands_on: bool = Field(
        default=False,
        description="Whether this is hands-on/tutorial content"
    )
    difficulty_estimate: str = Field(
        default="intermediate",
        description="Estimated difficulty: beginner, intermediate, or advanced"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "concept_id": "02_02_001",
                "source_chunk_id": "02_02_001",
                "section_name": "Generative AI Fundamentals and Bedrock",
                "lesson_name": "Amazon Bedrock Overview",
                "cleaned_content": "Amazon Bedrock provides an abstraction layer around foundation models...",
                "key_concepts": ["Amazon Bedrock", "foundation models", "unified API", "serverless"],
                "word_count": 298,
                "information_density": 0.45,
                "is_hands_on": False,
                "difficulty_estimate": "intermediate"
            }
        }
