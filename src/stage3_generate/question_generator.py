"""Question generation orchestration"""

import json
from pathlib import Path
from typing import List, Optional

from loguru import logger

from ..stage2_clean.schemas import ConceptChunk
from .schemas import MCQuestion, ClozeQuestion, Question, Difficulty
from .claude_client import ClaudeClient
from .prompt_builder import build_mc_prompt, build_cloze_prompt, build_system_prompt


class QuestionGenerator:
    """Orchestrates question generation using Claude API"""

    def __init__(
        self,
        claude_client: ClaudeClient,
        config: dict
    ):
        """
        Initialize question generator.

        Args:
            claude_client: ClaudeClient instance
            config: Stage 3 configuration dict
        """
        self.client = claude_client
        self.config = config

        # Load configuration
        self.mc_template = Path(config['prompts']['multiple_choice'])
        self.cloze_template = Path(config['prompts']['fill_in_blank'])

        self.mc_questions_per_chunk = config['generation']['mc_questions_per_chunk']
        self.cloze_questions_per_chunk = config['generation']['cloze_questions_per_chunk']
        self.min_chunk_words = config['generation']['min_chunk_words']

        self.system_prompt = build_system_prompt()

        logger.info("Initialized QuestionGenerator")

    def generate_questions_for_chunk(
        self,
        chunk: ConceptChunk
    ) -> List[Question]:
        """
        Generate all questions for a concept chunk.

        Args:
            chunk: ConceptChunk to generate questions from

        Returns:
            List of generated questions (MCQuestion and ClozeQuestion)
        """
        questions = []

        # Skip if chunk is too short
        if chunk.word_count < self.min_chunk_words:
            logger.debug(
                f"Skipping chunk {chunk.concept_id}: "
                f"too short ({chunk.word_count} < {self.min_chunk_words} words)"
            )
            return questions

        # Generate multiple choice questions
        if self.mc_questions_per_chunk > 0:
            try:
                mc_questions = self._generate_multiple_choice(chunk)
                questions.extend(mc_questions)
                logger.debug(f"Generated {len(mc_questions)} MC questions for {chunk.concept_id}")
            except Exception as e:
                logger.error(f"Failed to generate MC questions for {chunk.concept_id}: {e}")

        # Generate fill-in-the-blank questions (if enabled)
        if self.cloze_questions_per_chunk > 0:
            try:
                cloze_questions = self._generate_fill_in_blank(chunk)
                questions.extend(cloze_questions)
                logger.debug(f"Generated {len(cloze_questions)} cloze questions for {chunk.concept_id}")
            except Exception as e:
                logger.error(f"Failed to generate cloze questions for {chunk.concept_id}: {e}")

        return questions

    def _generate_multiple_choice(
        self,
        chunk: ConceptChunk
    ) -> List[MCQuestion]:
        """
        Generate multiple choice questions for a chunk.

        Args:
            chunk: ConceptChunk to generate from

        Returns:
            List of MCQuestion objects
        """
        # Build prompt
        prompt = build_mc_prompt(
            chunk,
            self.mc_template,
            num_questions=self.mc_questions_per_chunk
        )

        # Call Claude API
        response = self.client.generate(
            prompt=prompt,
            system=self.system_prompt,
            max_tokens=self.config['claude']['max_tokens'],
            temperature=self.config['claude']['temperature']
        )

        # Parse JSON response
        try:
            data = self._extract_json(response)
            questions_data = data.get('questions', [])
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response for MC questions: {e}")
            logger.debug(f"Response: {response[:200]}...")
            return []

        # Create MCQuestion objects
        mc_questions = []
        for q_data in questions_data:
            try:
                question = MCQuestion(
                    question_text=q_data['question'],
                    options=q_data['options'],
                    correct_answer=q_data['correct_answer'],
                    difficulty=Difficulty(q_data['difficulty']),
                    explanation=q_data['explanation'],
                    topic=q_data['topic'],
                    source_concept_id=chunk.concept_id,
                    section_name=chunk.section_name,
                    lesson_name=chunk.lesson_name
                )
                mc_questions.append(question)
            except Exception as e:
                logger.error(f"Failed to create MCQuestion: {e}")
                logger.debug(f"Question data: {q_data}")
                continue

        return mc_questions

    def _generate_fill_in_blank(
        self,
        chunk: ConceptChunk
    ) -> List[ClozeQuestion]:
        """
        Generate fill-in-the-blank questions for a chunk.

        Args:
            chunk: ConceptChunk to generate from

        Returns:
            List of ClozeQuestion objects
        """
        # Build prompt
        prompt = build_cloze_prompt(
            chunk,
            self.cloze_template,
            num_questions=self.cloze_questions_per_chunk
        )

        # Call Claude API
        response = self.client.generate(
            prompt=prompt,
            system=self.system_prompt,
            max_tokens=self.config['claude']['max_tokens'],
            temperature=self.config['claude']['temperature']
        )

        # Parse JSON response
        try:
            data = self._extract_json(response)
            questions_data = data.get('questions', [])
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response for cloze questions: {e}")
            logger.debug(f"Response: {response[:200]}...")
            return []

        # Create ClozeQuestion objects
        cloze_questions = []
        for q_data in questions_data:
            try:
                question = ClozeQuestion(
                    cloze_text=q_data['cloze_text'],
                    answer=q_data['answer'],
                    difficulty=Difficulty(q_data['difficulty']),
                    topic=q_data['topic'],
                    source_concept_id=chunk.concept_id,
                    section_name=chunk.section_name,
                    lesson_name=chunk.lesson_name
                )
                cloze_questions.append(question)
            except Exception as e:
                logger.error(f"Failed to create ClozeQuestion: {e}")
                logger.debug(f"Question data: {q_data}")
                continue

        return cloze_questions

    def _extract_json(self, response: str) -> dict:
        """
        Extract JSON from Claude response.

        Claude sometimes wraps JSON in markdown code blocks or adds
        text before/after. This extracts the JSON reliably.

        Args:
            response: Raw response from Claude

        Returns:
            Parsed JSON dict
        """
        # Try direct parsing first
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            pass

        # Try to extract from markdown code block
        if '```json' in response:
            start = response.find('```json') + 7
            end = response.find('```', start)
            json_str = response[start:end].strip()
            return json.loads(json_str)

        # Try to extract from regular code block
        if '```' in response:
            start = response.find('```') + 3
            end = response.find('```', start)
            json_str = response[start:end].strip()
            return json.loads(json_str)

        # Try to find JSON object boundaries
        start = response.find('{')
        end = response.rfind('}') + 1
        if start != -1 and end != 0:
            json_str = response[start:end]
            return json.loads(json_str)

        # If all else fails, raise error
        raise json.JSONDecodeError("Could not find valid JSON in response", response, 0)
