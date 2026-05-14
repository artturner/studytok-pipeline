"""Build prompts from templates"""

from pathlib import Path
from typing import Dict

from ..stage2_clean.schemas import ConceptChunk


def load_prompt_template(template_path: Path) -> str:
    """
    Load prompt template from file.

    Args:
        template_path: Path to template file

    Returns:
        Template content as string
    """
    with open(template_path, 'r', encoding='utf-8') as f:
        return f.read()


def build_mc_prompt(
    chunk: ConceptChunk,
    template_path: Path,
    num_questions: int = 2
) -> str:
    """
    Build multiple choice question generation prompt.

    Args:
        chunk: ConceptChunk to generate questions from
        template_path: Path to MC prompt template
        num_questions: Number of questions to generate

    Returns:
        Formatted prompt string
    """
    template = load_prompt_template(template_path)

    # Fill in template
    prompt = template.format(
        cleaned_content=chunk.cleaned_content,
        section_name=chunk.section_name,
        lesson_name=chunk.lesson_name,
        difficulty_estimate=chunk.difficulty_estimate,
        num_questions=num_questions
    )

    return prompt


def build_cloze_prompt(
    chunk: ConceptChunk,
    template_path: Path,
    num_questions: int = 1
) -> str:
    """
    Build fill-in-the-blank question generation prompt.

    Args:
        chunk: ConceptChunk to generate questions from
        template_path: Path to cloze prompt template
        num_questions: Number of questions to generate

    Returns:
        Formatted prompt string
    """
    template = load_prompt_template(template_path)

    # Fill in template
    prompt = template.format(
        cleaned_content=chunk.cleaned_content,
        section_name=chunk.section_name,
        lesson_name=chunk.lesson_name,
        difficulty_estimate=chunk.difficulty_estimate,
        num_questions=num_questions
    )

    return prompt


def build_system_prompt() -> str:
    """
    Build system prompt for question generation.

    Returns:
        System prompt string
    """
    return """You are an expert educational content creator specializing in AWS Generative AI certification exam preparation. Your goal is to create high-quality study questions that help students master complex technical concepts."""
