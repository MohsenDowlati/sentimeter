"""Resumable batch sentiment analysis."""

from dataclasses import asdict, dataclass, field
from time import perf_counter

from sentimeter import (
    InvalidTextError,
    SentimentAnalyzer,
    __version__,
    build_config_hash,
)
from sentimeter.integrations.mysql import (
    AnalysisRecord,
    MySQLRepository,
)


@dataclass(slots=True)
class AnalysisStats:
    dataset_id: int
    engine: str
    library_version: str
    config_hash: str

    batches: int = 0
    processed_rows: int = 0
    analyzed_rows: int = 0
    skipped_rows: int = 0
    inserted_rows: int = 0
    duplicate_rows: int = 0
    last_post_id: int = 0

    elapsed_seconds: float = 0.0

    errors: list[dict] = field(default_factory=list)

    @property
    def rows_per_second(self) -> float:
        if self.elapsed_seconds <= 0:
            return 0.0

        return self.processed_rows / self.elapsed_seconds

    def to_dict(self) -> dict:
        result = asdict(self)
        result["rows_per_second"] = round(
            self.rows_per_second,
            2,
        )
        return result


class BatchAnalyzer:
    def __init__(
        self,
        repository: MySQLRepository,
        analyzer: SentimentAnalyzer | None = None,
        *,
        batch_size: int = 1000,
    ) -> None:
        if type(batch_size) is not int or not 1 <= batch_size <= 10000:
            raise ValueError("Batch size must be between 1 and 10000.")

        self._repository = repository

        self._analyzer = analyzer if analyzer is not None else SentimentAnalyzer()

        self._batch_size = batch_size
        self._config_hash = build_config_hash(self._analyzer)

    def run(self, dataset_id: int) -> AnalysisStats:

        if type(dataset_id) is not int or dataset_id <= 0:
            raise ValueError("dataset_id must be a positive integer.")

        started = perf_counter()

        stats = AnalysisStats(
            dataset_id=dataset_id,
            engine=self._analyzer.engine.name,
            library_version=__version__,
            config_hash=self._config_hash,
        )

        while True:
            posts = self._repository.fetch_unprocessed_posts(
                dataset_id,
                engine=stats.engine,
                library_version=stats.library_version,
                config_hash=stats.config_hash,
                limit=self._batch_size,
                after_id=stats.last_post_id,
            )

            if not posts:
                break

            records: list[AnalysisRecord] = []

            for post in posts:
                stats.processed_rows += 1

                try:
                    cleaned_text = self._analyzer.preprocessor.preprocess(post.raw_text)

                except InvalidTextError as exc:
                    stats.skipped_rows += 1

                    stats.errors.append(
                        {
                            "post_id": post.id,
                            "source_record_key": post.source_record_key,
                            "reason": str(exc),
                        }
                    )

                    continue

                result = self._analyzer.engine.analyze(cleaned_text)

                record = AnalysisRecord(
                    post_id=post.id,
                    cleaned_text=cleaned_text,
                    result=result,
                    config_hash=self._config_hash,
                    library_version=stats.library_version,
                )

                records.append(record)

            inserted = self._repository.save_results(records)

            if not 0 <= inserted <= len(records):
                raise RuntimeError("Unexpected prediction insertion count.")

            stats.analyzed_rows += len(records)
            stats.inserted_rows += inserted
            stats.duplicate_rows += len(records) - inserted

            stats.batches += 1
            stats.last_post_id = posts[-1].id

        stats.elapsed_seconds = perf_counter() - started

        return stats
