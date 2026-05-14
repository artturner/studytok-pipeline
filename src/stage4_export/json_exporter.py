"""Export questions to JSON/JSONL formats for mobile app"""

import json
from pathlib import Path
from typing import List
from datetime import datetime
from collections import defaultdict

from loguru import logger

from ..stage3_generate.schemas import Question, MCQuestion, ClozeQuestion


def export_to_jsonl(
    questions: List[Question],
    output_path: Path
):
    """
    Export questions to JSONL format (one question per line).

    Args:
        questions: List of Question objects
        output_path: Path to output .jsonl file
    """
    logger.info(f"Exporting {len(questions)} questions to JSONL: {output_path}")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w', encoding='utf-8') as f:
        for question in questions:
            # Convert to dict (Pydantic model_dump)
            question_dict = question.model_dump()

            # Convert datetime to ISO string
            if 'created_at' in question_dict:
                question_dict['created_at'] = question_dict['created_at'].isoformat()

            # Write as single line JSON
            f.write(json.dumps(question_dict, ensure_ascii=False) + '\n')

    logger.info(f"Exported {len(questions)} questions to {output_path}")


def export_to_mobile_json(
    questions: List[Question],
    output_path: Path,
    config: dict
):
    """
    Export questions to mobile app JSON format.

    Args:
        questions: List of Question objects
        output_path: Path to output .json file
        config: Mobile export configuration
    """
    logger.info(f"Exporting {len(questions)} questions to mobile JSON: {output_path}")

    # Organize questions
    group_by = config.get('group_by', 'section')

    if group_by == 'section':
        organized = _group_by_section(questions)
    elif group_by == 'topic':
        organized = _group_by_topic(questions)
    elif group_by == 'difficulty':
        organized = _group_by_difficulty(questions)
    else:
        raise ValueError(f"Unknown group_by value: {group_by}")

    # Build export structure
    export_data = {
        'version': config.get('format_version', '1.0'),
        'generated_at': datetime.now().isoformat(),
        'total_questions': len(questions),
        'group_by': group_by,
        'groups': organized
    }

    # Add metadata if enabled
    if config.get('include_metadata', True):
        export_data['metadata'] = {
            'question_types': _count_by_type(questions),
            'difficulty_distribution': _count_by_difficulty(questions),
            'sections': list(_get_unique_sections(questions))
        }

    # Write to file
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(export_data, f, indent=2, ensure_ascii=False, default=str)

    logger.info(f"Exported {len(questions)} questions to {output_path}")


def _group_by_section(questions: List[Question]) -> List[dict]:
    """Group questions by section"""
    sections = defaultdict(list)

    for question in questions:
        section_name = question.section_name
        question_dict = _question_to_dict(question)
        sections[section_name].append(question_dict)

    # Convert to list format
    result = []
    for section_name, section_questions in sections.items():
        result.append({
            'group_name': section_name,
            'question_count': len(section_questions),
            'questions': section_questions
        })

    # Sort by section name
    result.sort(key=lambda x: x['group_name'])

    return result


def _group_by_topic(questions: List[Question]) -> List[dict]:
    """Group questions by topic"""
    topics = defaultdict(list)

    for question in questions:
        topic = question.topic
        question_dict = _question_to_dict(question)
        topics[topic].append(question_dict)

    # Convert to list format
    result = []
    for topic, topic_questions in topics.items():
        result.append({
            'group_name': topic,
            'question_count': len(topic_questions),
            'questions': topic_questions
        })

    # Sort by topic name
    result.sort(key=lambda x: x['group_name'])

    return result


def _group_by_difficulty(questions: List[Question]) -> List[dict]:
    """Group questions by difficulty"""
    difficulties = {
        'easy': [],
        'medium': [],
        'hard': []
    }

    for question in questions:
        difficulty = question.difficulty.value
        question_dict = _question_to_dict(question)
        difficulties[difficulty].append(question_dict)

    # Convert to list format
    result = []
    for difficulty in ['easy', 'medium', 'hard']:
        result.append({
            'group_name': difficulty.capitalize(),
            'question_count': len(difficulties[difficulty]),
            'questions': difficulties[difficulty]
        })

    return result


def _question_to_dict(question: Question) -> dict:
    """
    Convert Question to dict suitable for mobile app.

    Args:
        question: Question object

    Returns:
        Dict representation
    """
    base_dict = {
        'id': question.question_id,
        'type': question.question_type,
        'difficulty': question.difficulty.value,
        'topic': question.topic,
        'section': question.section_name,
        'lesson': question.lesson_name,
    }

    if isinstance(question, MCQuestion):
        base_dict.update({
            'question': question.question_text,
            'options': question.options,
            'correct_answer': question.correct_answer,
            'explanation': question.explanation
        })
    elif isinstance(question, ClozeQuestion):
        base_dict.update({
            'cloze_text': question.cloze_text,
            'answer': question.answer
        })

    return base_dict


def _count_by_type(questions: List[Question]) -> dict:
    """Count questions by type"""
    counts = defaultdict(int)
    for question in questions:
        counts[question.question_type] += 1
    return dict(counts)


def _count_by_difficulty(questions: List[Question]) -> dict:
    """Count questions by difficulty"""
    counts = defaultdict(int)
    for question in questions:
        counts[question.difficulty.value] += 1
    return dict(counts)


def _get_unique_sections(questions: List[Question]) -> set:
    """Get unique section names"""
    return {question.section_name for question in questions}
