"""Custom exceptions for the Sentimeter library."""


class SentimeterError(Exception):
    """Base exception for all Sentimeter-specific errors."""


class InvalidTextError(SentimeterError):
    """Raised when input text is invalid or unsuitable for analysis."""


class InvalidConfigurationError(SentimeterError):
    """Raised when sentiment analysis configuration is invalid."""


class SentimentEngineError(SentimeterError):
    """Raised when a sentiment engine fails to analyze text."""


class DatabaseError(SentimeterError):
    """Raised when a database operation fails."""


class DatabaseConnectionError(DatabaseError):
    """Raised when a database connection cannot be established."""


class MissingDependencyError(SentimeterError):
    """Raised when an optional dependency is unavailable."""


class DatasetError(SentimeterError):
    """Base exception for dataset-related errors."""


class DatasetFormatError(DatasetError):
    """Raised when a dataset has an unsupported file format."""
