"""Custom exceptions for the Sentimeter library."""


class SentimeterError(Exception):
    """Base exception for all Sentimeter-specific errors."""


class InvalidTextError(SentimeterError):
    """Raised when input text is invalid or unsuitable for analysis."""


class InvalidConfigurationError(SentimeterError):
    """Raised when sentiment analysis configuration is invalid."""


class SentimentEngineError(SentimeterError):
    """Raised when a sentiment engine fails to analyze text."""
