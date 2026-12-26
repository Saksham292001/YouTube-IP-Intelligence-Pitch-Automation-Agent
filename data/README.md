# Data Directory — Open-Source YouTube Datasets (Zero API Keys)

This project requires **zero YouTube Data API keys** and **zero paid credentials**. It natively supports the exact schema of major open-source YouTube Trending datasets:

## Supported Free Open-Source Datasets

1. **Kaggle Trending YouTube Video Statistics (`datasnaek/youtube-new`)**
   - License: CC0 (Public Domain)
   - URL: https://www.kaggle.com/datasets/datasnaek/youtube-new
   - Files: `USvideos.csv`, `INvideos.csv`, `GBvideos.csv`, `CAvideos.csv`, `DEvideos.csv`, `FRvideos.csv`, `JPvideos.csv`, `KRvideos.csv`, `MXvideos.csv`, `RUvideos.csv` + `*_category_id.json`
   - Usage: Place any CSV into `data/raw/` and run `python -m youtube_ip_agent.cli run-all`.

2. **GitHub Raw Open Mirror — India YouTube Trending (`IN_youtube_trending_data.csv`)**
   - URL: https://raw.githubusercontent.com/harshitjain-hj/Youtube-Trend-Analysis/master/IN_youtube_trending_data.csv
   - Usage: Run `python -m youtube_ip_agent.cli ingest --download-open-data` (requires internet access).

3. **Kaggle Modern Multi-Region YouTube Trending (`rsrishav/youtube-trending-video-dataset`)**
   - Automatically normalized via `schema.py` (`view_count` → `views`, `categoryId` → `category_id`, `publishedAt` → `publish_time`, `channelTitle` → `channel_title`).

## Ready-to-Use Dummy / Showcase CSV Files

To guarantee the repository works **100% offline immediately after `git clone`** (including demos, classrooms, Excel previews, and CI):

- **`data/showcase_demo.csv`** — **25 curated, human-readable demo videos** spanning India, US, UK, Germany, France, Canada, Japan, South Korea, and Brazil (includes **2 deliberately flagged brand-risk videos** so you can visibly demo brand-safety detection live!).
- **`data/dummy_youtube_data.csv`** — **500 realistic rows** matching the exact 16-column Kaggle schema + enrichment fields (`--source dummy`).
- **`data/sample/youtube_trending_benchmark.csv`** — **3,000-row extended benchmark CSV** (`--source csv`).

> **Provenance notice:** All three bundled files are **synthetic/curated demo datasets** following the exact Kaggle Trending YouTube Video Statistics schema. Whenever you drop real Kaggle CSVs into `data/raw/` or pass `--source youtube-api`, the pipeline ingests real data instead.
