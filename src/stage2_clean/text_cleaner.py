"""Clean and normalize text content"""

import re
from typing import List
import ftfy


def normalize_whitespace(text: str) -> str:
    """
    Normalize whitespace in text.

    - Collapse multiple spaces to single space
    - Collapse multiple newlines to maximum 2
    - Remove leading/trailing whitespace

    Args:
        text: Input text

    Returns:
        Normalized text
    """
    # Fix encoding issues first
    text = ftfy.fix_text(text)

    # Collapse multiple spaces
    text = re.sub(r' +', ' ', text)

    # Collapse multiple newlines (max 2 for paragraph breaks)
    text = re.sub(r'\n{3,}', '\n\n', text)

    # Remove spaces at line endings
    text = re.sub(r' +\n', '\n', text)

    # Strip leading/trailing whitespace
    text = text.strip()

    return text


def remove_filler_words(text: str, filler_words: List[str]) -> str:
    """
    Remove filler words from transcribed text.

    Args:
        text: Input text
        filler_words: List of filler words to remove (e.g., ["uh", "um"])

    Returns:
        Text with filler words removed
    """
    # Create pattern for filler words (case-insensitive, word boundaries)
    pattern = r'\b(' + '|'.join(re.escape(word) for word in filler_words) + r')\b'

    # Remove filler words
    text = re.sub(pattern, '', text, flags=re.IGNORECASE)

    # Clean up resulting double spaces
    text = re.sub(r' +', ' ', text)

    return text


def fix_transcription_errors(text: str) -> str:
    """
    Fix common transcription errors and artifacts.

    Args:
        text: Input text

    Returns:
        Text with common errors fixed
    """
    # Common AWS service name corrections
    corrections = {
        r'\bbed rock\b': 'Bedrock',
        r'\bsage maker\b': 'SageMaker',
        r'\bs3\b': 'S3',
        r'\bec2\b': 'EC2',
        r'\blam bda\b': 'Lambda',
        r'\bdynamo db\b': 'DynamoDB',
        r'\bopen search\b': 'OpenSearch',
        r'\bcloud watch\b': 'CloudWatch',
        r'\bcloud trail\b': 'CloudTrail',
        r'\bstep functions\b': 'Step Functions',
        r'\bevent bridge\b': 'EventBridge',
        r'\bapi gateway\b': 'API Gateway',
        r'\bcode pipeline\b': 'CodePipeline',
        r'\bcode build\b': 'CodeBuild',
        r'\bcode deploy\b': 'CodeDeploy',
    }

    for pattern, replacement in corrections.items():
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)

    # Fix spacing around punctuation
    text = re.sub(r'\s+([.,;:!?])', r'\1', text)
    text = re.sub(r'([.,;:!?])([A-Za-z])', r'\1 \2', text)

    return text


def remove_formatting_artifacts(text: str) -> str:
    """
    Remove markdown and other formatting artifacts.

    Args:
        text: Input text

    Returns:
        Text with formatting artifacts removed
    """
    # Remove markdown bold/italic markers (but keep the text)
    text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)
    text = re.sub(r'\*([^*]+)\*', r'\1', text)
    text = re.sub(r'__([^_]+)__', r'\1', text)
    text = re.sub(r'_([^_]+)_', r'\1', text)

    # Remove inline code markers (but keep the code)
    text = re.sub(r'`([^`]+)`', r'\1', text)

    # Remove image/link references but keep alt text
    text = re.sub(r'!\[([^\]]*)\]\([^\)]+\)', r'\1', text)
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)

    return text


def clean_text(
    text: str,
    filler_words: List[str] = None
) -> str:
    """
    Apply all cleaning operations to text.

    Args:
        text: Input text
        filler_words: Optional list of filler words to remove

    Returns:
        Fully cleaned text
    """
    # Apply cleaning operations in order
    text = remove_formatting_artifacts(text)
    text = fix_transcription_errors(text)

    if filler_words:
        text = remove_filler_words(text, filler_words)

    text = normalize_whitespace(text)

    return text
