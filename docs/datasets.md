# Supported Datasets

Sentimeter supports multiple publicly available sentiment
analysis datasets through independent dataset adapters.

## Dataset Summary

| Dataset | Original records | Classification |
|---------|-----------------:|----------------|
| Twitter Entity Sentiment | 75,682 | Multiclass |
| Twitter US Airline Sentiment | 14,640 | Multiclass |
| UCI Sentiment Labelled Sentences | 3,000 | Binary |
| Total | 93,322 | Mixed |

These counts describe the expected source datasets before
validation, rejection, and deduplication.

Actual imported and evaluated record counts are available
in the generated reports.

## Twitter Entity Sentiment

Source:

https://www.kaggle.com/datasets/jp797498e/twitter-entity-sentiment-analysis

Expected files:

- twitter_training.csv
- twitter_validation.csv

Original labels:

- Positive
- Negative
- Neutral
- Irrelevant

Irrelevant records are not treated as neutral ground-truth
examples. They are excluded from standard three-class
evaluation.

## Twitter US Airline Sentiment

Source:

https://www.kaggle.com/datasets/crowdflower/twitter-airline-sentiment

Expected file:

- Tweets.csv

Original labels:

- positive
- negative
- neutral

## UCI Sentiment Labelled Sentences

Source:

https://archive.ics.uci.edu/dataset/331/sentiment+labelled+sentences

Expected files:

- amazon_cells_labelled.txt
- imdb_labelled.txt
- yelp_labelled.txt

Original labels:

- 0: Negative
- 1: Positive

This dataset does not contain a neutral ground-truth
class. Evaluation must account for its binary labels.

## Dataset Preparation

Download the original datasets from their respective
providers.

Extract them into the expected directory structure:

```text
data/raw/
├── twitter_entity/
│   ├── twitter_training.csv
│   └── twitter_validation.csv
├── twitter_airline/
│   └── Tweets.csv
└── uci_reviews/
    ├── amazon_cells_labelled.txt
    ├── imdb_labelled.txt
    └── yelp_labelled.txt
```

## Validation

```bash
uv run --extra mysql python scripts/inspect_datasets.py --dataset all
```

## Ingestion

```bash
uv run --extra mysql python scripts/ingest.py --dataset all
```

## Licensing and Attribution

The Sentimeter software license applies to the project's
original source code.

Third-party datasets remain subject to their respective
licenses, terms of use, and redistribution restrictions.

Raw datasets are not redistributed with Sentimeter.

Users are responsible for obtaining datasets from their
original providers and complying with applicable terms.