# Syllabus Mapping & Viva / Exam Preparation Guide

This document maps every required Data Analytics & AI syllabus topic directly to executable code, mathematical formulations, and verifiable outputs in this repository.

| Syllabus Topic | Implementation Files | Algorithm / Technique | Business Purpose in Project |
|---|---|---|---|
| **NLP** | `src/youtube_ip_agent/models/nlp.py` | TF-IDF Vectorization, Cosine Similarity Search, Multinomial Naive Bayes + Lexicon Sentiment, Spherical Topic Clustering (NMF in Colab), Title-Hook Scoring, Automated Pitch Narrative | Extracts content pillars, detects brand-safety risk flags, scores title hooks, and drafts client pitch memos without LLM APIs. |
| **CNN** | `src/youtube_ip_agent/models/cnn.py` | **1D-CNN**: `Conv1D(4×3) → ReLU → MaxPool1D(2) → Dense(1)`<br>**2D-CNN**: `Conv2D(3×3×3) → ReLU → MaxPool2D(2×2) → Dense(1)` (analytical backprop + SGD; PyTorch GPU version in Colab) | 1D-CNN captures engagement/hook temporal sequences; 2D-CNN scores 6×6 thumbnail visual salience proxies. |
| **KNN** | `src/youtube_ip_agent/models/knn.py` | Distance-weighted KNN Regressor & Classifier (`k=7`, Euclidean) + Cosine Similarity Lookalike Matcher | Predicts views & sponsorship CPM, classifies IP tiers, and finds closest creator peer comps for pitch bundles. |
| **DNN** | `src/youtube_ip_agent/models/dnn.py` | Multi-Task MLP `24 → 24(ReLU) → 12(ReLU) → [Reg(1) + Cls(4)]` with He Init, L2 Regularization, Adam Optimizer, Dual Loss (`MSE + 0.35 * CrossEntropy`) | Predicts reach (`log_views`) and 4-class IP Valuation Tier (`Emerging/Growth/Premium/Blockbuster`) with feature attribution. |
| **SQL** | `sql/01_schema.sql`, `sql/02_analytics_queries.sql`, `sql/03_pitch_views.sql`, `warehouse/sql_warehouse.py` | Normalized Star Schema (`dim_category`, `dim_region`, `dim_channel`, `fact_video_trending`, `fact_ip_scores`), CTEs (`WITH`), Window Functions (`RANK`, `DENSE_RANK`, `NTILE`, `ROW_NUMBER`, `SUM() OVER`), Reusable Views | Single source of truth powering executive dashboards, media plans, and automated pitch packs. |
| **Hadoop** | `hadoop/*.py`, `hadoop/hive_queries.hql`, `hadoop/pig_analytics.pig`, `warehouse/hadoop_runner.py` | 3 Hadoop Streaming MapReduce jobs (`mapper | sort | reducer`) for Category Stats, Tag Document Frequency, and Region×Sentiment + Hive ORC partitioned table + Pig Latin ETL | Distributed batch aggregation on HDFS with automated local SQL ↔ MapReduce integer parity check. |
| **BigQuery** | `bigquery/*.sql`, `warehouse/bigquery_parity.py` | Partitioned (`DATE(publish_time)`) & Clustered (`region, category_id, channel_title`) DDL, deduplicated staging SQL, BI Views, **BigQuery ML** (`LINEAR_REG`, `DNN_REGRESSOR`, `KMEANS`), Free Sandbox cost estimator | Production Google Cloud warehouse readiness at `$0.00/mo` within the free BigQuery Sandbox quota (10 GB + 1 TB/mo). |

## Quick Viva Talking Points

1. **Why predict `log1p(views)` instead of raw views?** YouTube views follow a heavy-tailed log-normal distribution (spanning 18K to 95M). Training on `log1p(views)` prevents mega-viral outliers from dominating MSE gradients.
2. **Why combine DNN + KNN + 1D-CNN?** DNN learns smooth global nonlinearities, KNN preserves local neighborhood peer structure (great for creator comps), and 1D-CNN captures local adjacent feature motifs. Blending reduces variance.
3. **Why partition by date & cluster by region/category in BigQuery?** Partition pruning avoids scanning historical dates, and clustering sorts rows within partitions so pitch queries filtered by `region` or `category_id` scan minimal bytes — staying well inside the free Sandbox tier.
4. **How does MapReduce guarantee exact parity with SQL?** Every row is mapped to a `category_id` key, shuffled/sorted by key, and summed in the reducer using integer arithmetic. Our automated test asserts `mr_total_views == sql_total_views`.
5. **Why zero API keys?** Both academic reproducibility and GitHub security require anyone cloning the repo to execute the full pipeline cleanly without exposing YouTube/Google OAuth secrets or incurring billing charges.
