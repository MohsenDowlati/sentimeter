from pathlib import Path

from sentimeter.datasets.base import DatasetAdapter
from sentimeter.datasets.twitter_airline import (
    TwitterAirlineAdapter,
)
from sentimeter.datasets.twitter_entity import (
    TwitterEntityAdapter,
)
from sentimeter.datasets.uci_reviews import UCIReviewsAdapter
from sentimeter.exceptions import DatasetError

_ADAPTERS: dict[
    str,
    tuple[type[DatasetAdapter], str],
] = {
    "twitter-entity": (
        TwitterEntityAdapter,
        "twitter_entity",
    ),
    "twitter-airline": (
        TwitterAirlineAdapter,
        "twitter_airline",
    ),
    "uci-reviews": (
        UCIReviewsAdapter,
        "uci_reviews",
    ),
}


def available_datasets() -> tuple[str, ...]:
    return tuple(_ADAPTERS)


def create_adapter(
    name: str,
    data_root: str | Path,
) -> DatasetAdapter:
    if name not in _ADAPTERS:
        raise DatasetError(f"Unsupported dataset: {name}")

    adapter_class, directory = _ADAPTERS[name]

    return adapter_class(Path(data_root) / directory)
