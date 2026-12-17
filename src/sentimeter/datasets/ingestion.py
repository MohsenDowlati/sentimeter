from collections import Counter
from dataclasses import dataclass, field
from time import perf_counter

from sentimeter.datasets.base import DatasetAdapter
from sentimeter.integrations.mysql import (
    MySQLRepository,
    PostRecord,
)


@dataclass(slots=True)
class IngestionStats:
    dataset: str
    expected_rows: int

    rows_read: int = 0
    valid_rows: int = 0
    invalid_rows: int = 0
    unlabeled_rows: int = 0

    inserted_rows: int = 0
    duplicate_rows: int = 0

    elapsed_seconds: float = 0.0

    label_counts: Counter = field(default_factory=Counter)

    error_counts: Counter = field(default_factory=Counter)

    error_samples: list[dict] = field(default_factory=list)

    @property
    def rows_per_second(self) -> float:
        if self.elapsed_seconds <= 0:
            return 0.0

        return self.rows_read / self.elapsed_seconds

    def to_dict(self) -> dict:
        result = {
            name: getattr(self, name)
            for name in (
                "dataset",
                "expected_rows",
                "rows_read",
                "valid_rows",
                "invalid_rows",
                "unlabeled_rows",
                "inserted_rows",
                "duplicate_rows",
                "elapsed_seconds",
            )
        }

        result["label_counts"] = dict(self.label_counts)

        result["error_counts"] = dict(self.error_counts)

        result["error_samples"] = list(self.error_samples)

        result["rows_per_second"] = round(
            self.rows_per_second,
            2,
        )

        return result


class DatasetIngestor:
    def __init__(
        self,
        repository: MySQLRepository,
        *,
        batch_size: int = 1000,
    ) -> None:
        if type(batch_size) is not int or not 1 <= batch_size <= 10000:
            raise ValueError("Batch size must be between 1 and 10000.")

        self._repository = repository
        self._batch_size = batch_size

    def _flush(
        self,
        dataset_id: int,
        batch: list[PostRecord],
        stats: IngestionStats,
    ) -> None:
        if not batch:
            return

        inserted = self._repository.insert_posts(
            dataset_id,
            batch,
        )

        if not 0 <= inserted <= len(batch):
            raise RuntimeError("Unexpected database insertion count.")

        stats.inserted_rows += inserted

        stats.duplicate_rows += len(batch) - inserted

        batch.clear()

    def ingest(
        self,
        adapter: DatasetAdapter,
    ) -> IngestionStats:
        adapter.validate_files()

        started = perf_counter()

        metadata = adapter.metadata

        stats = IngestionStats(
            dataset=metadata.name,
            expected_rows=metadata.expected_rows,
        )

        dataset_id = self._repository.get_or_create_dataset(
            name=metadata.name,
            source_url=metadata.source_url,
            description=metadata.description,
        )

        batch: list[PostRecord] = []

        for row in adapter.iter_rows():
            stats.rows_read += 1

            if row.record is None:
                stats.invalid_rows += 1

                reason = row.error or "Unknown error"

                stats.error_counts[reason] += 1

                if len(stats.error_samples) < 20:
                    stats.error_samples.append(
                        {
                            "source_file": row.source_file,
                            "record_number": row.record_number,
                            "error": reason,
                        }
                    )

                continue

            record = row.record

            stats.valid_rows += 1

            if record.ground_truth is None:
                stats.unlabeled_rows += 1
                stats.label_counts["unlabeled"] += 1
            else:
                stats.label_counts[record.ground_truth.value] += 1

            batch.append(record)

            if len(batch) >= self._batch_size:
                self._flush(
                    dataset_id,
                    batch,
                    stats,
                )

        self._flush(
            dataset_id,
            batch,
            stats,
        )

        stats.elapsed_seconds = perf_counter() - started

        return stats
