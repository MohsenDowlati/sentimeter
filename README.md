# Sentimeter

Sentimeter is a lightweight, modular Python library for rule-based sentiment analysis of social media posts and other textual data.

The project focuses on reusable software architecture, natural language processing, SQL-based analytics, automated testing, and reproducible development workflows.

[![CI](https://github.com/MohsenDowlati/sentimeter/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/MohsenDowlati/sentimeter/actions/workflows/ci.yml)

[![Security](https://github.com/MohsenDowlati/sentimeter/actions/workflows/security.yml/badge.svg?branch=main)](https://github.com/MohsenDowlati/sentimeter/actions/workflows/security.yml)

![Python](https://img.shields.io/badge/python-3.12%20%7C%203.13%20%7C%203.14-blue)

![Coverage Gate](https://img.shields.io/badge/coverage%20gate-90%25-blue)

![MySQL](https://img.shields.io/badge/MySQL-8.4-blue)

[![Release](https://img.shields.io/github/v/release/MohsenDowlati/sentimeter)](https://github.com/MohsenDowlati/sentimeter/releases)

## Features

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
## Installation

Install Sentimeter directly from GitHub using uv:

```bash
uv add "sentimeter @ git+https://github.com/MohsenDowlati/sentimeter.git@v0.1.0"
```

Alternatively, use pip:

```bash
pip install "sentimeter @ git+https://github.com/MohsenDowlati/sentimeter.git@v0.1.0"
```

MySQL and Docker are not required for the core library.

## Quick Start

```python
from sentimeter import SentimentAnalyzer

analyzer = SentimentAnalyzer()

result = analyzer.analyze("I absolutely love this product!")

print(result.label)
print(result.compound)
print(result.to_dict())
```

## Batch Sentiment Analysis

```python
from sentimeter import SentimentAnalyzer

analyzer = SentimentAnalyzer()

results = analyzer.analyze_batch(
    [
        "Excellent product!",
        "Terrible service.",
        "The package arrived today.",
    ]
)

for result in results:
    print(result.label)
```

## Lazy Processing

For larger collections of text, use the iterator-based API:

```python
for result in analyzer.iter_analyze(posts):
    print(result.label)
```

Results are generated on demand rather than retained
in a complete output list.

## Custom Classification Thresholds

```python
from sentimeter import (
    SentimentAnalyzer,
    SentimentThresholds,
)

analyzer = SentimentAnalyzer(
    thresholds=SentimentThresholds(
        negative=-0.20,
        positive=0.20,
    )
)
```

## Custom Preprocessing

```python
from sentimeter import (
    SentimentAnalyzer,
    PreprocessingConfig,
)

analyzer = SentimentAnalyzer(
    preprocessing_config=PreprocessingConfig(
        remove_urls=False,
        remove_mentions=False,
    )
)
```

## Extensibility

Sentimeter supports custom sentiment engines through the
SentimentEngine abstract base class.

See `examples/custom_engine.py` for a complete example.

## Error Handling

```python
from sentimeter import (
    SentimentAnalyzer,
    InvalidTextError,
    SentimentEngineError,
)

analyzer = SentimentAnalyzer()

try:
    result = analyzer.analyze("Example text")
except InvalidTextError as exc:
    print(f"Invalid input: {exc}")
except SentimentEngineError as exc:
    print(f"Engine failure: {exc}")
```

## Limitations

- The default VADER engine is primarily intended for English.
- Sentiment scores are not statistical confidence probabilities.
- Sarcasm, mixed opinions, and domain-specific expressions
  may be misclassified.
- The default engine analyzes overall text sentiment rather
  than sentiment toward a specific entity.
- Batch processing raises an exception when an invalid
  input is encountered.
- Preprocessing uses lightweight text normalization rules.

## Building the Package

```bash
uv build
```

The build produces wheel and source distribution artifacts
inside the `dist/` directory.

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

## Optional MySQL Infrastructure

Sentimeter includes Docker-based MySQL infrastructure
for dataset storage and SQL analytics.

```bash
cp .env.example .env

docker compose up -d --wait

uv sync --all-extras --all-groups

uv run --extra mysql python scripts/check_database.py
```

Configure appropriate database passwords in `.env`
before starting the container.

Run database integration tests:

```bash
uv run --extra mysql pytest -m integration -v
```

The core library remains usable without MySQL or Docker.

See [Database Infrastructure](docs/database.md)
for detailed documentation.

## Optional MySQL Integration

Sentimeter provides an optional MySQL repository for storing
datasets, social media posts, and versioned sentiment predictions.

The core library does not require a database.

### Installation

```bash
uv sync --all-extras --all-groups
```

### Start MySQL

```bash
cp .env.example .env
docker compose up -d --wait
```

Configure appropriate database passwords before starting
the container.

### Repository Usage

```python
from sentimeter.integrations.mysql import (
    MySQLConfig,
    MySQLRepository,
    PostRecord,
)

config = MySQLConfig.from_env(".env")
repository = MySQLRepository(config)

dataset_id = repository.get_or_create_dataset(
    name="example",
    source_url="https://example.com",
)

repository.insert_posts(
    dataset_id,
    [
        PostRecord(
            source_record_key="001",
            raw_text="Amazing product!",
        )
    ],
)

posts = repository.fetch_posts(dataset_id)
```

### Configuration Fingerprints

Sentimeter generates deterministic SHA-256 fingerprints
for built-in VADER analysis configurations.

Fingerprints include:

- Engine name and dependency version.
- Classification thresholds.
- Text preprocessing configuration.
- Fingerprint format version.

Together with the Sentimeter library version, fingerprints
identify distinct analysis configurations.

### Duplicate Protection

Repeated imports preserve existing posts.

Repeated analyses with identical version and configuration
identifiers do not create duplicate predictions.

### End-to-End Example

```bash
uv run --extra mysql python examples/mysql_usage.py
```

See [Database Documentation](docs/database.md) for additional database documentation.

## Supported Datasets

Sentimeter supports three public sentiment datasets:

| Dataset | Expected source records |
|---|---:|
| Twitter Entity Sentiment Analysis | 75,682 |
| Twitter US Airline Sentiment | 14,640 |
| UCI Sentiment Labelled Sentences | 3,000 |
| Total | 93,322 |

See [Dataset Documentation](data/README.md) for download
instructions and attribution.

### Inspect Datasets

```bash
uv run python scripts/inspect_datasets.py --dataset all
```

### Import Datasets

```bash
docker compose up -d --wait

uv run --extra mysql python scripts/ingest.py \
    --dataset all \
    --batch-size 1000
```

### Reuse Dataset Adapters

```python
from sentimeter.datasets import create_adapter

adapter = create_adapter(
    "uci-reviews",
    "data/raw",
)

for post in adapter.iter_posts():
    print(post.entity, post.ground_truth)
```

The dataset adapters can be used independently without
connecting to MySQL.

The ingestion service supports streaming batch processing,
label normalization, validation statistics, source file
fingerprints, and duplicate-safe persistence.

See [Dataset Architecture](docs/datasets.md) for details.

## Testing

```bash
uv run pytest -v
```

## Code Quality

```bash
uv run ruff check .
uv run ruff format --check .
```

## Batch Analysis

Sentimeter supports resumable batch processing of imported
datasets using the existing MySQL repository and VADER engine.

```bash
docker compose up -d --wait

uv run --extra mysql python scripts/analyze.py \
    --dataset all \
    --batch-size 1000
```

Predictions are stored with their engine identifier,
Sentimeter version, and configuration hash.

## SQL Analytics and Reports

Generate analytical CSV reports:

```bash
uv run --extra mysql python scripts/export.py
```

Reports include sentiment distributions, dataset comparisons,
entity rankings, analysis coverage, and ground-truth agreement.

See [Analytics Documentation](docs/analytics.md).

## Evaluation and Benchmarking

Sentimeter provides an optional evaluation package for
measuring sentiment classification performance.

### Install evaluation dependencies

```bash
uv sync --locked --all-extras --all-groups
```

### Evaluate imported datasets

```bash
uv run --extra mysql --group evaluation \
    python scripts/evaluate.py --dataset all
```

### Optimize classification thresholds

```bash
uv run --extra mysql --group evaluation \
    python scripts/experiment.py --dataset all
```

### Benchmark analysis performance

```bash
uv run --extra mysql --group evaluation \
    python scripts/benchmark.py --dataset all \
    --sample-size 1000 --repetitions 5
```

### Evaluation features

- Accuracy, precision, recall and F1-score.
- Balanced accuracy and confusion matrices.
- Majority-class baseline comparison.
- Stratified calibration and holdout evaluation.
- VADER threshold optimization.
- Prediction coverage measurement.
- Processing throughput and latency benchmarking.
- Version-scoped, reproducible evaluation reports.

## Versioning

Sentimeter follows Semantic Versioning and Conventional Commits.

## License

MIT

# This Shit is Being Cooked By MOHSEN 