"""Question quality validation"""

from typing import Tuple, List

from ..stage3_generate.schemas import MCQuestion, ClozeQuestion


def validate_mc_question(
    question: MCQuestion,
    config: dict = None
) -> Tuple[bool, List[str]]:
    """
    Validate multiple choice question quality.

    Args:
        question: MCQuestion to validate
        config: Optional validation configuration

    Returns:
        Tuple of (is_valid: bool, errors: List[str])
    """
    errors = []

    # Use default config if none provided
    if config is None:
        config = {
            'min_question_words': 5,
            'min_explanation_words': 10,
            'max_option_length_ratio': 5.0
        }

    # Check question length
    question_words = len(question.question_text.split())
    if question_words < config.get('min_question_words', 5):
        errors.append(f"Question too short: {question_words} words")

    # Check question text quality
    if question.question_text.strip().endswith('?') is False:
        errors.append("Question should end with a question mark")

    # Check options
    if len(question.options) != 4:
        errors.append(f"Must have exactly 4 options, got {len(question.options)}")

    # Check option quality
    option_lengths = [len(v) for v in question.options.values()]
    if max(option_lengths) > 0 and min(option_lengths) > 0:
        length_ratio = max(option_lengths) / min(option_lengths)
        max_ratio = config.get('max_option_length_ratio', 5.0)
        if length_ratio > max_ratio:
            errors.append(
                f"Option length variation too high: {length_ratio:.1f}x "
                f"(max: {max_ratio}x) - may indicate poor distractors"
            )

    # Check for empty options
    for key, value in question.options.items():
        if not value or len(value.strip()) == 0:
            errors.append(f"Option {key} is empty")

    # Check correct answer
    if question.correct_answer not in question.options:
        errors.append(f"Correct answer '{question.correct_answer}' not in options")

    # Check explanation
    explanation_words = len(question.explanation.split())
    if explanation_words < config.get('min_explanation_words', 10):
        errors.append(f"Explanation too short: {explanation_words} words")

    # Check for suspicious patterns (skip short/common words — math options legitimately
    # share first words like "sin", "cos", "the", "a", etc.)
    first_words = [v.split()[0].lower() if v.split() else '' for v in question.options.values()]
    if len(set(first_words)) == 1 and first_words[0]:
        shared = first_words[0].strip('()[].,')
        # Only flag if the shared first word is unusually long (>12 chars), suggesting
        # copy-pasted stems rather than naturally similar option structures
        if len(shared) > 12:
            errors.append("All options start with same word (suspicious pattern)")

    # Check topic
    if not question.topic or len(question.topic) < 3:
        errors.append("Topic missing or too short")

    return len(errors) == 0, errors


def validate_cloze_question(
    question: ClozeQuestion,
    config: dict = None
) -> Tuple[bool, List[str]]:
    """
    Validate fill-in-the-blank question quality.

    Args:
        question: ClozeQuestion to validate
        config: Optional validation configuration

    Returns:
        Tuple of (is_valid: bool, errors: List[str])
    """
    errors = []

    # Check cloze format
    if '{{c1::' not in question.cloze_text or '}}' not in question.cloze_text:
        errors.append("Cloze text must contain {{c1::answer}} marker")

    # Check answer matches cloze marker
    # Extract answer from cloze text
    try:
        start = question.cloze_text.index('{{c1::') + 6
        end = question.cloze_text.index('}}', start)
        cloze_answer = question.cloze_text[start:end]

        # Compare (case-insensitive, stripped)
        if cloze_answer.strip().lower() != question.answer.strip().lower():
            errors.append(
                f"Answer field '{question.answer}' doesn't match "
                f"cloze marker '{cloze_answer}'"
            )
    except (ValueError, IndexError):
        errors.append("Could not extract answer from cloze marker")

    # Check answer quality
    if not question.answer or len(question.answer.strip()) == 0:
        errors.append("Answer is empty")

    if len(question.answer.split()) > 10:
        errors.append(
            f"Answer too long ({len(question.answer.split())} words) - "
            "cloze answers should be concise"
        )

    # Check context length
    text_without_marker = question.cloze_text.replace(f'{{{{c1::{cloze_answer}}}}}', '[...]')
    context_words = len(text_without_marker.split())
    if context_words < 5:
        errors.append("Context too short - need more context around the blank")

    # Check topic
    if not question.topic or len(question.topic) < 3:
        errors.append("Topic missing or too short")

    return len(errors) == 0, errors


def validate_question(question, config: dict = None) -> Tuple[bool, List[str]]:
    """
    Validate any question type.

    Args:
        question: Question to validate (MCQuestion or ClozeQuestion)
        config: Optional validation configuration

    Returns:
        Tuple of (is_valid: bool, errors: List[str])
    """
    if isinstance(question, MCQuestion):
        return validate_mc_question(question, config)
    elif isinstance(question, ClozeQuestion):
        return validate_cloze_question(question, config)
    else:
        return False, [f"Unknown question type: {type(question)}"]
