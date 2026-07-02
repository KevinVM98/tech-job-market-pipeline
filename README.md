# Tech Job Market Intelligence Pipeline

A Data Engineering project that ingests job postings from public job board feeds, stores raw data, normalizes job postings, extracts demanded skills, and tracks skill trends over time.

## Data Sources

- RemoteOK
- Arbeitnow

## Initial Architecture

```text
RemoteOK + Arbeitnow
        ↓
Python ingestion clients
        ↓
Raw JSON files
        ↓
dbt transformations
        ↓
Gold analytics tables
        ↓
Dashboard