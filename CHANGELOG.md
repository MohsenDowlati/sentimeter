# Changelog

All notable changes to Sentimeter will be documented here.

This project follows Semantic Versioning.

## [Unreleased]

### Added

- GitHub Actions continuous integration workflow.
- Python compatibility matrix testing.
- Automated Ruff and Mypy quality checks.
- Isolated Docker-based MySQL test infrastructure.
- Centralized integration test fixtures.
- Public API smoke tests.
- Combined test coverage enforcement.
- Automated Bandit source code security scanning.
- Automated dependency vulnerability auditing.
- Dependabot dependency update configuration.
- Automated package build and metadata validation.
- Clean-environment wheel installation tests.
- Release tag consistency validation.
- SHA-256 release artifact checksums.
- Cross-platform local quality runner.
- Contribution and security policies.
- GitHub issue and pull request templates.
- Continuous integration documentation.

### Changed

- Integration tests now use a dedicated disposable
  MySQL test database.
- Integration tests require explicit activation.

## [0.3.0] - 2026-12-20

### Added

- Optional reusable sentiment evaluation package.
- Evaluation record and coverage data models.
- Accuracy, precision, recall and F1-score metrics.
- Balanced accuracy and confusion matrices.
- Majority-class baseline classifier.
- Version-scoped MySQL evaluation queries.
- Evaluation CLI with JSON and CSV reports.
- Stratified calibration and holdout evaluation.
- VADER threshold grid-search experiments.
- NLP throughput and latency benchmarks.
- Evaluation unit tests.
- Optional evaluation package dependencies.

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