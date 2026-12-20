# Changelog

All notable changes to Sentimeter will be documented here.

This project follows Semantic Versioning.


## [1.0.0] - 2026-12-20

### Added

- Comprehensive architecture and public API documentation.
- Installation and configuration guides.
- Standalone library usage examples.
- Dataset attribution and licensing documentation.
- Reproducible evaluation and benchmark documentation.
- GitHub Actions continuous integration.
- Automated source and dependency security scanning.
- Isolated MySQL integration testing infrastructure.
- Combined test coverage enforcement.
- Automated package validation and installation testing.
- GitHub Release publication automation.
- Release artifact integrity checksums.
- Software citation metadata.

### Changed

- Established the stable public API contract.
- Finalized package metadata and distribution configuration.
- Improved developer onboarding and project documentation.
- Standardized release engineering procedures.

### Security

- Automated dependency vulnerability auditing.
- Automated Python source code security scanning.
- Isolated test database configuration.
- Least-privilege release workflow permissions.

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