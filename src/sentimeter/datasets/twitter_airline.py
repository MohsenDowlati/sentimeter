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


class TwitterAirlineAdapter(DatasetAdapter):
    REQUIRED_COLUMNS = {
        "tweet_id",
        "airline",
        "airline_sentiment",
        "text",
    }

    @property
    def metadata(self) -> DatasetMetadata:
        return DatasetMetadata(
            name="twitter-airline",
            source_url=(
                "https://www.kaggle.com/datasets/crowdflower/twitter-airline-sentiment"
            ),
            description=("Customer sentiment toward six US airlines."),
            expected_rows=14640,
        )

    @property
    def required_files(self) -> tuple[str, ...]:
        return ("Tweets.csv",)

    def iter_rows(self) -> Iterator[DatasetRow]:
        self.validate_files()

        filename = self.required_files[0]
        path = self._root / filename

        try:
            with path.open(
                encoding="utf-8-sig",
                newline="",
            ) as file:
                reader = csv.DictReader(
                    file,
                    strict=True,
                )

                columns = set(reader.fieldnames or [])

                missing = self.REQUIRED_COLUMNS - columns

                if missing:
                    raise DatasetFormatError(
                        "Missing required CSV columns: " + ", ".join(sorted(missing))
                    )

                for number, values in enumerate(
                    reader,
                    start=1,
                ):
                    try:
                        if None in values or any(
                            value is None for value in values.values()
                        ):
                            raise DatasetFormatError("Malformed CSV record.")

                        tweet_id = values["tweet_id"]

                        if not tweet_id or not tweet_id.strip():
                            raise DatasetFormatError("Missing tweet identifier.")

                        label = values["airline_sentiment"]

                        record = PostRecord(
                            source_record_key=tweet_id.strip(),
                            raw_text=validate_raw_text(values["text"]),
                            entity=normalize_optional_text(values["airline"]),
                            original_label=label.strip(),
                            ground_truth=normalize_label(label),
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
