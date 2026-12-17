from collections.abc import Iterator

from sentimeter.datasets.base import (
    DatasetAdapter,
    DatasetMetadata,
    DatasetRow,
)
from sentimeter.datasets.normalization import (
    normalize_label,
    validate_raw_text,
)
from sentimeter.exceptions import DatasetError, DatasetFormatError
from sentimeter.integrations.mysql import PostRecord


class UCIReviewsAdapter(DatasetAdapter):
    SOURCES = (
        ("Amazon", "amazon_cells_labelled.txt"),
        ("IMDb", "imdb_labelled.txt"),
        ("Yelp", "yelp_labelled.txt"),
    )

    @property
    def metadata(self) -> DatasetMetadata:
        return DatasetMetadata(
            name="uci-reviews",
            source_url=(
                "https://archive.ics.uci.edu/dataset/331/sentiment+labelled+sentences"
            ),
            description=(
                "Binary sentiment annotations for Amazon, "
                "IMDb, and Yelp review sentences."
            ),
            expected_rows=3000,
        )

    @property
    def required_files(self) -> tuple[str, ...]:
        return tuple(filename for _, filename in self.SOURCES)

    def iter_rows(self) -> Iterator[DatasetRow]:
        self.validate_files()

        for entity, filename in self.SOURCES:
            path = self._root / filename

            try:
                with path.open(
                    encoding="utf-8-sig",
                ) as file:
                    for number, line in enumerate(
                        file,
                        start=1,
                    ):
                        if not line.strip():
                            continue

                        try:
                            content = line.rstrip("\r\n")

                            parts = content.rsplit(
                                "\t",
                                maxsplit=1,
                            )

                            if len(parts) != 2:
                                raise DatasetFormatError(
                                    "Expected text and tab-separated label."
                                )

                            text, label = parts

                            record = PostRecord(
                                source_record_key=(f"{entity.lower()}:{number}"),
                                raw_text=validate_raw_text(text),
                                entity=entity,
                                original_label=label.strip(),
                                ground_truth=normalize_label(
                                    label,
                                    binary=True,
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
            ) as exc:
                raise DatasetError(f"Failed to read dataset file: {path}") from exc
