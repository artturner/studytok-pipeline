"""Filter and analyze content quality"""

import re
from typing import List, Set, Tuple
from loguru import logger

from ..stage1_ingest.schemas import LessonChunk
from .schemas import ConceptChunk
from .text_cleaner import clean_text


def calculate_information_density(
    text: str,
    technical_terms: List[str]
) -> float:
    """
    Calculate the ratio of technical terms to total words.

    Args:
        text: Input text
        technical_terms: List of technical terms to look for

    Returns:
        Float between 0.0 and 1.0 representing information density
    """
    # Extract all words
    words = re.findall(r'\b\w+\b', text.lower())
    if not words:
        return 0.0

    # Convert technical terms to lowercase for matching
    technical_terms_lower = set(term.lower() for term in technical_terms)

    # Also match multi-word terms
    text_lower = text.lower()
    technical_count = 0

    # Count single-word matches
    for word in words:
        if word in technical_terms_lower:
            technical_count += 1

    # Count multi-word matches (e.g., "foundation model", "generative ai")
    for term in technical_terms:
        if ' ' in term and term.lower() in text_lower:
            # Count as the number of words in the term
            technical_count += len(term.split())

    # Calculate density
    density = min(technical_count / len(words), 1.0)
    return density


def extract_key_concepts(
    text: str,
    technical_terms: List[str],
    max_concepts: int = 10
) -> List[str]:
    """
    Extract key technical concepts from text.

    Args:
        text: Input text
        technical_terms: List of known technical terms
        max_concepts: Maximum number of concepts to extract

    Returns:
        List of key concepts found in text
    """
    text_lower = text.lower()
    found_concepts = []

    # Find technical terms present in the text
    for term in technical_terms:
        if term.lower() in text_lower:
            # Preserve original capitalization if possible
            match = re.search(re.escape(term), text, re.IGNORECASE)
            if match:
                found_concepts.append(match.group(0))
            else:
                found_concepts.append(term)

    # Return unique concepts, limited to max_concepts
    unique_concepts = list(dict.fromkeys(found_concepts))  # Preserve order
    return unique_concepts[:max_concepts]


def should_skip_chunk(
    chunk: LessonChunk,
    skip_patterns: List[str],
    min_chunk_words: int
) -> Tuple[bool, str]:
    """
    Determine if a chunk should be skipped.

    Args:
        chunk: LessonChunk to evaluate
        skip_patterns: List of patterns to skip
        min_chunk_words: Minimum word count

    Returns:
        Tuple of (should_skip: bool, reason: str)
    """
    content_lower = chunk.content.lower()
    heading_lower = chunk.heading_text.lower()

    # Check skip patterns in heading
    for pattern in skip_patterns:
        if re.search(pattern.lower(), heading_lower):
            return True, f"Heading matches skip pattern: {pattern}"

    # Check skip patterns in content
    for pattern in skip_patterns:
        if re.search(pattern.lower(), content_lower):
            return True, f"Content matches skip pattern: {pattern}"

    # Check minimum word count
    if chunk.word_count < min_chunk_words:
        return True, f"Too short: {chunk.word_count} words (min: {min_chunk_words})"

    return False, ""


def estimate_difficulty(
    chunk: LessonChunk,
    content: str,
    information_density: float
) -> str:
    """
    Estimate difficulty level of content.

    Args:
        chunk: Original LessonChunk
        content: Cleaned content
        information_density: Calculated information density

    Returns:
        "beginner", "intermediate", or "advanced"
    """
    # Heuristics for difficulty estimation
    section_name_lower = chunk.section_name.lower()
    lesson_name_lower = chunk.lesson_name.lower()

    # Beginner indicators
    if any(word in section_name_lower for word in ['introduction', 'fundamentals', 'overview', 'basics']):
        return "beginner"

    if any(word in lesson_name_lower for word in ['introduction', 'overview', 'what is']):
        return "beginner"

    # Advanced indicators
    if any(word in section_name_lower for word in ['advanced', 'optimization', 'governance', 'security']):
        return "advanced"

    if any(word in lesson_name_lower for word in ['optimization', 'performance', 'troubleshooting', 'advanced']):
        return "advanced"

    # High information density suggests advanced
    if information_density > 0.5:
        return "advanced"

    # Default to intermediate
    return "intermediate"


def is_hands_on_content(chunk: LessonChunk) -> bool:
    """
    Determine if content is hands-on/tutorial style.

    Args:
        chunk: LessonChunk to evaluate

    Returns:
        True if hands-on content
    """
    heading_lower = chunk.heading_text.lower()
    content_lower = chunk.content.lower()

    hands_on_indicators = [
        'hands-on',
        'hands on',
        'tutorial',
        'walkthrough',
        'step by step',
        'follow along',
        'let\'s build',
        'let\'s create'
    ]

    for indicator in hands_on_indicators:
        if indicator in heading_lower or indicator in content_lower[:200]:
            return True

    return False


def process_chunk(
    chunk: LessonChunk,
    config: dict
) -> Tuple[ConceptChunk, bool]:
    """
    Process a LessonChunk into a ConceptChunk.

    Args:
        chunk: Input LessonChunk
        config: Stage 2 configuration dict

    Returns:
        Tuple of (ConceptChunk or None, was_filtered: bool)
    """
    # Check if should skip
    should_skip, reason = should_skip_chunk(
        chunk,
        config.get('skip_patterns', []),
        config.get('min_chunk_words', 50)
    )

    if should_skip:
        logger.debug(f"Skipping chunk {chunk.chunk_id}: {reason}")
        return None, True

    # Clean text
    cleaned_content = clean_text(
        chunk.content,
        filler_words=config.get('filler_words', [])
    )

    # Calculate information density
    technical_terms = config.get('technical_terms', [])
    density = calculate_information_density(cleaned_content, technical_terms)

    # Check minimum density
    min_density = config.get('min_information_density', 0.25)
    if density < min_density:
        logger.debug(f"Skipping chunk {chunk.chunk_id}: Low information density ({density:.2f} < {min_density})")
        return None, True

    # Extract key concepts
    key_concepts = extract_key_concepts(cleaned_content, technical_terms)

    # Estimate difficulty
    difficulty = estimate_difficulty(chunk, cleaned_content, density)

    # Check if hands-on
    hands_on = is_hands_on_content(chunk)

    # Create ConceptChunk
    concept_chunk = ConceptChunk(
        concept_id=chunk.chunk_id,
        source_chunk_id=chunk.chunk_id,
        section_name=chunk.section_name,
        lesson_name=chunk.lesson_name,
        cleaned_content=cleaned_content,
        key_concepts=key_concepts,
        word_count=len(cleaned_content.split()),
        information_density=density,
        is_hands_on=hands_on,
        difficulty_estimate=difficulty
    )

    return concept_chunk, False
