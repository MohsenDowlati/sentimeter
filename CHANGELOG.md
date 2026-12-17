# Changelog

All notable changes to Sentimeter will be documented here.

This project follows Semantic Versioning.

## [Unreleased]

### Added

- Modular public dataset adapter interface.
- Twitter Entity Sentiment Analysis adapter.
- Twitter US Airline Sentiment adapter.
- UCI Sentiment Labelled Sentences adapter.
- Support for Amazon, IMDb, and Yelp review domains.
- Dataset registry and dynamic adapter creation.
- Standardized sentiment label normalization.
- Preservation of original labels and raw text.
- Explicit handling of irrelevant records.
- Streaming batch ingestion service.
- Duplicate-safe dataset imports.
- Dataset inspection command-line script.
- Dataset ingestion command-line script.
- JSON ingestion reports and throughput statistics.
- SHA-256 source file fingerprints.
- Dataset adapter unit tests.
- End-to-end MySQL ingestion tests.
- Dataset acquisition and architecture documentation.

## [0.2.0] - 2026-12-17

### Added

- Docker Compose infrastructure for MySQL 8.4 LTS.
- Persistent database storage.
- Relational database schema.
- Optional MySQL repository.
- Environment-based database configuration.
- Typed persistence records.
- Managed database transactions.
- Batch post insertion and sentiment persistence.
- Duplicate-safe database operations.
- Keyset pagination.
- Deterministic analysis configuration fingerprints.
- Database-specific exception handling.
- Database infrastructure and repository tests.
- MySQL usage examples and documentation.

## [0.1.0] - 2026-12-16

### Added

- Initial installable Python package.
- Dependency management using uv.
- Modular sentiment analysis architecture.
- Immutable and validated sentiment result models.
- Configurable sentiment classification thresholds.
- Library-specific exception hierarchy.
- Abstract sentiment engine interface.
- Configurable sentiment-aware text preprocessing.
- Concrete VADER sentiment engine.
- Public SentimentAnalyzer class.
- Single-text sentiment analysis.
- Batch sentiment analysis.
- Lazy iterator-based processing.
- Custom sentiment engine support.
- JSON-compatible result serialization.
- Unit tests and coverage reporting.
- Ruff linting and formatting.
- Usage examples and contribution guidelines.