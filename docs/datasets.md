# Dataset Ingestion Architecture

Sentimeter provides a modular dataset ingestion system for converting heterogeneous public datasets into standardized persistence records.

## Supported Adapters

- TwitterEntityAdapter
- TwitterAirlineAdapter
- UCIReviewsAdapter

Every adapter implements the DatasetAdapter interface and produces DatasetRow objects containing either a normalized PostRecord or a validation error.

## Normalization

The ingestion system standardizes positive, negative, and neutral sentiment labels while preserving original labels.

Irrelevant Twitter Entity records are retained without normalized ground-truth labels.

UCI review labels are mapped from binary values to positive and negative.

Raw text is preserved without applying sentiment preprocessing.

## Streaming

Dataset adapters yield records incrementally using Python iterators.

The DatasetIngestor buffers records into configurable batches before inserting them through MySQLRepository.

This avoids loading complete datasets into memory.

## Source Record Identity

Twitter Entity uses the source split, tweet identifier, and logical CSV record number.

Twitter Airline uses the original tweet identifier.

UCI Reviews uses the source website and physical line number.

Source record identifiers are stable for repeated imports of unchanged source files.

## Idempotency

The MySQL unique constraint on dataset_id and source_record_key prevents repeated imports from creating duplicate database records.

Existing records are preserved rather than overwritten.

Repeated text content is not automatically deduplicated.

## Transaction Handling

Every batch is committed independently.

An interrupted import may leave completed batches in the database. Repeating the import resumes processing through duplicate-safe writes.

Fatal file-reading errors terminate the current import.

## Data Quality

Invalid records are counted and excluded from insertion.

Ingestion reports contain record counts, normalized label distributions, validation errors, duplicate counts, source file hashes, execution timestamps, package versions, and processing throughput.

Blank UCI formatting lines are not treated as review records.

## Limitations

- Source files are assumed to remain unchanged between imports.
- Exact text duplication across source records is preserved.
- The pipeline is synchronous and intended for offline batch ingestion.
- Ingestion statistics describe source rows and database insertions, not sentiment prediction accuracy.
- File fingerprints are recorded but are not used to automatically reject changed dataset versions.
- A successful ingestion does not imply that all imported text will remain valid after sentiment preprocessing.