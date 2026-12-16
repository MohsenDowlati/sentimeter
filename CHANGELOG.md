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