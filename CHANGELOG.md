# Changelog

All notable changes to Sentimeter will be documented here.

This project follows Semantic Versioning.

## [Unreleased]

### Added

- Reusable batch sentiment analysis processor.
- Configurable batch sizes and keyset pagination.
- Resumable prediction processing.
- Versioned sentiment prediction persistence.
- Invalid-text reporting and processing statistics.
- Batch analysis command-line interface.
- Configurable classification threshold arguments.
- Six SQL analytical reports.
- CTE and window-function-based entity rankings.
- CSV export with analysis configuration manifests.
- Batch processing unit and integration tests.
- Regression tests for mixed duplicate prediction inserts.

### Fixed

- Avoided auto-increment conflicts during duplicate-safe sentiment result insertion.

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