"""Pydantic schemas for Stage 3: Question Generation"""

from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Dict, Literal
from enum import Enum
import uuid


class QuestionType(str, Enum):
    """Question type enumeration"""
    MULTIPLE_CHOICE = "multiple_choice"
    FILL_IN_BLANK = "fill_in_blank"


class Difficulty(str, Enum):
    """Difficulty level enumeration"""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class MCQuestion(BaseModel):
    """Multiple choice question"""

    question_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="Unique question ID (UUID)"
    )
    question_type: Literal["multiple_choice"] = "multiple_choice"

    # Question content
    question_text: str = Field(..., min_length=10)
    options: Dict[str, str] = Field(
        ...,
        description="Options dict with keys A, B, C, D"
    )
    correct_answer: Literal["A", "B", "C", "D"]

    # Metadata
    difficulty: Difficulty
    explanation: str = Field(..., min_length=20)
    topic: str = Field(..., min_length=3)

    # Source tracking
    source_concept_id: str
    section_name: str
    lesson_name: str

    # Timestamp
    created_at: datetime = Field(default_factory=datetime.now)

    @validator('options')
    def validate_options(cls, v):
        """Ensure options have exactly A, B, C, D keys"""
        if set(v.keys()) != {"A", "B", "C", "D"}:
            raise ValueError("Options must have exactly keys A, B, C, D")
        for key, value in v.items():
            if not value or len(value.strip()) == 0:
                raise ValueError(f"Option {key} cannot be empty")
        return v

    @validator('correct_answer')
    def validate_correct_answer(cls, v, values):
        """Ensure correct answer exists in options"""
        if 'options' in values and v not in values['options']:
            raise ValueError(f"Correct answer '{v}' not found in options")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "question_id": "550e8400-e29b-41d4-a716-446655440000",
                "question_type": "multiple_choice",
                "question_text": "What is the primary purpose of Amazon Bedrock?",
                "options": {
                    "A": "To train custom foundation models from scratch",
                    "B": "To provide a unified API for accessing pre-trained foundation models",
                    "C": "To store and manage vector embeddings exclusively",
                    "D": "To monitor and log all LLM inference requests"
                },
                "correct_answer": "B",
                "difficulty": "easy",
                "explanation": "Amazon Bedrock provides a fully managed service with a unified API to access multiple foundation models from various providers.",
                "topic": "Amazon Bedrock Fundamentals",
                "source_concept_id": "02_02_001",
                "section_name": "Generative AI Fundamentals and Bedrock",
                "lesson_name": "Amazon Bedrock Overview"
            }
        }


class ClozeQuestion(BaseModel):
    """Fill-in-the-blank (cloze deletion) question"""

    question_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="Unique question ID (UUID)"
    )
    question_type: Literal["fill_in_blank"] = "fill_in_blank"

    # Question content
    cloze_text: str = Field(
        ...,
        min_length=10,
        description="Text with {{c1::answer}} marker"
    )
    answer: str = Field(..., min_length=1)

    # Metadata
    difficulty: Difficulty
    topic: str = Field(..., min_length=3)

    # Source tracking
    source_concept_id: str
    section_name: str
    lesson_name: str

    # Timestamp
    created_at: datetime = Field(default_factory=datetime.now)

    @validator('cloze_text')
    def validate_cloze_format(cls, v):
        """Ensure cloze text contains {{c1::...}} marker"""
        if '{{c1::' not in v or '}}' not in v:
            raise ValueError("Cloze text must contain {{c1::answer}} marker")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "question_id": "550e8400-e29b-41d4-a716-446655440001",
                "question_type": "fill_in_blank",
                "cloze_text": "Amazon {{c1::Bedrock}} provides a unified API for accessing multiple foundation models.",
                "answer": "Bedrock",
                "difficulty": "easy",
                "topic": "Amazon Bedrock Fundamentals",
                "source_concept_id": "02_02_001",
                "section_name": "Generative AI Fundamentals and Bedrock",
                "lesson_name": "Amazon Bedrock Overview"
            }
        }


# Union type for all question types
Question = MCQuestion | ClozeQuestion
