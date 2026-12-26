# Google BigQuery & BigQuery ML (Free Sandbox Tier)

BigQuery offers a **100% free Sandbox** (no credit card required: 10 GB storage + 1 TB/month queries) — ideal for running these production SQL and BigQuery ML scripts directly from **Google Colab** or the Google Cloud Console!

## Files
1. `01_schema_ddl.sql` — Partitioned & clustered BigQuery star-schema DDL.
2. `02_etl_transformations.sql` — Incremental deduplication & enrichment `MERGE` pipeline.
3. `03_analytics_views.sql` — Executive views for KPI dashboards and Pitch Automation.
4. `04_bqml_models.sql` — BigQuery ML models (`LINEAR_REG`, `DNN_REGRESSOR`, `KMEANS`, `LOGISTIC_REG`).

## Local Zero-Cloud Parity Check
Run:
```bash
python -m youtube_ip_agent.cli bigquery
```
This validates all BigQuery SQL scripts, estimates free-tier scan bytes and monthly cost ($0.00 under the 1 TB Sandbox quota!), and confirms schema parity with the local SQLite warehouse.
