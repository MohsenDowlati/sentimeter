"""Label and text normalization for public datasets."""

from sentimeter.exceptions import DatasetFormatError
from sentimeter.models import SentimentLabel

_TEXT_LABELS = {
    "positive": SentimentLabel.POSITIVE,
    "negative": SentimentLabel.NEGATIVE,
    "neutral": SentimentLabel.NEUTRAL,
}


_BINARY_LABELS = {
    "1": SentimentLabel.POSITIVE,
    "0": SentimentLabel.NEGATIVE,
}


def normalize_label(
    label: str,
    *,
    binary: bool = False,
    allow_irrelevant: bool = False,
) -> SentimentLabel | None:
    if not isinstance(label, str):
        raise DatasetFormatError("Dataset label must be a string.")

    normalized = label.strip().lower()

    mapping = _BINARY_LABELS if binary else _TEXT_LABELS

    if normalized in mapping:
        return mapping[normalized]

    if not binary and allow_irrelevant and normalized == "irrelevant":
        return None

    raise DatasetFormatError(f"Unsupported dataset label: {label!r}")


def normalize_optional_text(
    value: str | None,
) -> str | None:

    if value is None:
        return None

    normalized = value.strip()

    return normalized or None


def validate_raw_text(
    value: str | None,
) -> str:

    if not isinstance(value, str):
        raise DatasetFormatError("Missing or invalid text.")

    if not value.strip():
        raise DatasetFormatError("Missing or empty text.")

    if len(value.encode("utf-8")) > 65535:
        raise DatasetFormatError("Text exceeds MySQL TEXT storage capacity.")

    return value
