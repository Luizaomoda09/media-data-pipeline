# Media Data Pipeline

## Overview

A hands-on data engineering learning project
designed to integrate simulated advertising
data from Google Ads and Meta Ads using
Python, SQL and SQLite.

Developed through practical exercises with
AI-assisted learning, personal implementation
and manual validation.

## Features

- CSV and JSON data ingestion
- Schema mapping and data normalization
- Reusable Python functions
- Data quality validation
- SQLite database integration
- Composite primary keys
- Incremental batch processing
- UPSERT and idempotent batch reprocessing
- SQL-based marketing analytics

## Architecture

```mermaid
flowchart TD
    A[Google Ads CSV] --> C[Python ETL]
    B[Meta Ads JSON] --> C
    C --> D[Data Quality]
    D --> E[SQLite Database]
    E --> F[SQL Analytics]
    C --> G[Batch CSV Export]
```

## How to Run

Requires Python. No external packages.

```bash
python etl_pipeline.py --lote initial
python etl_pipeline.py --lote update
python etl_pipeline.py --lote update
```

Starting with a new database:

- Initial load: 11 valid records
- Incremental load: 16 accumulated records
- Reprocessing: 16 accumulated records

## Marketing KPIs

- CTR - Click-Through Rate
- CPC - Cost per Click
- CPA - Cost per Acquisition
- ROAS - Return on Ad Spend

## Limitations

This is a local learning prototype using
synthetic data, not real advertising APIs.

The CSV contains the latest processed batch.
SQLite stores accumulated data.

Older batches can overwrite newer corrections.
Production deployment would require source
versioning, monitoring and stronger validation.

## Future Improvements

- Google Cloud Platform
- BigQuery
- Apache Airflow
- dbt
- Model Context Protocol (MCP)

## Author

Luiz Gustavo Alves Moda