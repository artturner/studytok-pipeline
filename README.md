# StudyTok Pipeline

Transform markdown course transcripts into comprehensive question banks for mobile studytok-style learning apps.

## Overview

This pipeline converts 301 markdown transcript files (~557K words) from the AWS Certified Generative AI Developer Professional course into:
- **Multiple Choice Questions** (4 options with explanations)
- **Fill-in-the-Blank Questions** (Anki-style cloze deletions)
- **Anki Decks** (.apkg format)
- **Mobile App JSON** (structured for mobile apps)

## Pipeline Stages

```
RAW TRANSCRIPT (Markdown)
    ↓  [Stage 1: Ingest + Structure]
STRUCTURED LESSON CHUNKS (JSON)
    ↓  [Stage 2: Clean + Normalize]
CLEAN CONCEPT CHUNKS (JSON)
    ↓  [Stage 3: Question Generation with Claude API]
QUESTION BANK (JSONL)
    ↓  [Stage 4: Exporters]
ANKI / MOCHI / CUSTOM MOBILE JSON
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Setup API Key

Copy the example secrets file and add your Anthropic API key:

```bash
cp config/secrets.env.example config/secrets.env
# Edit config/secrets.env and add your API key
```

Get your API key from: https://console.anthropic.com/settings/keys

### 3. Run the Pipeline

**Run all stages:**
```bash
python scripts/run_pipeline.py run
```

**Run specific stages:**
```bash
# Run only stages 1 and 2
python scripts/run_pipeline.py run --stages 1,2

# Run only question generation (stage 3)
python scripts/run_pipeline.py run --stages 3
```

**Check pipeline status:**
```bash
python scripts/run_pipeline.py status
```

### 4. Test on Small Subset First

Before running on all 301 files, test on a small subset:

1. Edit `config/pipeline_config.yaml`
2. Change `stage1.input_dir` to point to a folder with 3-5 markdown files
3. Run the pipeline
4. Review generated questions
5. Tune prompts if needed
6. Run on full dataset

## Configuration

All settings are in `config/pipeline_config.yaml`:

- **Stage 1**: Chunking parameters (min/max words, heading levels)
- **Stage 2**: Content filtering (skip patterns, filler words, technical terms)
- **Stage 3**: Claude API settings (model, rate limits, questions per chunk)
- **Stage 4**: Export formats (Anki styling, mobile JSON grouping)

## Outputs

After running the pipeline, you'll find:

```
data/
├── stage1_output/
│   └── lesson_chunks.json          # Structured chunks
├── stage2_output/
│   └── concept_chunks.json         # Cleaned chunks
├── stage3_output/
│   └── question_bank.jsonl         # Generated questions
└── stage4_output/
    ├── aws_genai_deck.apkg         # Anki deck
    ├── questions_mobile.json       # Mobile app format
    └── questions_all.jsonl         # All questions (consolidated)
```

## CLI Commands

### Run Pipeline
```bash
python scripts/run_pipeline.py run [--stages 1,2,3,4]
```

### Check Status
```bash
python scripts/run_pipeline.py status
```

### Validate Questions
```bash
python scripts/run_pipeline.py validate data/stage3_output/question_bank.jsonl
```

### Analyze Statistics
```bash
python scripts/run_pipeline.py analyze data/stage3_output/question_bank.jsonl
```

## Expected Results

Based on 301 markdown files (~557K words):

- **Stage 1**: 800-1,200 chunks (avg 250-400 words/chunk)
- **Stage 2**: 600-900 chunks after filtering (25-30% filtered)
- **Stage 3**: 1,800-2,700 questions (2 MC + 1 cloze per chunk)
  - API cost: $15-30
  - Processing time: 2-4 hours (with rate limiting)
  - With caching on re-runs: < 10 minutes
- **Stage 4**: ~2,000-2,500 Anki cards, 2-3 MB mobile JSON

## Features

### Resumability
The pipeline saves checkpoints after each stage. If interrupted (e.g., API rate limit, network error), simply run the same command again to resume from where it left off.

### Caching
LLM responses are cached to disk. Re-running stage 3 on the same content is nearly instant and costs $0.

### Quality Validation
Generated questions are automatically validated for:
- Proper format and structure
- Answer correctness
- Explanation quality
- Option diversity

### Rate Limiting
Respects Anthropic API rate limits (configurable) to avoid errors.

## Customization

### Adjust Question Generation

Edit prompt templates in `config/prompts/`:
- `multiple_choice.txt` - MC question generation
- `fill_in_blank.txt` - Cloze deletion generation

### Modify Filtering

Edit `config/pipeline_config.yaml` → `stage2`:
- Add skip patterns to filter unwanted content
- Adjust information density threshold
- Add more technical terms for better filtering

### Change Export Format

Edit `config/pipeline_config.yaml` → `stage4`:
- Customize Anki card styling
- Change mobile JSON grouping (by section/topic/difficulty)
- Enable/disable export formats

## Troubleshooting

### "ANTHROPIC_API_KEY not found"
- Make sure you created `config/secrets.env` from the example
- Add your API key: `ANTHROPIC_API_KEY=sk-ant-...`

### "Rate limit exceeded"
- The pipeline respects rate limits and will automatically retry
- If you hit limits repeatedly, reduce `rate_limit_rpm` in config

### "No chunks generated"
- Check that `stage1.input_dir` points to the correct directory
- Verify markdown files exist in the directory
- Check that files have ## or ### headings

### "Low quality questions"
- Review and edit prompt templates in `config/prompts/`
- Adjust temperature in `stage3.claude.temperature` (lower = more conservative)
- Increase `min_chunk_words` to only generate from longer chunks

## Project Structure

```
studytok-pipeline/
├── config/                      # Configuration files
│   ├── pipeline_config.yaml     # Main config
│   ├── prompts/                 # LLM prompts
│   └── secrets.env              # API keys (gitignored)
├── src/                         # Source code
│   ├── stage1_ingest/           # Markdown parsing
│   ├── stage2_clean/            # Content filtering
│   ├── stage3_generate/         # Question generation
│   ├── stage4_export/           # Export to various formats
│   ├── utils/                   # Utilities
│   └── pipeline.py              # Main orchestrator
├── scripts/                     # CLI scripts
│   └── run_pipeline.py          # Entry point
├── data/                        # Generated data (gitignored)
└── requirements.txt             # Python dependencies
```

## License

This pipeline is for educational purposes. Generated questions are based on AWS GenAI course content.

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review logs in `logs/pipeline.log`
3. Validate your configuration with `status` command
