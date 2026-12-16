# Sentimeter

Sentimeter is a lightweight, modular Python library for rule-based sentiment analysis of social media posts and other textual data.

The project focuses on reusable software architecture, natural language processing, SQL-based analytics, automated testing, and reproducible development workflows.

## Project Status

Under active development. The public API is not yet considered stable.

## Planned Features

- Rule-based sentiment analysis using VADER.
- Positive, negative, and neutral classification.
- Configurable sentiment thresholds.
- Single-text and batch processing.
- Modular sentiment analysis engines.
- Optional MySQL integration.
- Multiple dataset ingestion.
- SQL-based sentiment analytics.
- Classification evaluation and performance reporting.

## Development Setup

Requirements:

- Python 3.12 or later
- uv
- Git
- Docker and Docker Compose for database integration

```bash
git clone https://github.com/MohsenDowlati/sentimeter.git
cd sentimeter
uv sync --all-extras --all-groups
```
## Text Preprocessing

Sentimeter provides an independently reusable text preprocessing
module designed to preserve sentiment-relevant information.

```python
from sentimeter import TextPreprocessor

preprocessor = TextPreprocessor()

text = "@MohsenDowlati I LOVE this!!! https://github.com/MohsenDowlati/sentimeter"

cleaned = preprocessor.preprocess(text)

print(cleaned)
# I LOVE this!!!
```

### Custom Configuration

```python
from sentimeter import (
    PreprocessingConfig,
    TextPreprocessor,
)

config = PreprocessingConfig(
    remove_urls=False,
    remove_mentions=False,
)

preprocessor = TextPreprocessor(config)
```

### Preprocessing Behavior

By default, the preprocessor:

- Decodes HTML entities.
- Normalizes Unicode using NFC.
- Removes common HTML tags.
- Removes URLs and user mentions.
- Normalizes hashtags while preserving their content.
- Normalizes whitespace.
- Preserves capitalization, emojis, punctuation, and negations.

Invalid input and text that becomes empty after preprocessing
raise `InvalidTextError`.

The preprocessor does not require MySQL or Docker.
It is not intended to sanitize HTML for browser rendering.

## Testing

```bash
uv run pytest -v
```

## Code Quality

```bash
uv run ruff check .
uv run ruff format --check .
```

## Versioning

Sentimeter follows Semantic Versioning and Conventional Commits.

## License

MIT

# This Shit is Being Cooked By MOHSEN 