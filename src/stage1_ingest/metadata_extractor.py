"""Extract metadata from markdown file paths and names"""

import re
from pathlib import Path
from typing import Dict


def extract_section_from_path(filepath: Path) -> Dict[str, any]:
    """
    Extract section number and name from file path.

    Expected path format:
    .../XX_Section Name/YY_Lesson Name.md

    Args:
        filepath: Path to markdown file

    Returns:
        Dict with section_number, section_name, lesson_number, lesson_name
    """
    # Get parent directory name (section)
    parent_dir = filepath.parent.name

    # Extract section number and name
    section_match = re.match(r'^(\d+)_(.+)$', parent_dir)
    if section_match:
        section_number = int(section_match.group(1))
        section_name = section_match.group(2).replace('_', ' ')
    else:
        # Fallback: use 0 for section number
        section_number = 0
        section_name = parent_dir

    # Get filename (lesson)
    filename = filepath.stem  # Without .md extension

    # Extract lesson number and name
    lesson_match = re.match(r'^(\d+)_(.+)$', filename)
    if lesson_match:
        lesson_number = int(lesson_match.group(1))
        lesson_name = lesson_match.group(2).replace('_', ' ')
    else:
        # Fallback: use 0 for lesson number
        lesson_number = 0
        lesson_name = filename

    return {
        'section_number': section_number,
        'section_name': section_name,
        'lesson_number': lesson_number,
        'lesson_name': lesson_name
    }


def build_chunk_id(section_number: int, lesson_number: int, chunk_index: int) -> str:
    """
    Build unique chunk ID in format: {section:02d}_{lesson:02d}_{chunk:03d}

    Args:
        section_number: Section number (1-99)
        lesson_number: Lesson number (1-999)
        chunk_index: Chunk index within lesson (0-999)

    Returns:
        Formatted chunk ID string
    """
    return f"{section_number:02d}_{lesson_number:02d}_{chunk_index:03d}"
