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
from sentimeter.preprocessing import (
    PreprocessingConfig,
    TextPreprocessor,
)

__version__ = version("sentimeter")

__all__ = [
    "InvalidConfigurationError",
    "InvalidTextError",
    "PreprocessingConfig",
    "SentimentEngine",
    "SentimentEngineError",
    "SentimentLabel",
    "SentimentResult",
    "SentimentThresholds",
    "SentimeterError",
    "TextPreprocessor",
    "__version__",
]
