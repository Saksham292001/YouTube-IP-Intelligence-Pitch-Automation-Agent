# Architecture & Data Flow

## System Overview

The **YouTube IP Intelligence & Pitch Automation Agent** re-architects the original serverless Google Cloud pitch-automation brief into a **100% free, zero-API, open-source-dataset-driven platform** capable of running identically on:
1. A student laptop (pure Python 3.10+ stdlib — **zero mandatory pip installs!**)
2. **Free Google Colab (T4 GPU)** with PyTorch, scikit-learn, pandas, and seaborn
3. **GitHub Actions CI** (automated testing + artifact builds)
4. **Optional GCP Free Tier** (BigQuery Sandbox + Cloud Run / Cloud Functions stubs)

## Component Architecture

```mermaid
flowchart LR
    subgraph Data["1. Open-Source Data Layer (No API)"]
        A["Kaggle CSVs\n(youtube-new)"]
        B["GitHub Raw Mirror\n(IN trending CSV)"]
        C["Bundled Benchmark\n(3,000 rows, 10 regions)"]
    end

    subgraph Feat["2. Feature Engineering"]
        D["Schema Normalizer\n(16 Canonical Cols)"]
        E["Tabular (24d)\nNLP Corpus\n1D Seq (12)\n2D Thumb Grid (6x6)"]
    end

    subgraph AI["3. Multi-Model AI Engine"]
        F["NLP Suite\nTF-IDF • NB • Topics • Safety"]
        G["1D-CNN & 2D-CNN\nConv+ReLU+MaxPool+SGD"]
        H["KNN Engine\nWeighted Reg/Cls + Comps"]
        I["Multi-Task DNN\nAdam • MSE + Cross-Entropy"]
    end

    subgraph BigData["4. Warehouse & Big Data"]
        J["SQLite Star Schema\nCTEs & Window Functions"]
        K["Hadoop MapReduce\n3 Streaming Jobs + Hive + Pig"]
        L["BigQuery & BQML\nPartitioned DDL + Cost Report"]
    end

    subgraph Pitch["5. Pitch Automation Agent"]
        M["Google Docs (.docx)"]
        N["Google Sheets (.xlsx w/ formulas)"]
        O["Google Slides (.pptx 10-slide)"]
        P["Interactive Dashboard (.html)"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> F & G & H & I
    F & G & H & I --> J & K & L
    J & K & L --> M & N & O & P
```

## Design Decisions

| Decision | Why It Matters |
|---|---|
| **Zero APIs** | Eliminates quota limits, billing accounts, and leaked credentials when uploaded publicly to GitHub. |
| **Pure-Python OOXML** | Generates real spec-compliant `.docx`, `.xlsx` (with live Excel formulas!), and `.pptx` (with embedded PNG charts!) importable directly into Google Docs, Sheets, and Slides — without third-party version fragility. |
| **Dual Runtime (Stdlib + Colab GPU)** | Runs locally on Python 3.10–3.14 instantly, while `notebooks/YouTube_IP_Intelligence_Colab.ipynb` showcases PyTorch GPU + scikit-learn + pandas for academic grading. |
| **SQL ↔ Hadoop Parity Check** | Subprocess execution verifies that distributed MapReduce category view totals match SQLite star-schema totals down to the exact integer. |
| **7 Stakeholder Personas** | One engine adapts scoring weights, executive narrative, and deliverable framing across Brands, Talent Agencies, Creators, Media Buyers, Studios, VCs, and AI Researchers. |
