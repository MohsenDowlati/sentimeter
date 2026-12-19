# Sentimeter Datasets

Sentimeter supports three publicly available labeled sentiment datasets spanning social media, airline customer feedback, and consumer reviews.

## 1. Twitter Entity Sentiment Analysis

- Source: https://www.kaggle.com/datasets/jp797498e/twitter-entity-sentiment-analysis
- Publisher: jp797498e
- Expected records: 75,682
- Original labels: Positive, Negative, Neutral, Irrelevant
- Local directory: `data/raw/twitter_entity/`

Required files:

- `twitter_training.csv`
- `twitter_validation.csv`

Both source splits are preserved in dataset record identifiers.

Irrelevant records are retained with a NULL normalized ground-truth label.

## 2. Twitter US Airline Sentiment

- Source: https://www.kaggle.com/datasets/crowdflower/twitter-airline-sentiment
- Publisher: CrowdFlower
- Expected records: 14,640
- Original labels: positive, negative, neutral
- Local directory: `data/raw/twitter_airline/`

Required file:

- `Tweets.csv`

Only the tweet identifier, airline, sentiment label, and text are imported.

## 3. UCI Sentiment Labelled Sentences

- Source: https://archive.ics.uci.edu/dataset/331/sentiment+labelled+sentences
- Expected records: 3,000
- Domains: Amazon, IMDb, Yelp
- Original labels: 1 (positive), 0 (negative)
- License: CC BY 4.0
- Local directory: `data/raw/uci_reviews/`

Required files:

- `amazon_cells_labelled.txt`
- `imdb_labelled.txt`
- `yelp_labelled.txt`

Reference:

Kotzias, D., Denil, M., de Freitas, N., & Smyth, P. (2015). From group to individual labels using deep features. Proceedings of the 21st ACM SIGKDD International Conference on Knowledge Discovery and Data Mining.

## Data Management

Raw and processed datasets are excluded from version control.

Users must obtain datasets from their original distribution pages and review the applicable usage and redistribution terms.

Original text and original labels are preserved. Normalized sentiment labels are stored separately.

Dataset source files are treated as immutable inputs. Ingestion reports include SHA-256 source file fingerprints for reproducibility.

Expected record counts refer to the original source distributions. The number of valid imported records may differ because of invalid rows and duplicate source identifiers.

## Dataset Inspection

From the repository root:

```bash
uv run python scripts/inspect_datasets.py --dataset all
```

## Dataset Ingestion

Start MySQL:

```bash
docker compose up -d --wait
```

Import all supported datasets:

```bash
uv run --extra mysql python scripts/ingest.py --dataset all --batch-size 1000
```

Ingestion reports are written to `reports/ingestion/`.