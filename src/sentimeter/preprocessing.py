"""Configurable text preprocessing for sentiment analysis."""

import html
import re
import unicodedata
from dataclasses import dataclass, fields

from sentimeter.exceptions import (
    InvalidConfigurationError,
    InvalidTextError,
)

_URL_PATTERN = re.compile(
    r"(?:https?://|www\.)[^\s<>]+",
    flags=re.IGNORECASE,
)

_MENTION_PATTERN = re.compile(
    r"(?<![\w@])@\w+",
)

_HASHTAG_PATTERN = re.compile(
    r"(?<!\w)#(?=\w)",
)

_HTML_TAG_PATTERN = re.compile(
    r"</?[a-zA-Z][a-zA-Z0-9:-]*"
    r"(?:\s+[^<>]*?)?\s*/?>",
)

_WHITESPACE_PATTERN = re.compile(r"\s+")


@dataclass(frozen=True, slots=True)
class PreprocessingConfig:
    decode_html: bool = True
    strip_html_tags: bool = True
    normalize_unicode: bool = True
    remove_urls: bool = True
    remove_mentions: bool = True
    normalize_hashtags: bool = True
    normalize_whitespace: bool = True

    def __post_init__(self) -> None:
        for field in fields(self):
            value = getattr(self, field.name)

            if not isinstance(value, bool):
                raise InvalidConfigurationError(f"{field.name} must be a boolean.")


class TextPreprocessor:
    def __init__(
        self,
        config: PreprocessingConfig | None = None,
    ) -> None:
        if config is not None and not isinstance(config, PreprocessingConfig):
            raise InvalidConfigurationError(
                "Config must be a PreprocessingConfig instance."
            )

        self._config = config if config is not None else PreprocessingConfig()

    @property
    def config(self) -> PreprocessingConfig:
        return self._config

    @staticmethod
    def _validate_text(text: str) -> None:
        if not isinstance(text, str):
            raise InvalidTextError("Input text must be a string.")

        if not text.strip():
            raise InvalidTextError("Input text cannot be empty or whitespace-only.")

    @staticmethod
    def _replace_url(match: re.Match[str]) -> str:
        url = match.group(0)
        stripped = url.rstrip(".,!?;:")
        punctuation = url[len(stripped) :]

        return punctuation or " "

    def preprocess(self, text: str) -> str:
        self._validate_text(text)

        cleaned = text

        if self._config.decode_html:
            cleaned = html.unescape(cleaned)

        if self._config.normalize_unicode:
            cleaned = unicodedata.normalize("NFC", cleaned)

        if self._config.strip_html_tags:
            cleaned = _HTML_TAG_PATTERN.sub(" ", cleaned)

        if self._config.remove_urls:
            cleaned = _URL_PATTERN.sub(
                self._replace_url,
                cleaned,
            )

        if self._config.remove_mentions:
            cleaned = _MENTION_PATTERN.sub(" ", cleaned)

        if self._config.normalize_hashtags:
            cleaned = _HASHTAG_PATTERN.sub("", cleaned)

        if self._config.normalize_whitespace:
            cleaned = _WHITESPACE_PATTERN.sub(" ", cleaned).strip()

        self._validate_text(cleaned)

        return cleaned
