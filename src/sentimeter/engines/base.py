"""Abstract interface for sentiment analysis engines."""

from abc import ABC, abstractmethod

from sentimeter.models import SentimentResult


class SentimentEngine(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        raise NotImplementedError

    @abstractmethod
    def analyze(self, text: str) -> SentimentResult:
        raise NotImplementedError
