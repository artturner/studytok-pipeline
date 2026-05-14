"""CLI entry point for StudyTok Pipeline"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import click
from loguru import logger

from src.pipeline import Pipeline
from src.utils.logger import setup_logger
import yaml


@click.group()
@click.option(
    '--config',
    default='config/pipeline_config.yaml',
    help='Path to pipeline configuration file'
)
@click.pass_context
def cli(ctx, config):
    """
    StudyTok Pipeline - Convert course transcripts to question bank

    This tool processes markdown course transcripts through a 4-stage pipeline:
    1. Ingest + Structure: Parse markdown files into chunks
    2. Clean + Normalize: Remove artifacts and filter content
    3. Question Generation: Use Claude API to generate questions
    4. Export: Create Anki decks and mobile app JSON

    Examples:

        \b
        # Run full pipeline
        python scripts/run_pipeline.py run

        \b
        # Run only specific stages
        python scripts/run_pipeline.py run --stages 1,2

        \b
        # Show pipeline status
        python scripts/run_pipeline.py status
    """
    # Setup logging
    with open(config, 'r') as f:
        config_data = yaml.safe_load(f)

    setup_logger(config_data['logging'])

    # Store config in context
    ctx.ensure_object(dict)
    ctx.obj['config_path'] = config


@cli.command()
@click.option(
    '--stages',
    default='1,2,3,4',
    help='Stages to run (comma-separated, e.g., "1,2" or "3")'
)
@click.pass_context
def run(ctx, stages):
    """Run the pipeline (all stages or specific stages)"""
    config_path = ctx.obj['config_path']

    logger.info("=" * 60)
    logger.info("StudyTok Pipeline - Starting")
    logger.info("=" * 60)
    logger.info(f"Configuration: {config_path}")

    # Parse stages
    stage_list = [int(s.strip()) for s in stages.split(',')]
    logger.info(f"Running stages: {stage_list}")

    # Initialize pipeline
    pipeline = Pipeline.from_config(config_path)

    # Run stages
    try:
        for stage_num in stage_list:
            if stage_num == 1:
                pipeline.run_stage_1()
            elif stage_num == 2:
                pipeline.run_stage_2()
            elif stage_num == 3:
                pipeline.run_stage_3()
            elif stage_num == 4:
                pipeline.run_stage_4()
            else:
                logger.error(f"Invalid stage number: {stage_num}")
                sys.exit(1)

        logger.info("=" * 60)
        logger.info("Pipeline completed successfully!")
        logger.info("=" * 60)

    except KeyboardInterrupt:
        logger.warning("\nPipeline interrupted by user")
        logger.info("Progress has been saved. You can resume by running the same command again.")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        logger.exception(e)
        sys.exit(1)


@cli.command()
@click.pass_context
def status(ctx):
    """Show pipeline status and checkpoint information"""
    config_path = ctx.obj['config_path']
    pipeline = Pipeline.from_config(config_path)

    # Load checkpoint
    checkpoint = pipeline._load_checkpoint()

    if checkpoint:
        logger.info("=" * 60)
        logger.info("Pipeline Status")
        logger.info("=" * 60)
        logger.info(f"Last completed stage: {checkpoint['last_completed_stage']}")
        logger.info(f"Timestamp: {checkpoint['timestamp']}")
        logger.info(f"Stage data: {checkpoint.get('stage_data', {})}")
    else:
        logger.info("No checkpoint found. Pipeline has not been run yet.")

    # Load processed chunks
    processed_ids = pipeline._load_processed_chunks()
    if processed_ids:
        logger.info(f"\nProcessed chunks: {len(processed_ids)}")


@cli.command()
@click.argument('question_bank_path', type=click.Path(exists=True))
def validate(question_bank_path):
    """Validate question bank quality"""
    import json
    from src.stage3_generate.schemas import MCQuestion, ClozeQuestion
    from src.utils.validation import validate_question

    logger.info(f"Validating question bank: {question_bank_path}")

    questions = []
    with open(question_bank_path, 'r', encoding='utf-8') as f:
        for line in f:
            question_data = json.loads(line)
            question_type = question_data.get('question_type')

            if question_type == 'multiple_choice':
                question = MCQuestion(**question_data)
            elif question_type == 'fill_in_blank':
                question = ClozeQuestion(**question_data)
            else:
                continue

            questions.append(question)

    logger.info(f"Loaded {len(questions)} questions")

    # Validate each question
    valid_count = 0
    invalid_count = 0
    errors_by_type = {}

    for question in questions:
        is_valid, errors = validate_question(question)

        if is_valid:
            valid_count += 1
        else:
            invalid_count += 1
            for error in errors:
                errors_by_type[error] = errors_by_type.get(error, 0) + 1

    logger.info("\n" + "=" * 60)
    logger.info("Validation Results")
    logger.info("=" * 60)
    logger.info(f"Valid questions: {valid_count}")
    logger.info(f"Invalid questions: {invalid_count}")
    logger.info(f"Total questions: {len(questions)}")

    if errors_by_type:
        logger.info("\nError breakdown:")
        for error, count in sorted(errors_by_type.items(), key=lambda x: x[1], reverse=True):
            logger.info(f"  - {error}: {count}")


@cli.command()
@click.argument('question_bank_path', type=click.Path(exists=True))
def analyze(question_bank_path):
    """Analyze question bank statistics"""
    import json
    from collections import Counter
    from src.stage3_generate.schemas import MCQuestion, ClozeQuestion

    logger.info(f"Analyzing question bank: {question_bank_path}")

    questions = []
    with open(question_bank_path, 'r', encoding='utf-8') as f:
        for line in f:
            question_data = json.loads(line)
            question_type = question_data.get('question_type')

            if question_type == 'multiple_choice':
                question = MCQuestion(**question_data)
            elif question_type == 'fill_in_blank':
                question = ClozeQuestion(**question_data)
            else:
                continue

            questions.append(question)

    logger.info(f"Loaded {len(questions)} questions")

    # Analyze
    question_types = Counter(q.question_type for q in questions)
    difficulties = Counter(q.difficulty.value for q in questions)
    sections = Counter(q.section_name for q in questions)
    topics = Counter(q.topic for q in questions)

    logger.info("\n" + "=" * 60)
    logger.info("Question Bank Analysis")
    logger.info("=" * 60)
    logger.info(f"Total questions: {len(questions)}")

    logger.info("\nBy type:")
    for qtype, count in question_types.most_common():
        logger.info(f"  - {qtype}: {count}")

    logger.info("\nBy difficulty:")
    for diff, count in difficulties.most_common():
        logger.info(f"  - {diff}: {count}")

    logger.info(f"\nBy section (top 10):")
    for section, count in sections.most_common(10):
        logger.info(f"  - {section}: {count}")

    logger.info(f"\nBy topic (top 10):")
    for topic, count in topics.most_common(10):
        logger.info(f"  - {topic}: {count}")


if __name__ == '__main__':
    cli(obj={})
