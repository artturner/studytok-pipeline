"""Export questions to Anki deck format"""

import genanki
import random
from pathlib import Path
from typing import List

from loguru import logger

from ..stage3_generate.schemas import MCQuestion, ClozeQuestion, Question


# Define Anki card models
def create_mc_model(model_id: int, styling: dict) -> genanki.Model:
    """
    Create Anki model for multiple choice questions.

    Args:
        model_id: Unique model ID
        styling: Dict with CSS styling options

    Returns:
        genanki.Model instance
    """
    return genanki.Model(
        model_id,
        'AWS GenAI MC',
        fields=[
            {'name': 'Question'},
            {'name': 'OptionA'},
            {'name': 'OptionB'},
            {'name': 'OptionC'},
            {'name': 'OptionD'},
            {'name': 'CorrectAnswer'},
            {'name': 'Explanation'},
            {'name': 'Topic'},
            {'name': 'Difficulty'},
            {'name': 'Section'},
        ],
        templates=[
            {
                'name': 'Card 1',
                'qfmt': f'''
                    <div class="question">{{{{Question}}}}</div>
                    <div class="options">
                        <div class="option">A) {{{{OptionA}}}}</div>
                        <div class="option">B) {{{{OptionB}}}}</div>
                        <div class="option">C) {{{{OptionC}}}}</div>
                        <div class="option">D) {{{{OptionD}}}}</div>
                    </div>
                    <div class="metadata">
                        <span class="difficulty {{{{Difficulty}}}}">{{{{Difficulty}}}}</span>
                        <span class="topic">{{{{Topic}}}}</span>
                    </div>
                ''',
                'afmt': '''
                    {{FrontSide}}
                    <hr>
                    <div class="answer">
                        <strong>Correct Answer: {{CorrectAnswer}}</strong>
                    </div>
                    <div class="explanation">{{Explanation}}</div>
                ''',
            },
        ],
        css=f'''
            .card {{
                font-family: {styling.get('font_family', 'Arial')};
                font-size: {styling.get('font_size', '20px')};
                text-align: left;
                color: {styling.get('question_color', '#000000')};
                background-color: {styling.get('background_color', '#ffffff')};
            }}
            .question {{
                font-weight: bold;
                margin-bottom: 20px;
                font-size: 1.1em;
            }}
            .options {{
                margin: 15px 0;
            }}
            .option {{
                margin: 8px 0;
                padding: 10px;
                background: #f5f5f5;
                border-radius: 5px;
                border-left: 3px solid #ccc;
            }}
            .answer {{
                color: {styling.get('answer_color', '#2e7d32')};
                font-size: 1.1em;
                margin: 15px 0;
                padding: 10px;
                background: #e8f5e9;
                border-radius: 5px;
            }}
            .explanation {{
                background: #e3f2fd;
                padding: 15px;
                border-radius: 5px;
                margin-top: 10px;
                line-height: 1.5;
            }}
            .metadata {{
                margin-top: 15px;
                font-size: 0.9em;
            }}
            .difficulty {{
                padding: 4px 8px;
                border-radius: 3px;
                font-size: 14px;
                font-weight: bold;
            }}
            .difficulty.easy {{
                background: #c8e6c9;
                color: #1b5e20;
            }}
            .difficulty.medium {{
                background: #fff9c4;
                color: #f57f17;
            }}
            .difficulty.hard {{
                background: #ffcdd2;
                color: #b71c1c;
            }}
            .topic {{
                font-size: 14px;
                color: #666;
                margin-left: 10px;
                font-style: italic;
            }}
        '''
    )


def create_cloze_model(model_id: int) -> genanki.Model:
    """
    Create Anki model for cloze deletion questions.

    Args:
        model_id: Unique model ID

    Returns:
        genanki.Model instance (built-in Cloze model)
    """
    # For cloze, we'll use a custom model instead of built-in
    return genanki.Model(
        model_id,
        'AWS GenAI Cloze',
        fields=[
            {'name': 'Text'},
            {'name': 'Extra'},
        ],
        templates=[
            {
                'name': 'Cloze',
                'qfmt': '{{cloze:Text}}<br><br>{{Extra}}',
                'afmt': '{{cloze:Text}}<br><br>{{Extra}}',
            },
        ],
        model_type=genanki.Model.CLOZE,
        css='''
            .card {
                font-family: Arial;
                font-size: 20px;
                text-align: left;
                color: black;
                background-color: white;
                padding: 20px;
            }
            .cloze {
                font-weight: bold;
                color: #2e7d32;
            }
        '''
    )


def export_to_anki(
    questions: List[Question],
    output_path: Path,
    config: dict
):
    """
    Export questions to Anki deck (.apkg file).

    Args:
        questions: List of Question objects
        output_path: Path to output .apkg file
        config: Anki configuration dict
    """
    logger.info(f"Exporting {len(questions)} questions to Anki deck: {output_path}")

    # Create deck
    deck_id = config.get('model_id', random.randrange(1 << 30, 1 << 31))
    deck = genanki.Deck(
        deck_id,
        config.get('deck_name', 'AWS GenAI Professional')
    )

    # Create models
    styling = config.get('styling', {})
    mc_model = create_mc_model(deck_id + 1, styling)
    cloze_model = create_cloze_model(deck_id + 2)

    # Add questions to deck
    mc_count = 0
    cloze_count = 0

    for question in questions:
        if isinstance(question, MCQuestion):
            note = _create_mc_note(question, mc_model, config)
            deck.add_note(note)
            mc_count += 1

        elif isinstance(question, ClozeQuestion):
            note = _create_cloze_note(question, cloze_model)
            deck.add_note(note)
            cloze_count += 1

    # Generate package
    output_path.parent.mkdir(parents=True, exist_ok=True)
    package = genanki.Package(deck)
    package.write_to_file(str(output_path))

    logger.info(f"Exported {mc_count} MC + {cloze_count} cloze = {mc_count + cloze_count} cards to {output_path}")


def _create_mc_note(
    question: MCQuestion,
    model: genanki.Model,
    config: dict
) -> genanki.Note:
    """
    Create Anki note for multiple choice question.

    Args:
        question: MCQuestion object
        model: Anki model
        config: Configuration dict

    Returns:
        genanki.Note instance
    """
    # Build tags
    tags = [
        question.section_name.replace(' ', '_'),
        question.difficulty.value,
        'multiple_choice'
    ]

    # Create note
    note = genanki.Note(
        model=model,
        fields=[
            question.question_text,
            question.options['A'],
            question.options['B'],
            question.options['C'],
            question.options['D'],
            question.correct_answer,
            question.explanation if config.get('include_explanations', True) else '',
            question.topic,
            question.difficulty.value,
            question.section_name,
        ],
        tags=tags
    )

    return note


def _create_cloze_note(
    question: ClozeQuestion,
    model: genanki.Model
) -> genanki.Note:
    """
    Create Anki note for cloze deletion question.

    Args:
        question: ClozeQuestion object
        model: Anki model

    Returns:
        genanki.Note instance
    """
    # Build tags
    tags = [
        question.section_name.replace(' ', '_'),
        question.difficulty.value,
        'cloze'
    ]

    # Extra info
    extra = f"<small><i>{question.topic} ({question.difficulty.value})</i></small>"

    # Create note
    note = genanki.Note(
        model=model,
        fields=[
            question.cloze_text,
            extra
        ],
        tags=tags
    )

    return note
