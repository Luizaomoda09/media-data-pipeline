# Media Data Pipeline

A local Python data engineering portfolio project that integrates fictional
advertising data from two different source formats, validates records, and
loads an incremental campaign-day fact table with an SQL reporting layer.

**Scope:** learning prototype, not a production pipeline. All data is
synthetic. Source schemas are simplified examples, not actual Google Ads or
Meta Ads API responses. No credentials, cloud account, or external packages
are required. Built from an AI-assisted starter for hands-on study and
personal customization.

## Architecture

```mermaid
flowchart TD
    A[Google Ads CSV - simulated] --> C[Python extract and transform]
    B[Meta Ads JSON - simulated] --> C
    C --> D{Data quality checks}
    D -->|Invalid| E[Quarantine JSON]
    D -->|Valid| F[SQLite campaign_daily]
    F --> G[SQL aggregation]
    G --> H[Platform performance CSV]
```

## Run locally

Requires Python 3.10+ (tested with Python 3.12). Run from the repository root:

```sh
python pipeline.py
python pipeline.py --input-dir data/update
python pipeline.py --input-dir data/update
python -m unittest discover -s tests -v
```

The initial batch has 12 input records: 11 valid facts and one invalid row.
The second batch has six valid records: five new campaign-day keys and
one correction. It produces 16 total facts. Running the second batch
again preserves that count and the final values.

The generated files are in `outputs/` (excluded from Git):

- `media.db`: persistent SQLite database containing campaign-day facts;
- `platform_performance.csv`: an aggregated report across all loaded dates;
- `rejected.json`: invalid rows and reasons for the most recent run.

See [example report](docs/example_report.csv), produced locally after the
second batch. Do not commit generated or confidential data.

## Data model

The fact grain is one campaign per platform per date. The composite
primary key is `(date, platform, campaign_id)`. Monetary fields are stored as
integer BRL cents, preventing floating-point storage errors. Measurement
definitions and currency are deliberately standardized for the simulated
inputs.

`campaign_daily` includes impressions, clicks, conversions, spend and
attributed revenue. SQL calculates the following ratios from aggregated
totals rather than summing or averaging per-row percentages:

| Metric | Formula |
|---|---|
| CTR | clicks / impressions × 100 (%) |
| CPC | spend / clicks (BRL) |
| CPA | spend / conversions (BRL) |
| CPM | spend / impressions × 1,000 (BRL) |
| ROAS | attributed revenue / spend (multiple) |

Zero denominators yield a null metric. Real marketing attribution models
can overlap across platforms; adding attributed revenues or conversions
does not imply deduplicated business revenue or conversions.

## Quality and reliability

- Schema mapping and type conversion for different input formats.
- Required campaign identifiers and names, ISO dates and non-negative counts.
- For this fictional data contract, clicks must not exceed impressions.
- Invalid rows are quarantined rather than loaded silently.
- Duplicate valid keys within a batch are rejected; the first valid row wins.
- SQLite UPSERT updates a campaign-day fact instead of duplicating it.
- Source extraction happens before the database transaction.
- Five automated tests cover numeric precision, validation, reporting,
  incremental loading, repeated execution and a missing source.

## Limitations and future iterations

The pipeline is batch-based and local. Incremental loading here means
upserting supplied new or corrected records; it does not implement a
watermark or API cursor. Overlapping batches use last arrival wins, so
reprocessing older batches after newer corrections can overwrite values.
The report and quarantine export are produced after the database commit
and are not part of the database transaction. Reject files are replaced
each run. Production requirements would include source versioning, durable
raw storage, audit history, snapshots, alerting, monitoring, retries, access
control, and idempotent artifact publishing.

Possible cloud design (not implemented or tested here):

- Google Cloud Storage for raw immutable source files.
- BigQuery for analytical storage with a date partition.
- Apache Airflow / Cloud Composer for scheduling and dependency management.
- dbt for SQL transformations, data tests and documentation.
- An MCP server with constrained, read-only tools (e.g. get_campaign_metrics)
  for an AI client, with authorization and data access controls.

## Study guide

See [GUIA_PT_BR.md](docs/GUIA_PT_BR.md) for the walkthrough, practical tasks,
interview questions and next steps before publishing.
