import csv
from collections.abc import Iterator

from sentimeter.datasets.base import (
    DatasetAdapter,
    DatasetMetadata,
    DatasetRow,
)
from sentimeter.datasets.normalization import (
    normalize_label,
    normalize_optional_text,
    validate_raw_text,
)
from sentimeter.exceptions import DatasetError, DatasetFormatError
from sentimeter.integrations.mysql import PostRecord


class TwitterEntityAdapter(DatasetAdapter):
    @property
    def metadata(self) -> DatasetMetadata:
        return DatasetMetadata(
            name="twitter-entity",
            source_url=(
                "https://www.kaggle.com/datasets/"
                "jp797498e/twitter-entity-sentiment-analysis"
            ),
            description=(
                "Entity-level Twitter sentiment annotations "
                "from training and validation files."
            ),
            expected_rows=75682,
        )

    @property
    def required_files(self) -> tuple[str, ...]:
        return (
            "twitter_training.csv",
            "twitter_validation.csv",
        )

    def iter_rows(self) -> Iterator[DatasetRow]:
        self.validate_files()

        sources = (
            ("training", "twitter_training.csv"),
            ("validation", "twitter_validation.csv"),
        )

        for split, filename in sources:
            path = self._root / filename

            try:
                with path.open(
                    encoding="utf-8-sig",
                    newline="",
                ) as file:
                    reader = csv.reader(
                        file,
                        strict=True,
                    )

                    for number, values in enumerate(
                        reader,
                        start=1,
                    ):
                        try:
                            if len(values) != 4:
                                raise DatasetFormatError("Expected four CSV fields.")

                            tweet_id, entity, label, text = values

                            if not tweet_id.strip():
                                raise DatasetFormatError("Missing tweet identifier.")

                            record = PostRecord(
                                source_record_key=(
                                    f"{split}:{tweet_id.strip()}:{number}"
                                ),
                                raw_text=validate_raw_text(text),
                                entity=normalize_optional_text(entity),
                                original_label=label.strip(),
                                ground_truth=normalize_label(
                                    label,
                                    allow_irrelevant=True,
                                ),
                            )

                        except (
                            DatasetFormatError,
                            ValueError,
                        ) as exc:
                            yield DatasetRow(
                                source_file=filename,
                                record_number=number,
                                error=str(exc),
                            )
                        else:
                            yield DatasetRow(
                                source_file=filename,
                                record_number=number,
                                record=record,
                            )

            except (
                OSError,
                UnicodeError,
                csv.Error,
            ) as exc:
                raise DatasetError(f"Failed to read dataset file: {path}") from exc
