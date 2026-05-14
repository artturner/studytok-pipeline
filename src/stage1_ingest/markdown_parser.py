"""Parse markdown files into structured chunks"""

import mistune
from pathlib import Path
from typing import List, Dict, Optional
from loguru import logger

from .schemas import LessonChunk
from .metadata_extractor import extract_section_from_path, build_chunk_id


class HeadingExtractor(mistune.HTMLRenderer):
    """Custom mistune renderer to extract headings and content"""

    def __init__(self):
        super().__init__()
        self.sections = []
        self.current_section = None

    def heading(self, text, level):
        """Capture heading and start new section"""
        # Save previous section if exists
        if self.current_section is not None:
            self.sections.append(self.current_section)

        # Start new section
        self.current_section = {
            'level': level,
            'heading': text,
            'content': []
        }
        return ''

    def paragraph(self, text):
        """Capture paragraph content"""
        if self.current_section is not None:
            self.current_section['content'].append(text + '\n\n')
        else:
            # Content before first heading - create a default section
            if not self.sections or self.sections[0]['heading'] != '_preamble_':
                self.current_section = {
                    'level': 1,
                    'heading': '_preamble_',
                    'content': [text + '\n\n']
                }
        return ''

    def list(self, text, ordered, level, start=None):
        """Capture list content"""
        if self.current_section is not None:
            self.current_section['content'].append(text + '\n')
        return ''

    def list_item(self, text, level):
        """Capture list item"""
        return f"- {text}\n"

    def block_code(self, code, info=None):
        """Capture code blocks"""
        if self.current_section is not None:
            self.current_section['content'].append(f"\n```\n{code}\n```\n")
        return ''

    def block_quote(self, text):
        """Capture block quotes"""
        if self.current_section is not None:
            self.current_section['content'].append(f"> {text}\n")
        return ''

    def finalize(self):
        """Finalize extraction - save last section"""
        if self.current_section is not None:
            self.sections.append(self.current_section)
        return self.sections


def parse_markdown_file(
    filepath: Path,
    min_chunk_words: int = 30,
    max_chunk_words: int = 1000,
    heading_levels: List[int] = [2, 3]
) -> List[LessonChunk]:
    """
    Parse a markdown file into structured lesson chunks.

    Args:
        filepath: Path to markdown file
        min_chunk_words: Minimum words per chunk
        max_chunk_words: Maximum words per chunk (split if exceeded)
        heading_levels: Which heading levels to split on (default: ## and ###)

    Returns:
        List of LessonChunk objects
    """
    logger.debug(f"Parsing markdown file: {filepath}")

    # Read file
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        logger.error(f"Failed to read {filepath}: {e}")
        return []

    # Extract metadata from path
    metadata = extract_section_from_path(filepath)

    # Parse markdown
    renderer = HeadingExtractor()
    markdown = mistune.create_markdown(renderer=renderer)
    markdown(content)
    sections = renderer.finalize()

    # Filter sections by heading level
    filtered_sections = [
        s for s in sections
        if s['level'] in heading_levels or s['heading'] == '_preamble_'
    ]

    # If no valid headings found (only preamble or nothing), treat entire file as one chunk
    non_preamble_sections = [s for s in filtered_sections if s['heading'] != '_preamble_']

    if not non_preamble_sections:
        logger.warning(f"No markdown headings found in {filepath}, using entire file as one chunk")
        return [_create_chunk_from_file(filepath, content, metadata)]

    # Create chunks from filtered sections
    chunks = []
    for idx, section in enumerate(non_preamble_sections):
        content_text = ''.join(section['content']).strip()

        # Skip empty sections
        if not content_text:
            continue

        # Skip sections that are too short
        word_count = len(content_text.split())
        if word_count < min_chunk_words:
            logger.debug(f"Skipping short section: {section['heading']} ({word_count} words)")
            continue

        # Create chunk
        chunk = LessonChunk(
            chunk_id=build_chunk_id(
                metadata['section_number'],
                metadata['lesson_number'],
                idx
            ),
            source_file=str(filepath.absolute()),
            section_number=metadata['section_number'],
            section_name=metadata['section_name'],
            lesson_number=metadata['lesson_number'],
            lesson_name=metadata['lesson_name'],
            heading_level=section['level'],
            heading_text=section['heading'],
            content=content_text,
            word_count=word_count,
            char_count=len(content_text)
        )
        chunks.append(chunk)

    logger.debug(f"Extracted {len(chunks)} chunks from {filepath}")
    return chunks


def _create_chunk_from_file(
    filepath: Path,
    content: str,
    metadata: Dict
) -> LessonChunk:
    """
    Create a single chunk from entire file when no headings are found.

    Args:
        filepath: Path to file
        content: Full file content
        metadata: Extracted metadata

    Returns:
        Single LessonChunk
    """
    content = content.strip()
    return LessonChunk(
        chunk_id=build_chunk_id(
            metadata['section_number'],
            metadata['lesson_number'],
            0
        ),
        source_file=str(filepath.absolute()),
        section_number=metadata['section_number'],
        section_name=metadata['section_name'],
        lesson_number=metadata['lesson_number'],
        lesson_name=metadata['lesson_name'],
        heading_level=1,
        heading_text=metadata['lesson_name'],
        content=content,
        word_count=len(content.split()),
        char_count=len(content)
    )


def parse_all_markdown_files(
    input_dir: Path,
    min_chunk_words: int = 30,
    max_chunk_words: int = 1000,
    heading_levels: List[int] = [2, 3]
) -> List[LessonChunk]:
    """
    Parse all markdown files in a directory.

    Args:
        input_dir: Directory containing markdown files
        min_chunk_words: Minimum words per chunk
        max_chunk_words: Maximum words per chunk
        heading_levels: Which heading levels to split on

    Returns:
        List of all LessonChunk objects from all files
    """
    all_chunks = []

    # Find all markdown files
    md_files = list(input_dir.rglob("*.md"))
    logger.info(f"Found {len(md_files)} markdown files in {input_dir}")

    # Parse each file
    for md_file in md_files:
        try:
            chunks = parse_markdown_file(
                md_file,
                min_chunk_words=min_chunk_words,
                max_chunk_words=max_chunk_words,
                heading_levels=heading_levels
            )
            all_chunks.extend(chunks)
        except Exception as e:
            logger.error(f"Failed to parse {md_file}: {e}")
            continue

    logger.info(f"Parsed {len(all_chunks)} total chunks from {len(md_files)} files")
    return all_chunks
