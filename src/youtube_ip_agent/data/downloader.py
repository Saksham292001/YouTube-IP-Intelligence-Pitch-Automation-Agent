"""Zero-API open-source YouTube dataset downloader and local loader."""

from __future__ import annotations

import csv
import urllib.request
from pathlib import Path
from typing import List, Optional, Tuple

from youtube_ip_agent.config import AppConfig, OPEN_SOURCE_DATASETS
from youtube_ip_agent.data.benchmark_generator import generate_benchmark_csv
from youtube_ip_agent.data.schema import VideoRecord, load_category_map, normalize_row


def download_open_source_csv(target_dir: Path, dataset_key: str = "github_in_trending", timeout: int = 30) -> Path:
    """Attempt a direct zero-API download of an open-source YouTube CSV dataset."""
    if dataset_key not in OPEN_SOURCE_DATASETS:
        raise ValueError(f"Unknown dataset key '{dataset_key}'. Options: {list(OPEN_SOURCE_DATASETS)}")
    url = OPEN_SOURCE_DATASETS[dataset_key]["url"]
    if not url.endswith(".csv"):
        raise ValueError(
            f"Dataset '{dataset_key}' requires manual browser download from: {url}. "
            "Drop the extracted CSV file(s) into data/raw/ and re-run."
        )
    target_dir.mkdir(parents=True, exist_ok=True)
    out_file = target_dir / url.rsplit("/", 1)[-1]
    urllib.request.urlretrieve(url, out_file)  # nosec B310 - explicit open-source dataset URL
    return out_file


def _infer_region_from_filename(path: Path) -> str:
    name = path.name.upper()
    for code in ("US", "GB", "CA", "DE", "FR", "IN", "JP", "KR", "BR", "MX", "RU"):
        if name.startswith(code):
            return code
    return "US"


def load_dataset(
    config: AppConfig,
    csv_path: Optional[Path] = None,
    max_rows: Optional[int] = None,
    download_open_data: bool = False,
) -> Tuple[List[VideoRecord], str]:
    """Load YouTube trending records with priority: explicit CSV > data/raw/*.csv > benchmark."""
    config.ensure_dirs()
    cat_json = config.raw_data_dir / "US_category_id.json"
    if not cat_json.exists():
        cat_json = config.sample_data_dir / "US_category_id.json"
    category_map = load_category_map(cat_json)

    source_files: List[Path] = []
    source_label = "open_source_csv"

    if csv_path is not None:
        source_files = [csv_path]
        source_label = f"custom_csv:{csv_path.name}"
    else:
        if download_open_data:
            try:
                downloaded = download_open_source_csv(config.raw_data_dir)
                source_files = [downloaded]
                source_label = f"github_open_data:{downloaded.name}"
            except Exception as exc:
                print(f"[WARN] Could not download open-source CSV ({exc}). Falling back to local dataset.")

        if not source_files:
            raw_csvs = sorted(config.raw_data_dir.glob("*.csv"))
            if raw_csvs:
                source_files = raw_csvs
                source_label = "kaggle_raw:" + ",".join(p.name for p in raw_csvs)

        if not source_files:
            benchmark_file = config.sample_data_dir / "youtube_trending_benchmark.csv"
            if not benchmark_file.exists():
                generate_benchmark_csv(benchmark_file, num_rows=config.benchmark_rows, seed=config.random_seed)
            source_files = [benchmark_file]
            source_label = "benchmark_open_schema:youtube_trending_benchmark.csv"

    records: List[VideoRecord] = []
    for path in source_files:
        region_hint = _infer_region_from_filename(path)
        with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
            reader = csv.DictReader(f)
            for raw_row in reader:
                rec = normalize_row(
                    raw_row,
                    category_map=category_map,
                    default_region=region_hint,
                    data_source=source_label,
                )
                records.append(rec)
                if max_rows is not None and len(records) >= max_rows:
                    return records, source_label
    return records, source_label
