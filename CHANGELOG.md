# Changelog

All notable changes to Sentimeter will be documented here.

This project follows Semantic Versioning.

## [Unreleased]

### Added

- Docker Compose infrastructure for MySQL 8.4 LTS.
- Environment-based database configuration.
- Persistent MySQL storage using a named Docker volume.
- Localhost-only database port binding.
- Schema-aware database health checks.
- Relational database schema for datasets, posts,
  and sentiment results.
- Primary keys, foreign keys, unique constraints,
  check constraints, and analytical indexes.
- Versioned sentiment result storage.
- Full Unicode support using utf8mb4.
- Standalone database verification script.
- Database infrastructure integration tests.
- Database setup and management documentation.
- Added optional reusable MySQL repository.
- Added immutable database connection configuration.
- Added environment-based configuration loading.
- Added typed post and analysis persistence records.
- Added deterministic SHA-256 configuration fingerprints.
- Added managed database connections and transactions.
- Added parameterized SQL operations.
- Added batch post and result insertion.
- Added duplicate-safe data persistence.
- Added keyset pagination.
- Added retrieval of unprocessed posts.
- Added database-specific exception handling.
- Added optional dependency isolation.
- Added repository unit and integration tests.
- Added an end-to-end MySQL usage example.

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