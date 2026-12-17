from abc import ABC, abstractmethod
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from sentimeter.exceptions import DatasetError
from sentimeter.integrations.mysql import PostRecord


@dataclass(frozen=True, slots=True)
class DatasetMetadata:
    name: str
    source_url: str
    description: str
    expected_rows: int


@dataclass(frozen=True, slots=True)
class DatasetRow:
    source_file: str
    record_number: int
    record: PostRecord | None = None
    error: str | None = None

    def __post_init__(self) -> None:
        if (self.record is None) == (self.error is None):
            raise ValueError("DatasetRow must contain a record or an error.")

    @property
    def valid(self) -> bool:

        return self.record is not None


class DatasetAdapter(ABC):
    def __init__(self, root: str | Path) -> None:
        self._root = Path(root)

    @property
    @abstractmethod
    def metadata(self) -> DatasetMetadata:
        raise NotImplementedError

    @property
    @abstractmethod
    def required_files(self) -> tuple[str, ...]:
        raise NotImplementedError

    def validate_files(self) -> None:
        missing = [
            filename
            for filename in self.required_files
            if not (self._root / filename).is_file()
        ]

        if missing:
            raise DatasetError(f"Missing files in {self._root}: " + ", ".join(missing))

    @abstractmethod
    def iter_rows(self) -> Iterator[DatasetRow]:
        raise NotImplementedError

    def iter_posts(self) -> Iterator[PostRecord]:

        for row in self.iter_rows():
            if row.record is not None:
                yield row.record
