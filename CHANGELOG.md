# Changelog

All notable changes to Sentimeter will be documented here.

This project follows Semantic Versioning.

## [Unreleased]

### Added

- Initial Python library structure.
- Dependency management using uv.
- Optional MySQL dependencies.
- Development and evaluation dependency groups.
- Ruff configuration.
- pytest configuration.
- Initial package metadata tests.
- Git branching and commit conventions.
- Added a standardized SentimentLabel enumeration.
- Added immutable sentiment result data models.
- Added configurable and validated classification thresholds.
- Added serialization support for sentiment results.
- Added an abstract interface for sentiment analysis engines.
- Added a consistent library-specific exception hierarchy.
- Exposed core models and interfaces through the public package API.
- Added unit tests for models, exceptions, and engine contracts.
- Added a reusable and configurable text preprocessing module.
- Added immutable preprocessing configuration.
- Added HTML entity decoding and basic HTML tag removal.
- Added NFC Unicode normalization.
- Added URL and social media mention removal.
- Added hashtag and whitespace normalization.
- Preserved capitalization, emojis, punctuation, and negations.
- Added input and post-processing validation.
- Exposed preprocessing components through the public package API.
- Added comprehensive preprocessing unit tests.
- Added a standalone preprocessing usage example.
- Added a concrete VADER sentiment analysis engine.
- Added the public SentimentAnalyzer orchestration class.
- Added single-text sentiment analysis.
- Added eager batch sentiment analysis.
- Added lazy iterator-based sentiment analysis.
- Added custom engine injection.
- Added configurable classification thresholds.
- Added preprocessing integration.
- Added sentiment engine error handling.
- Added comprehensive engine and analyzer tests.
- Added basic, batch, and custom engine usage examples.