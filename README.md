<div align="center">

# YouTube IP Intelligence & Pitch Automation Agent

**A free, zero-API, everyday AI toolkit that turns YouTube analytics into instant title audits, sponsor rate cards, outreach emails, and formatted Google Docs, Sheets & Slides pitch packs.**

![Python](https://img.shields.io/badge/Python-3.10%2B-06B6D4?style=flat-square)
![Zero APIs](https://img.shields.io/badge/API%20Keys%20Required-ZERO-10B981?style=flat-square)
![Free Colab](https://img.shields.io/badge/Google%20Colab-Free%20T4%20GPU-F59E0B?style=flat-square)
![Tests](https://img.shields.io/badge/Unit%20Tests-Passing-10B981?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-8B5CF6?style=flat-square)

[**Quickstart**](#-quickstart-zero-installs-needed) • [**Everyday Tools**](#-useful-every-day--for-everyone) • [**Generated Pitch Pack**](#-automated-pitch-deliverables) • [**AI & Big Data Results**](#-verified-results-3000-videos) • [**Colab GPU**](#-free-google-colab-gpu-notebook) • [**Syllabus Guide**](docs/SYLLABUS_MAPPING.md)

</div>

---

## Project Brief

> *A serverless Google Cloud–ready tool that pulls YouTube analytics and automatically generates formatted Google Docs, Sheets, and Slides — eliminating manual data entry and speeding up client pitch prep.*

**How this implementation fulfills the brief cleanly at zero cost:**
- **Stays 100% focused on the user product** — a clean, modern workspace that turns YouTube analytics into formatted **Google Docs briefs**, **Google Sheets media plans**, **Google Slides pitch decks**, instant title/safety audits, sponsor rate cards, and outreach emails.
- **Powered under the hood by the full Data Analytics & AI backend stack** — `NLP`, `1D/2D CNN`, `KNN`, `Multi-Task DNN`, `SQL`, `Hadoop MapReduce / Hive / Pig`, and `BigQuery / BQML` run behind the scenes to power every score, forecast, comp match, and report.
- **Zero paid APIs & ready to push directly to GitHub** — uses open-source YouTube Trending datasets (Kaggle CC0 / GitHub raw CSV) plus a bundled deterministic benchmark dataset so anyone can run it offline immediately after downloading.

---

## Useful Every Day — For Everyone

You do **not** need to be an enterprise agency or data engineer to get value from this tool in 30 seconds:

| Who You Are | How You Use It Every Day | Exact Tool / Command |
|---|---|---|
| **YouTuber / Podcaster** | Check your draft video title, hook score, best local upload hour, tags, and thumbnail style *before* hitting publish. | `Quick Studio` tab in browser **or** `analyze-idea` CLI |
| **Freelancer / Micro-Influencer** | Stop guessing sponsor pricing — calculate fair Low / Target / Stretch rates in USD **and your local currency** (INR, EUR, GBP, etc.) + copy a ready-to-send pitch email. | `rate-card` CLI **or** Sponsor Rate Calculator in dashboard |
| **Student / Portfolio Builder** | Learn NLP, CNN, KNN, DNN, SQL window functions, Hadoop MapReduce, and BigQuery ML in one runnable project with zero cloud bill. | `run-all` CLI + Colab GPU notebook + [Syllabus Guide](docs/SYLLABUS_MAPPING.md) |
| **Small Business Owner** | Drop any public or exported CSV privately in your browser (zero server upload) to find top-performing video formats and creator partners in your niche. | Drag-and-drop CSV Analyzer in `Quick Studio` |
| **Brand & Marketer** | Filter brand-safe creator inventory, check sentiment risk flags, compare regional CPMs, and export a formula-driven media plan to Google Sheets. | `run-all --persona brand` |
| **Talent Agency / MCN** | Eliminate hours of manual pitch prep — auto-generate a formatted 10-slide deck, executive memo, and KNN lookalike creator comps in under 40 seconds. | `run-all --persona agency` |
| **Investor / Studio / Researcher** | Benchmark IP tiers, topic pillars, training loss convergence, and exact SQL ↔ MapReduce parity across 10 regions and 15 categories. | `run-all --persona investor` / `researcher` |

---

## Quickstart (Zero Installs Needed!)

The core engine uses **only the Python standard library** — no `pip install` required, no API keys, no Docker required.

From the repository root folder (after downloading or cloning this repository from GitHub):

**Windows PowerShell**
```powershell
$env:PYTHONPATH="src"

# OPTION 1 (Offline — No API key needed): Use bundled dummy CSV or full local CSV
python -m youtube_ip_agent.cli run-all --source dummy --outputs docs,sheets,slides,html
python -m youtube_ip_agent.cli run-all --source csv --persona agency --outputs all

# Generate ONLY the files you ask for (e.g., Docs & Slides only!)
python -m youtube_ip_agent.cli run-all --source dummy --outputs docs,slides

# OPTION 2 (Live — Optional YouTube Data API v3):
$env:YOUTUBE_API_KEY="YOUR_YOUTUBE_API_V3_KEY"
python -m youtube_ip_agent.cli run-all --source youtube-api --region IN --outputs docs,sheets,slides

# Everyday instant title audit + pitch email generator (< 1 second!)
python -m youtube_ip_agent.cli analyze-idea --title "Top 5 Free AI Tools for Students in 2026" --category Education --region IN --subs 50000 --channel "StudySpark" --brand "Notion"

# Everyday sponsor pricing & negotiation script calculator
python -m youtube_ip_agent.cli rate-card --views 75000 --category "Science & Technology" --region IN --engagement 6.0 --deal-type midroll_60s
```

**Included Dummy CSV (ready to open in Excel / Google Sheets or drag into the dashboard):**
- `data/dummy_youtube_data.csv` — 500 realistic YouTube trending rows (10 regions, 15 categories)
- `data/sample/youtube_trending_benchmark.csv` — 3,000-row extended benchmark CSV

**macOS / Linux**
```bash
PYTHONPATH=src python3 -m youtube_ip_agent.cli run-all --source dummy --outputs docs,sheets,slides,html
```

### All CLI Commands
| Command | What It Does |
|---|---|
| `run-all --source <csv\|dummy\|youtube-api> --outputs <all\|docs,sheets,slides,html>` | Runs the pipeline from **Local CSV**, **Dummy CSV**, or **Live YouTube Data API v3** and creates only the requested deliverables |
| `analyze-idea --title "..."` | Scores hook strength, sentiment, brand safety, thumbnail lift, best local upload time, SEO tags & drafts a pitch email |
| `rate-card --views <n>` | Calculates Low / Fair / Anchor sponsorship pricing in USD + local currency with deal-type & usage-rights multipliers |
| `ingest --download-open-data` | Fetches a free open-source YouTube Trending CSV mirror directly from GitHub (zero API key) |
| `hadoop` | Executes 3 standalone Hadoop Streaming MapReduce jobs locally |
| `bigquery` | Validates BigQuery DDL/ETL/Views/BQML SQL & estimates free Sandbox monthly cost |
| `personas` / `datasets` | Lists all 7 stakeholder profiles or supported open-source datasets |
| `serve --port 8080` | Starts a local zero-API preview server exposing `/`, `/health`, `/generate`, `/analyze-idea`, `/rate-card` |

---

## Automated Pitch Deliverables

Every `run-all` automatically creates polished files in `outputs/pitch_pack/` that import cleanly into **Google Workspace**:

| Deliverable | File | How to Open Free in Google Workspace |
|---|---|---|
| **Executive Pitch Brief** | `YouTube_IP_Brief_<persona>.docx` | Upload to Google Drive → Open with **Google Docs** |
| **6-Tab Media Plan & Financials** | `YouTube_IP_Media_Plan_<persona>.xlsx` | Upload to Google Drive → Open with **Google Sheets** (live `=SUM`, `=AVERAGE`, `=ROUND`, `=IF` formulas!) |
| **10-Slide Client Pitch Deck** | `YouTube_IP_Pitch_Deck_<persona>.pptx` | Upload to Google Drive → Open with **Google Slides** (16:9 dark executive theme + native tables + embedded PNG charts!) |
| **Interactive Everyday Dashboard** | `executive_dashboard.html` | Double-click in any browser — includes **Quick Studio**, Rate Calculator, private CSV Drop-In, SVG charts & CSV export! |

---

## Visual Previews (Auto-Generated by the Pipeline)

| Category Reach (SQL + Window Functions) | AI Model Benchmark (Held-Out Test R²) |
| :---: | :---: |
| ![Category Reach Bar Chart](outputs/charts/category_views_bar.png) | ![AI Model Benchmark Chart](outputs/charts/model_comparison_r2.png) |

| Deep Learning Training Convergence | Regional Sponsorship CPM Arbitrage |
| :---: | :---: |
| ![Training Loss Curves](outputs/charts/training_loss_curves.png) | ![Regional CPM Bar Chart](outputs/charts/regional_cpm_bar.png) |

---

## Under the Hood: Backend AI & Data Stack

The user interface stays simple and focused on **pitch prep & everyday analytics**, while the backend engine runs the complete **AI & Big Data stack**:

| Backend Layer | Technology Used | What It Powers Inside the Agent | Verified Result (3,000 Videos) |
|---|---|---|---|
| **Language & Narrative** | **NLP** (TF-IDF, Naive Bayes, Lexicon Safety, Topic Clustering) | Scores title hooks, checks brand-safety flags, discovers audience themes & writes executive pitch copy | **94.3%** sentiment accuracy, 6 content pillars |
| **Sequence & Visual Scoring** | **1D-CNN & 2D-CNN** (Conv → ReLU → MaxPool → Dense, SGD) | 1D-CNN learns engagement/hook motifs; 2D-CNN scores 6×6 thumbnail visual salience proxies | Converging loss; 2D-CNN R² = `0.0467`, 1D-CNN R² = `0.0101` |
| **Peer Discovery & Comps** | **KNN** (Weighted `k=7`, Euclidean + Cosine similarity) | Matches **Similar Creators**, estimates CPM comps & classifies IP tiers | View R² = `0.2667`, **CPM R² = `0.7839`**, Acc = **`62.7%`** |
| **Forecasting & Tiering** | **Multi-Task DNN** (`24→24→12→[Reg+Cls]`, Adam, He init, L2) | Jointly predicts video reach (`log_views`) & IP tier (`Emerging → Blockbuster`) | View R² = `0.2316`, Tier Acc = **`61.5%`** |
| **Blended Reach Score** | **Ensemble** (`0.45*DNN + 0.40*KNN + 0.15*CNN1D`) | Produces the final balanced forecast & 0–100 IP Score shown in Docs/Sheets/Slides | **Best R² = `0.3286`**, **RMSE = `0.6070`**, **MAPE = `3.94%`** |
| **Analytics Storage** | **SQL** Star Schema (`SQLite` CTEs & Window Functions) | Powers category shares, rankings, publish-window queries & dashboard aggregations | 6 tables + 2 pitch views |
| **Distributed Batch Engine** | **Hadoop** (3 MapReduce Streaming jobs + Hive ORC + Pig) | Reconciles large-scale category, tag & sentiment aggregations offline or on HDFS | **Exact SQL ↔ MapReduce Parity (`True`)** |
| **Cloud Warehouse & ML** | **BigQuery & BQML** (Partitioned DDL, Views, `DNN_REGRESSOR`, `KMEANS`) | Cloud-ready warehouse templates targeting the free BigQuery Sandbox tier | 4 SQL files validated, **`$0.00/mo`** Sandbox est. |

*(Technical reviewers can also expand the **"Under the Hood — Backend AI & Data Engine Diagnostics"** drawer at the bottom of `executive_dashboard.html` to view live engine metrics without cluttering the main user experience.)*

---

## System Architecture

```mermaid
flowchart LR
    subgraph Input["Open-Source Data (No API)"]
        A["Kaggle CSVs\n(datasnaek/youtube-new)"]
        B["GitHub Raw Mirror\n(IN trending CSV)"]
        C["Bundled Benchmark\n(3,000 rows, 10 regions)"]
    end

    subgraph Core["AI & Analytics Engine"]
        D["Feature Engine\n24d + Text + 1D Seq + 2D Grid"]
        E["NLP • 1D/2D CNN\nKNN • Multi-Task DNN"]
        F["SQL Star Schema\n(CTEs & Window Funcs)"]
        G["Hadoop MapReduce\nHive • Pig • Parity Check"]
        H["BigQuery & BQML\n(Free Sandbox Tier)"]
    end

    subgraph Output["Everyday & Pitch Tools"]
        I["Google Docs (.docx)"]
        J["Google Sheets (.xlsx)"]
        K["Google Slides (.pptx)"]
        L["Quick Studio Dashboard\n(.html + Rate Card + Email)"]
    end

    A & B & C --> D --> E
    E --> F & G & H
    F & G & H --> I & J & K & L
```

---

## Optional GCP Cloud Run Deploy

The server binds `0.0.0.0:$PORT`, uses `ThreadingHTTPServer`, pre-builds the dashboard in [deploy/Dockerfile](deploy/Dockerfile), accepts `POST /generate` (with `X-YouTube-API-Key` header or `YOUTUBE_API_KEY` env var), and serves safe downloads via `/download/<filename>`:

```bash
gcloud run deploy youtube-ip-agent --source . --region us-central1 --allow-unauthenticated
```

*(Note: to use Cloud Functions instead, deploy `deploy/main.py` with entrypoint `youtube_ip_pitch_http` and `deploy/requirements.txt`.)*

## Free Google Colab GPU Notebook

If you have Google One / free Colab, open [notebooks/YouTube_IP_Intelligence_Colab.ipynb](notebooks/YouTube_IP_Intelligence_Colab.ipynb) to run the full **PyTorch T4 GPU (Multi-Task DNN + 1D-CNN) + scikit-learn (KNN, TF-IDF, NMF, Naive Bayes) + pandas + matplotlib** workflow alongside the automated pitch exporter.

## Repository Structure

```text
├── src/youtube_ip_agent/
│   ├── config.py                  # 7 user personas, 15 categories, 10 regions, CPM priors
│   ├── studio.py                  # Everyday Title Analyzer, Rate Calculator & Pitch Email Generator
│   ├── pipeline.py                # End-to-end orchestrator
│   ├── cli.py                     # CLI: run-all, analyze-idea, rate-card, hadoop, bigquery, serve
│   ├── data/                      # Schema normalizer, zero-API downloader, benchmark generator, features
│   ├── models/                    # NLP, 1D/2D CNN, KNN, Multi-Task DNN, Ensemble & metrics
│   ├── warehouse/                 # SQLite star schema, Hadoop runner & BigQuery validator
│   ├── pitch/                     # PNG charts, .docx, .xlsx (formulas), .pptx (10 slides), HTML app
│   └── cloud/                     # Optional serverless HTTP handler & local preview server
├── sql/                           # Star-schema DDL, 10 CTE/window queries & reusable pitch views
├── hadoop/                        # 3 MapReduce mapper/reducer pairs, Hive HQL & Apache Pig ETL
├── bigquery/                      # Partitioned DDL, ETL SQL, BI views & BQML models
├── notebooks/                     # Free Google Colab T4 GPU notebook
├── deploy/                        # Optional free-tier Cloud Run Dockerfile & Cloud Build config
├── docs/                          # ARCHITECTURE.md, SYLLABUS_MAPPING.md, USER_GUIDE.md
├── tests/                         # Unit & integration tests (XML, formulas, parity, convergence)
└── .github/workflows/ci.yml       # Automated GitHub Actions CI
```

## Dataset Provenance

- **Supported real open-source datasets**: Kaggle *Trending YouTube Video Statistics* (`datasnaek/youtube-new`, CC0), GitHub raw India YouTube Trending CSV mirror, and modern multi-region YouTube trending CSVs (place any CSV inside `data/raw/` and it is ingested automatically).
- **Bundled offline benchmark**: `data/sample/youtube_trending_benchmark.csv` is a **deterministically generated synthetic dataset** matching the exact 16-column Kaggle schema (plus region/duration/thumbnail metadata) so tests and classrooms run offline immediately after `git clone`. Full details in [data/README.md](data/README.md).

## Running Tests

```powershell
$env:PYTHONPATH="src"
python -m unittest discover -s tests -v
```

## License

MIT License — see [LICENSE](LICENSE). Free for personal, academic, creator, and commercial use.
