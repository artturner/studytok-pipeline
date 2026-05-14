"""Main pipeline orchestrator"""

import json
import yaml
from pathlib import Path
from typing import List, Optional, Set
from datetime import datetime
from dotenv import load_dotenv
import os

from loguru import logger
from tqdm import tqdm

from .stage1_ingest.markdown_parser import parse_all_markdown_files
from .stage1_ingest.schemas import LessonChunk
from .stage2_clean.content_filter import process_chunk
from .stage2_clean.schemas import ConceptChunk
from .stage3_generate.claude_client import ClaudeClient
from .stage3_generate.question_generator import QuestionGenerator
from .stage3_generate.schemas import Question
from .stage4_export.anki_exporter import export_to_anki
from .stage4_export.json_exporter import export_to_jsonl, export_to_mobile_json
from .utils.validation import validate_question


class Pipeline:
    """Main pipeline orchestrator for StudyTok question generation"""

    def __init__(self, config_path: Path):
        """
        Initialize pipeline with configuration.

        Args:
            config_path: Path to pipeline_config.yaml
        """
        # Load configuration
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        # Load environment variables (API keys)
        load_dotenv('config/secrets.env')

        # Setup paths
        self.checkpoint_file = Path(self.config['pipeline']['checkpoint_file'])

        # Initialize components
        self.claude_client = None
        self.question_generator = None

        logger.info(f"Pipeline initialized with config: {config_path}")

    def run_all_stages(self):
        """Run all 4 stages of the pipeline"""
        logger.info("=" * 60)
        logger.info("Starting StudyTok Pipeline - Full Run")
        logger.info("=" * 60)

        self.run_stage_1()
        self.run_stage_2()
        self.run_stage_3()
        self.run_stage_4()

        logger.info("=" * 60)
        logger.info("Pipeline completed successfully!")
        logger.info("=" * 60)

    def run_stage_1(self):
        """Stage 1: Ingest + Structure"""
        logger.info("\n" + "=" * 60)
        logger.info("STAGE 1: Ingest + Structure")
        logger.info("=" * 60)

        config = self.config['stage1']

        # Get input directory
        input_dir = Path(config['input_dir'])
        if not input_dir.exists():
            raise FileNotFoundError(f"Input directory not found: {input_dir}")

        # Parse all markdown files
        chunks = parse_all_markdown_files(
            input_dir=input_dir,
            min_chunk_words=config.get('min_chunk_words', 30),
            max_chunk_words=config.get('max_chunk_words', 1000),
            heading_levels=config.get('heading_levels', [2, 3])
        )

        logger.info(f"Parsed {len(chunks)} chunks from markdown files")

        # Save to JSON
        output_file = Path(config['output_file'])
        output_file.parent.mkdir(parents=True, exist_ok=True)

        chunks_data = [chunk.model_dump() for chunk in chunks]
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(chunks_data, f, indent=2, default=str)

        logger.info(f"Stage 1 complete: {len(chunks)} chunks saved to {output_file}")

        # Save checkpoint
        self._save_checkpoint(1, {'chunks_count': len(chunks)})

    def run_stage_2(self):
        """Stage 2: Clean + Normalize"""
        logger.info("\n" + "=" * 60)
        logger.info("STAGE 2: Clean + Normalize")
        logger.info("=" * 60)

        config = self.config['stage2']

        # Load stage 1 output
        input_file = Path(config['input_file'])
        with open(input_file, 'r', encoding='utf-8') as f:
            chunks_data = json.load(f)

        logger.info(f"Loaded {len(chunks_data)} chunks from stage 1")

        # Process chunks
        concept_chunks = []
        filtered_count = 0

        for chunk_data in tqdm(chunks_data, desc="Cleaning chunks"):
            chunk = LessonChunk(**chunk_data)

            concept_chunk, was_filtered = process_chunk(chunk, config)

            if was_filtered:
                filtered_count += 1
            else:
                concept_chunks.append(concept_chunk)

        logger.info(
            f"Processed {len(chunks_data)} chunks: "
            f"{len(concept_chunks)} kept, {filtered_count} filtered"
        )

        # Save to JSON
        output_file = Path(config['output_file'])
        output_file.parent.mkdir(parents=True, exist_ok=True)

        concept_chunks_data = [chunk.model_dump() for chunk in concept_chunks]
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(concept_chunks_data, f, indent=2, default=str)

        logger.info(f"Stage 2 complete: {len(concept_chunks)} chunks saved to {output_file}")

        # Save checkpoint
        self._save_checkpoint(2, {
            'concept_chunks_count': len(concept_chunks),
            'filtered_count': filtered_count
        })

    def run_stage_3(self):
        """Stage 3: Question Generation"""
        logger.info("\n" + "=" * 60)
        logger.info("STAGE 3: Question Generation with Claude API")
        logger.info("=" * 60)

        config = self.config['stage3']

        # Initialize Claude client
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in environment")

        if self.claude_client is None:
            self.claude_client = ClaudeClient(
                api_key=api_key,
                model=config['claude']['model'],
                rate_limit_rpm=config['claude']['rate_limit_rpm'],
                rate_limit_tpm=config['claude']['rate_limit_tpm']
            )

        if self.question_generator is None:
            self.question_generator = QuestionGenerator(
                claude_client=self.claude_client,
                config=config
            )

        # Load stage 2 output
        input_file = Path(config['input_file'])
        with open(input_file, 'r', encoding='utf-8') as f:
            concept_chunks_data = json.load(f)

        concept_chunks = [ConceptChunk(**data) for data in concept_chunks_data]
        logger.info(f"Loaded {len(concept_chunks)} concept chunks from stage 2")

        # Load processed chunks tracker (for resumability)
        processed_ids = self._load_processed_chunks()
        logger.info(f"Already processed: {len(processed_ids)} chunks")

        # Generate questions
        all_questions = []
        validation_failures = 0

        output_file = Path(config['output_file'])
        output_file.parent.mkdir(parents=True, exist_ok=True)

        # Open JSONL file for appending
        with open(output_file, 'a', encoding='utf-8') as f:
            for chunk in tqdm(concept_chunks, desc="Generating questions"):
                # Skip if already processed
                if chunk.concept_id in processed_ids:
                    continue

                try:
                    # Generate questions for chunk
                    questions = self.question_generator.generate_questions_for_chunk(chunk)

                    # Validate questions
                    valid_questions = []
                    for question in questions:
                        is_valid, errors = validate_question(
                            question,
                            config.get('validation', {})
                        )

                        if is_valid:
                            valid_questions.append(question)
                        else:
                            validation_failures += 1
                            logger.warning(
                                f"Question validation failed: {errors[0]} "
                                f"(chunk: {chunk.concept_id})"
                            )

                    # Write valid questions to JSONL
                    for question in valid_questions:
                        question_dict = question.model_dump()
                        f.write(json.dumps(question_dict, default=str) + '\n')
                        all_questions.append(question)

                    # Mark as processed
                    processed_ids.add(chunk.concept_id)
                    self._save_processed_chunks(processed_ids)

                except Exception as e:
                    logger.error(f"Failed to generate questions for chunk {chunk.concept_id}: {e}")
                    continue

        logger.info(
            f"Stage 3 complete: {len(all_questions)} questions generated "
            f"({validation_failures} failed validation)"
        )

        # Show Claude client stats
        stats = self.claude_client.get_stats()
        logger.info(f"Claude API stats: {stats}")

        # Save checkpoint
        self._save_checkpoint(3, {
            'questions_count': len(all_questions),
            'validation_failures': validation_failures,
            'api_stats': stats
        })

    def run_stage_4(self):
        """Stage 4: Export to various formats"""
        logger.info("\n" + "=" * 60)
        logger.info("STAGE 4: Export to Anki, Mobile JSON, etc.")
        logger.info("=" * 60)

        config = self.config['stage4']

        # Load stage 3 output (JSONL)
        input_file = Path(config['input_file'])
        questions = []

        with open(input_file, 'r', encoding='utf-8') as f:
            for line in f:
                question_data = json.loads(line)

                # Reconstruct Question object based on type
                question_type = question_data.get('question_type')

                if question_type == 'multiple_choice':
                    from .stage3_generate.schemas import MCQuestion
                    question = MCQuestion(**question_data)
                elif question_type == 'fill_in_blank':
                    from .stage3_generate.schemas import ClozeQuestion
                    question = ClozeQuestion(**question_data)
                else:
                    logger.warning(f"Unknown question type: {question_type}")
                    continue

                questions.append(question)

        logger.info(f"Loaded {len(questions)} questions from stage 3")

        output_dir = Path(config['output_dir'])
        output_dir.mkdir(parents=True, exist_ok=True)

        # Export to Anki
        if config.get('anki', {}).get('enabled', True):
            anki_output = output_dir / 'aws_genai_deck.apkg'
            export_to_anki(questions, anki_output, config['anki'])
            logger.info(f"Exported to Anki: {anki_output}")

        # Export to mobile JSON
        if config.get('mobile', {}).get('enabled', True):
            mobile_output = output_dir / config['mobile'].get('output_file', 'questions_mobile.json')
            export_to_mobile_json(questions, mobile_output, config['mobile'])
            logger.info(f"Exported to mobile JSON: {mobile_output}")

        # Export to JSONL (consolidated)
        if config.get('jsonl', {}).get('enabled', True):
            jsonl_output = output_dir / config['jsonl'].get('output_file', 'questions_all.jsonl')
            export_to_jsonl(questions, jsonl_output)
            logger.info(f"Exported to JSONL: {jsonl_output}")

        logger.info(f"Stage 4 complete: exported to {output_dir}")

        # Save checkpoint
        self._save_checkpoint(4, {'questions_exported': len(questions)})

    def _save_checkpoint(self, stage: int, data: dict):
        """Save pipeline checkpoint"""
        checkpoint = {
            'last_completed_stage': stage,
            'timestamp': datetime.now().isoformat(),
            'stage_data': data
        }

        with open(self.checkpoint_file, 'w') as f:
            json.dump(checkpoint, f, indent=2)

        logger.debug(f"Checkpoint saved: stage {stage}")

    def _load_checkpoint(self) -> Optional[dict]:
        """Load pipeline checkpoint"""
        if self.checkpoint_file.exists():
            with open(self.checkpoint_file, 'r') as f:
                return json.load(f)
        return None

    def _load_processed_chunks(self) -> Set[str]:
        """Load set of already processed chunk IDs"""
        processed_file = Path('data/.processed_chunks.json')
        if processed_file.exists():
            with open(processed_file, 'r') as f:
                return set(json.load(f))
        return set()

    def _save_processed_chunks(self, processed_ids: Set[str]):
        """Save set of processed chunk IDs"""
        processed_file = Path('data/.processed_chunks.json')
        processed_file.parent.mkdir(parents=True, exist_ok=True)

        with open(processed_file, 'w') as f:
            json.dump(list(processed_ids), f)

    @classmethod
    def from_config(cls, config_path: str = 'config/pipeline_config.yaml') -> 'Pipeline':
        """Create pipeline from configuration file"""
        return cls(Path(config_path))
