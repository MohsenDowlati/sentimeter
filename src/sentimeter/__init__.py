"""Sentimeter: a modular sentiment analysis library."""

from importlib.metadata import version

from sentimeter.engines.base import SentimentEngine
from sentimeter.exceptions import (
    InvalidConfigurationError,
    InvalidTextError,
    SentimentEngineError,
    SentimeterError,
)
from sentimeter.models import (
    SentimentLabel,
    SentimentResult,
    SentimentThresholds,
)

__version__ = version("sentimeter")

__all__ = [
    "InvalidConfigurationError",
    "InvalidTextError",
    "SentimentEngine",
    "SentimentEngineError",
    "SentimentLabel",
    "SentimentResult",
    "SentimentThresholds",
    "SentimeterError",
    "__version__",
]
