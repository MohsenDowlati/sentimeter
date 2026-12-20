# Sentimeter Architecture

## Overview

Sentimeter is a modular Python sentiment analysis library
with optional relational database integration.

The architecture separates text preprocessing, sentiment
classification, persistence, dataset ingestion, analytics,
and evaluation into independent components.

## System Architecture

```mermaid
flowchart TD
    A[External Python Application] --> B[Public API]
    C[CLI Scripts] --> B
    D[Raw Datasets] --> E[Dataset Adapters]

    E --> F[MySQL Repository]
    F --> G[(MySQL Database)]

    B --> H[Text Validation]
    H --> I[Text Preprocessing]
    I --> J[VADER Sentiment Engine]
    J --> K[Structured Sentiment Result]

    K --> L[External Application]
    K --> F

    G --> M[SQL Analytics]
    G --> N[Evaluation Engine]

    M --> O[CSV Reports]
    N --> P[Classification Metrics]
    N --> Q[Benchmark Reports]
```

## Architectural Principles

### Separation of Concerns

Each component has a clearly defined responsibility.

The sentiment engine does not depend on MySQL.
Database operations are isolated within the integration
layer.

### Modularity

Dataset adapters normalize heterogeneous data sources
into a consistent internal representation.

Additional datasets can be supported without modifying
the core sentiment classification engine.

### Repository Pattern

Database operations are encapsulated within a repository
interface, reducing coupling between application logic
and persistence implementation.

### Reproducibility

Sentiment results retain model and configuration
identifiers so that different analysis configurations
can be distinguished.

Dependency versions are recorded in uv.lock.

### Idempotency

Dataset ingestion and prediction persistence use unique
identifiers to prevent duplicate logical records.

### Testability

The core sentiment engine can be tested independently
of database infrastructure.

Integration tests use a dedicated disposable MySQL
environment.

## Technology Decisions

| Technology | Purpose |
|------------|---------|
| Python | Core application and NLP |
| VADER | Lexicon-based sentiment classification |
| MySQL | Relational persistence and analytics |
| Docker | Reproducible database infrastructure |
| uv | Dependency management and packaging |
| Pytest | Automated testing |
| GitHub Actions | Continuous integration |
| Ruff | Linting and formatting |
| Mypy | Static type checking |

## Limitations

Sentimeter uses a lexicon-based sentiment model rather
than a contextual transformer-based language model.

Classification quality may decrease for sarcasm,
domain-specific language, implicit sentiment, and
languages outside the model's intended scope.

The current implementation is designed primarily for
English-language text.