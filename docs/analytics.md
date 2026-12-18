# Batch Analysis and SQL Analytics

Sentimeter provides a resumable batch sentiment analysis
pipeline for imported datasets.

## Processing

Start MySQL:

```bash
docker compose up -d --wait
```

Analyze all supported datasets:

```bash
uv run --extra mysql python scripts/analyze.py \
    --dataset all \
    --batch-size 1000
```

Available datasets:

- twitter-entity
- twitter-airline
- uci-reviews

## Resumability

The processor retrieves only posts that do not already have
a prediction matching the selected engine, library version,
and configuration hash.

Each successfully processed batch is committed independently.

Interrupted executions can be restarted without repeating
completed analyses under the same configuration.

Invalid text is skipped and recorded in JSON reports.
Skipped records are retried in later executions.

## Versioned Predictions

Prediction identity consists of:

- Post identifier.
- Engine name.
- Sentimeter library version.
- Configuration fingerprint.

Original posts and human-provided labels are not modified.

## Custom Thresholds

```bash
uv run --extra mysql python scripts/analyze.py \
    --dataset uci-reviews \
    --negative-threshold -0.2 \
    --positive-threshold 0.2
```

Changing classification thresholds creates a distinct
configuration fingerprint.

## SQL Analytics

SQL queries are stored in sql/analytics.sql.

Available reports include:

- Analysis coverage.
- Sentiment distribution.
- Dataset comparison.
- Entity comparison.
- Entity ranking.
- Ground-truth and prediction agreement.

Every report selects one prediction configuration
to avoid counting the same post multiple times.

## CSV Export

```bash
uv run --extra mysql python scripts/export.py
```

Exported CSV reports and a configuration manifest are
stored in reports/analytics/.

## Limitations

- Processing is synchronous and intended for one worker.
- Skipped records do not have permanent database checkpoints.
- Automatic configuration fingerprinting supports VADER only.
- Entity comparisons reflect overall text sentiment rather
  than necessarily the sentiment directed at a named entity.
- Irrelevant records are analyzed but excluded from
  ground-truth agreement reports.
- UCI reviews have binary ground-truth labels, while
  predictions may include a neutral class.
- Library version changes create new prediction identities.