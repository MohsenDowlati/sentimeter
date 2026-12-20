# Sentimeter

**A modular, reusable Python sentiment analysis library with optional MySQL integration, multi-dataset processing, SQL analytics, evaluation, and benchmarking.**

Sentimeter provides an extensible architecture for analyzing English-language text and classifying sentiment as positive, negative, or neutral.

The project combines natural language processing, relational database engineering, automated data pipelines, software testing, continuous integration, security scanning, and reproducible evaluation within a single Python library.

[![CI](https://github.com/MohsenDowlati/sentimeter/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/MohsenDowlati/sentimeter/actions/workflows/ci.yml)

[![Security](https://github.com/MohsenDowlati/sentimeter/actions/workflows/security.yml/badge.svg?branch=main)](https://github.com/MohsenDowlati/sentimeter/actions/workflows/security.yml)

![Python](https://img.shields.io/badge/python-3.12%20%7C%203.13%20%7C%203.14-blue)

![Coverage Gate](https://img.shields.io/badge/coverage%20gate-90%25-blue)

![MySQL](https://img.shields.io/badge/MySQL-8.4-blue)

[![Release](https://img.shields.io/github/v/release/MohsenDowlati/sentimeter)](https://github.com/MohsenDowlati/sentimeter/releases)


## Features

- Standalone sentiment analysis without database dependencies.
- VADER-based sentiment classification.
- Configurable text preprocessing and classification thresholds.
- Structured sentiment results and confidence-related scores.
- Modular dataset adapters.
- MySQL-based persistence and SQL analytics.
- Idempotent dataset ingestion.
- Batch sentiment processing.
- Versioned analysis configurations.
- Classification evaluation and confusion matrices.
- Performance benchmarking.
- CSV report generation.
- Docker-based database infrastructure.
- Automated testing and continuous integration.
- Dependency vulnerability auditing and source code security scanning.
- Semantic versioning and reproducible package distribution.

## Architecture

```mermaid
flowchart TD
    A[Python Application] --> B[Sentimeter Public API]
    C[CLI Scripts] --> B
    D[Raw Datasets] --> E[Dataset Adapters]
    E --> F[(MySQL)]
    F --> G[Batch Processor]
    G --> B
    B --> H[Preprocessing]
    H --> I[VADER Engine]
    I --> J[Sentiment Result]
    J --> K[External Application]
    J --> F
    F --> L[SQL Analytics]
    F --> M[Evaluation]
    L --> N[CSV Reports]
    M --> O[Metrics and Benchmarks]
```

Sentimeter separates core sentiment classification from database integration, allowing the library to be embedded into other applications without requiring the complete analytics infrastructure.

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| NLP engine | VADER |
| Database | MySQL |
| Database connector | MySQL Connector/Python |
| Infrastructure | Docker and Docker Compose |
| Dependency management | uv |
| Testing | Pytest |
| Coverage | pytest-cov |
| Code quality | Ruff |
| Static analysis | Mypy |
| Security scanning | Bandit and pip-audit |
| Continuous integration | GitHub Actions |
| Package distribution | Wheel and source distribution |

## Installation

### Install from GitHub

```bash
pip install git+https://github.com/YOUR_USERNAME/sentimeter.git@v1.0.0
```

### Install with optional MySQL integration

```bash
pip install "sentimeter[mysql] @ git+https://github.com/YOUR_USERNAME/sentimeter.git@v1.0.0"
```

### Development installation

Requirements:

- Supported Python version
- uv
- Git
- Docker and Docker Compose for database workflows

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/sentimeter.git
cd sentimeter
```

Synchronize dependencies:

```bash
uv sync --locked --all-extras --all-groups
```

## Quick Start

```python
from sentimeter import SentimentAnalyzer

analyzer = SentimentAnalyzer()

result = analyzer.analyze(
    "This product is absolutely amazing!"
)

print(result.label.value)
print(result)
```

Sentimeter can be used as a standalone library without starting a MySQL server.

## Batch Analysis

```python
from sentimeter import SentimentAnalyzer

analyzer = SentimentAnalyzer()

texts = [
    "Excellent service!",
    "This was a terrible experience.",
    "The package arrived on Monday.",
]

results = [
    analyzer.analyze(text)
    for text in texts
]

for text, result in zip(texts, results):
    print(text, result.label.value)
```

## Sentiment Classification

Sentimeter uses VADER compound sentiment scores within the range of -1 to +1.

| Sentiment | Default threshold |
|---|---|
| Positive | Compound score >= 0.05 |
| Neutral | -0.05 < compound score < 0.05 |
| Negative | Compound score <= -0.05 |

Classification thresholds can be configured for different analytical requirements.

## Database Setup

Create the local environment configuration:

```bash
cp .env.example .env
```

Review the database configuration and start MySQL:

```bash
docker compose up -d --wait
```

Verify container status:

```bash
docker compose ps
```

## Supported Datasets

| Dataset | Original records |
|---|---:|
| Twitter Entity Sentiment | 75,682 |
| Twitter US Airline Sentiment | 14,640 |
| UCI Sentiment Labelled Sentences | 3,000 |
| Total | 93,322 |

These figures represent the expected original datasets before validation, deduplication, and filtering.

Download instructions and dataset attribution are available in [Dataset Documentation](docs/datasets.md).

## Data Pipeline

The database-backed workflow consists of:

1. Dataset acquisition.
2. Dataset inspection and validation.
3. Label normalization.
4. Batch ingestion into MySQL.
5. Text preprocessing.
6. Sentiment classification.
7. Versioned result persistence.
8. SQL analytics.
9. Model evaluation.
10. Report generation.

Inspect the datasets:

```bash
uv run --extra mysql python scripts/inspect_datasets.py --dataset all
```

Import the datasets:

```bash
uv run --extra mysql python scripts/ingest.py --dataset all
```

Run sentiment analysis:

```bash
uv run --extra mysql python scripts/analyze.py --dataset all
```

For additional evaluation and benchmark commands, see the corresponding documentation and script help.

## Database Design

The database separates dataset metadata, source records, and sentiment predictions.

```mermaid
erDiagram
    DATASETS ||--o{ POSTS : contains
    POSTS ||--o{ SENTIMENT_RESULTS : has
```

The persistence layer supports dataset-level identification, duplicate prevention, ground-truth labels, predicted labels, sentiment scores, and analysis configuration tracking.

## SQL Analytics

Sentimeter supports analytical workflows such as:

- Sentiment distribution by dataset.
- Sentiment distribution by entity.
- Positive and negative sentiment proportions.
- Ground-truth and predicted label comparisons.
- Classification error analysis.
- Model configuration comparisons.

Generated analytical reports can be consumed by external reporting and business intelligence applications.

See [Analytics Documentation](docs/analytics.md).

## Evaluation

Sentimeter is evaluated against multiple labeled datasets.

Evaluation includes:

- Accuracy.
- Precision.
- Recall.
- F1-score.
- Confusion matrices.
- Threshold configuration comparisons.

The evaluation methodology distinguishes between binary and multiclass ground-truth labels.

See [Evaluation Documentation](docs/evaluation.md) for measured results, experimental settings, and methodological limitations.

## Performance

Performance benchmarks measure processing throughput and execution time under documented hardware and software configurations.

See [Benchmark Documentation](docs/benchmarks.md) for reproducible results.

## Testing

Run the unit test suite:

```bash
uv run --all-extras --all-groups pytest -m "not integration"
```

Prepare the isolated integration test database:

```bash
cp .env.test.example .env.test

docker compose -p sentimeter-test \
    -f compose.test.yaml up -d --wait
```

Run the complete test suite:

```bash
uv run --all-extras --all-groups pytest \
    --run-integration \
    --cov=sentimeter \
    --cov-report=term-missing \
    --cov-fail-under=90
```

Stop the test infrastructure:

```bash
docker compose -p sentimeter-test \
    -f compose.test.yaml down -v
```

Integration tests use an isolated database and do not require the imported datasets.

## Code Quality and Security

Run the complete local quality suite:

```bash
uv run python scripts/quality.py \
    --integration \
    --security \
    --build
```

Start the isolated integration database before running this command.

The project enforces automated linting, formatting, static type checking, unit and integration testing, a 90% combined coverage gate, dependency auditing, source code security scanning, and package validation.

## Continuous Integration

GitHub Actions automatically validates changes through:

- Python compatibility matrix testing.
- Ruff linting and formatting.
- Mypy static analysis.
- MySQL integration testing.
- Coverage enforcement.
- Package builds.
- Clean-environment installation tests.
- Automated security scanning.

See [CI Documentation](docs/ci.md).

## Project Structure

```text
sentimeter/
├── src/sentimeter/    # Reusable Python library
├── scripts/           # Data pipeline and development scripts
├── sql/               # Database and analytical SQL
├── tests/             # Automated tests
├── examples/          # Library usage examples
├── docs/              # Technical documentation
├── data/              # Local dataset directory
├── reports/           # Generated analytical reports
└── .github/           # CI and repository configuration
```

## Documentation

- [Architecture](docs/architecture.md)
- [Installation](docs/installation.md)
- [Public API](docs/api.md)
- [Configuration](docs/configuration.md)
- [Datasets](docs/datasets.md)
- [SQL Analytics](docs/analytics.md)
- [Evaluation](docs/evaluation.md)
- [Benchmarks](docs/benchmarks.md)
- [Continuous Integration](docs/ci.md)
- [Troubleshooting](docs/troubleshooting.md)

## Design Principles

Sentimeter emphasizes modularity, separation of concerns, reproducibility, database independence, testability, and maintainability.

The core sentiment analysis functionality remains independent of optional database infrastructure.

## Limitations

Sentimeter currently uses a lexicon-based sentiment model intended primarily for English-language text.

Classification performance may be affected by sarcasm, implicit sentiment, domain-specific terminology, ambiguous language, and multilingual input.

Sentiment scores are not calibrated probabilities.

## Contributing

Contributions are welcome.

Please review [CONTRIBUTING.md](CONTRIBUTING.md) before submitting changes.

## Security

Security vulnerabilities should be reported according to the procedures in [SECURITY.md](SECURITY.md).

## Version History

| Version | Milestone |
|---|---|
| v0.1.0 | Core sentiment analysis library |
| v0.2.0 | MySQL database integration |
| v0.3.0 | Dataset processing, evaluation, and benchmarking |
| v1.0.0 | Stable release with CI, security automation, and documentation |

See [CHANGELOG.md](CHANGELOG.md) for detailed release history.

## References

Hutto, C. J., and Gilbert, E. (2014). VADER: A Parsimonious Rule-Based Model for Sentiment Analysis of Social Media Text. Proceedings of the International AAAI Conference on Web and Social Media.

Dataset sources are documented in [docs/datasets.md](docs/datasets.md).

## License

Sentimeter is distributed under the MIT License.

See [LICENSE](LICENSE) for details.

Third-party datasets and dependencies remain subject to their respective licenses.

# This Shit is Cooked By MOHSEN. 