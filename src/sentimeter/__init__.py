"""Sentimeter: a modular sentiment analysis library."""

from importlib.metadata import version

from sentimeter.analyzer import SentimentAnalyzer
from sentimeter.engines.base import SentimentEngine
from sentimeter.engines.vader import VaderEngine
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
    "SentimentAnalyzer",
    "SentimentEngine",
    "SentimentEngineError",
    "SentimentLabel",
    "SentimentResult",
    "SentimentThresholds",
    "SentimeterError",
    "TextPreprocessor",
    "VaderEngine",
    "__version__",
]
