import argparse
from collections import Counter
from pathlib import Path

from sentimeter.datasets import (
    available_datasets,
    create_adapter,
)
from sentimeter.exceptions import DatasetError

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect Sentimeter datasets.")

    parser.add_argument(
        "--dataset",
        choices=("all", *available_datasets()),
        default="all",
    )

    parser.add_argument(
        "--data-root",
        type=Path,
        default=PROJECT_ROOT / "data" / "raw",
    )

    args = parser.parse_args()

    names = available_datasets() if args.dataset == "all" else (args.dataset,)

    grand_total = 0

    try:
        for name in names:
            adapter = create_adapter(
                name,
                args.data_root,
            )

            labels = Counter()
            entities = Counter()
            source_files = Counter()
            errors = Counter()

            total = 0
            valid = 0
            invalid = 0

            for row in adapter.iter_rows():
                total += 1
                source_files[row.source_file] += 1

                if row.record is None:
                    invalid += 1
                    errors[row.error] += 1
                    continue

                valid += 1
                record = row.record

                label = (
                    record.ground_truth.value
                    if record.ground_truth is not None
                    else "unlabeled"
                )

                labels[label] += 1

                entities[record.entity or "unspecified"] += 1

            grand_total += total

            print("=" * 60)
            print(f"Dataset: {name}")
            print(f"Expected: {adapter.metadata.expected_rows:,}")
            print(f"Rows read: {total:,}")
            print(f"Valid rows: {valid:,}")
            print(f"Invalid rows: {invalid:,}")

            if total != adapter.metadata.expected_rows:
                print(
                    "WARNING: source record count differs "
                    "from the expected dataset size."
                )

            print("\nSource files:")

            for filename, count in source_files.items():
                print(f"  {filename}: {count:,}")

            print("\nLabel distribution:")

            for label, count in labels.most_common():
                print(f"  {label}: {count:,}")

            print("\nTop entities:")

            for entity, count in entities.most_common(10):
                print(f"  {entity}: {count:,}")

            if errors:
                print("\nValidation errors:")

                for reason, count in errors.most_common(10):
                    print(f"  {reason}: {count:,}")

    except DatasetError as exc:
        print(f"Dataset inspection failed: {exc}")
        return 1

    print("=" * 60)
    print(f"Total source records: {grand_total:,}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
