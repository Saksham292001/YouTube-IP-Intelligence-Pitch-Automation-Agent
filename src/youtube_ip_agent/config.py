"""Central configuration, multi-spectrum personas, regions, and CPM benchmarks."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List


def get_project_root() -> Path:
    """Resolve repository root cleanly regardless of current working directory."""
    return Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class PersonaProfile:
    """Stakeholder profile enabling the platform to serve a broad user spectrum."""

    key: str
    title: str
    audience: str
    primary_goal: str
    kpi_weights: Dict[str, float]
    pitch_focus: str
    recommended_deliverables: List[str]


PERSONA_PROFILES: Dict[str, PersonaProfile] = {
    "brand": PersonaProfile(
        key="brand",
        title="Brand & Advertiser",
        audience="CMOs, Brand Managers & Performance Marketing Leads",
        primary_goal="Select brand-safe, high-intent creator IP maximizing ROAS and sentiment lift.",
        kpi_weights={"nlp_sentiment": 0.25, "brand_safety": 0.25, "engagement": 0.25, "cpm_efficiency": 0.25},
        pitch_focus="Brand safety, audience affinity, projected impressions, and sponsorship CPM efficiency.",
        recommended_deliverables=["Media Plan Workbook (.xlsx)", "Brand Partnership Deck (.pptx)", "Executive Memo (.docx)"],
    ),
    "agency": PersonaProfile(
        key="agency",
        title="Talent Agency & MCN",
        audience="Talent Managers, Sales Directors & Packaging Teams",
        primary_goal="Automate client pitch prep across creator rosters and benchmark lookalike IP comps.",
        kpi_weights={"ip_score": 0.30, "knn_comps": 0.25, "virality": 0.25, "revenue_potential": 0.20},
        pitch_focus="Roster differentiation, KNN comparable IP valuations, and cross-category sponsorship bundles.",
        recommended_deliverables=["Client Pitch Deck (.pptx)", "Rate Card & Forecast (.xlsx)", "Talent One-Pager (.docx)"],
    ),
    "creator": PersonaProfile(
        key="creator",
        title="Independent Creator",
        audience="YouTubers, Podcasters & Digital Filmmakers",
        primary_goal="Optimize titles, tags, thumbnail quality, upload timing, and sponsor pricing.",
        kpi_weights={"cnn_thumbnail": 0.25, "nlp_hook": 0.25, "engagement": 0.25, "timing": 0.25},
        pitch_focus="Actionable content optimization, best publish windows, and defensible sponsor rate justification.",
        recommended_deliverables=["Growth Playbook (.docx)", "Content Calendar & KPIs (.xlsx)", "Media Kit Slides (.pptx)"],
    ),
    "media_buyer": PersonaProfile(
        key="media_buyer",
        title="Media Buyer & Ad Ops",
        audience="Programmatic Buyers, Agency Planners & Investment Leads",
        primary_goal="Allocate budgets across regions and categories to hit target CPM, CPV, and reach curves.",
        kpi_weights={"cpm_efficiency": 0.35, "reach": 0.30, "brand_safety": 0.20, "consistency": 0.15},
        pitch_focus="Cross-market CPM arbitrage, reach concentration, and risk-adjusted impression forecasting.",
        recommended_deliverables=["Allocation Model (.xlsx)", "Investment Summary (.pptx)", "QBR Brief (.docx)"],
    ),
    "studio": PersonaProfile(
        key="studio",
        title="IP Licensor & Studio",
        audience="Development Executives, Licensing Heads & Merchandising Leads",
        primary_goal="Identify scalable video IP ready for series, podcasts, books, gaming, or consumer licensing.",
        kpi_weights={"ip_score": 0.35, "longevity": 0.25, "audience_passion": 0.25, "global_appeal": 0.15},
        pitch_focus="Multi-region portability, franchise durability, topic clustering, and derivative IP potential.",
        recommended_deliverables=["IP Valuation Dossier (.docx)", "Franchise Deck (.pptx)", "Market Sizing (.xlsx)"],
    ),
    "investor": PersonaProfile(
        key="investor",
        title="Investor & VC Analyst",
        audience="Media Funds, Creator-Economy VCs & M&A Analysts",
        primary_goal="Conduct quantitative due diligence on creator businesses, category growth, and valuation comps.",
        kpi_weights={"revenue_potential": 0.30, "momentum": 0.30, "diversification": 0.20, "virality": 0.20},
        pitch_focus="Revenue run-rate estimates, momentum velocity, saturation risk, and comparable multiples.",
        recommended_deliverables=["Investment Memo (.docx)", "Financial Model (.xlsx)", "IC Presentation (.pptx)"],
    ),
    "researcher": PersonaProfile(
        key="researcher",
        title="Educator & AI Researcher",
        audience="Students, Professors, Data Scientists & ML Engineers",
        primary_goal="Benchmark NLP, CNN, KNN, DNN, SQL, Hadoop MapReduce, and BigQuery on an open YouTube schema.",
        kpi_weights={"model_r2": 0.30, "parity": 0.30, "reproducibility": 0.25, "coverage": 0.15},
        pitch_focus="Ablation metrics, algorithm parity, statistical rigor, and reproducible pipeline execution.",
        recommended_deliverables=["Technical Report (.docx)", "Model Benchmark Sheet (.xlsx)", "Capstone Deck (.pptx)"],
    ),
}

# Standard YouTube Data API / Kaggle category_id mapping
YOUTUBE_CATEGORIES: Dict[int, str] = {
    1: "Film & Animation",
    2: "Autos & Vehicles",
    10: "Music",
    15: "Pets & Animals",
    17: "Sports",
    19: "Travel & Events",
    20: "Gaming",
    22: "People & Blogs",
    23: "Comedy",
    24: "Entertainment",
    25: "News & Politics",
    26: "Howto & Style",
    27: "Education",
    28: "Science & Technology",
    29: "Nonprofits & Activism",
}

# Region codes matching Kaggle Trending YouTube Video Statistics multi-country datasets
REGION_METADATA: Dict[str, Dict[str, object]] = {
    "US": {"name": "United States", "cpm_mult": 1.45, "currency": "USD", "timezone_offset": -5},
    "GB": {"name": "United Kingdom", "cpm_mult": 1.25, "currency": "GBP", "timezone_offset": 0},
    "CA": {"name": "Canada", "cpm_mult": 1.20, "currency": "CAD", "timezone_offset": -5},
    "DE": {"name": "Germany", "cpm_mult": 1.15, "currency": "EUR", "timezone_offset": 1},
    "FR": {"name": "France", "cpm_mult": 1.05, "currency": "EUR", "timezone_offset": 1},
    "IN": {"name": "India", "cpm_mult": 0.38, "currency": "INR", "timezone_offset": 5.5},
    "JP": {"name": "Japan", "cpm_mult": 1.10, "currency": "JPY", "timezone_offset": 9},
    "KR": {"name": "South Korea", "cpm_mult": 0.95, "currency": "KRW", "timezone_offset": 9},
    "BR": {"name": "Brazil", "cpm_mult": 0.45, "currency": "BRL", "timezone_offset": -3},
    "MX": {"name": "Mexico", "cpm_mult": 0.42, "currency": "MXN", "timezone_offset": -6},
}

# Indicative creator sponsorship CPM (USD per 1,000 views) by category before region/engagement adjustments
CATEGORY_BASE_CPM: Dict[str, float] = {
    "Science & Technology": 28.0,
    "Education": 24.0,
    "Autos & Vehicles": 22.0,
    "Howto & Style": 19.5,
    "Travel & Events": 18.0,
    "News & Politics": 16.5,
    "Sports": 16.0,
    "Gaming": 14.5,
    "Film & Animation": 15.0,
    "Entertainment": 13.5,
    "People & Blogs": 13.0,
    "Comedy": 12.5,
    "Pets & Animals": 12.0,
    "Music": 10.5,
    "Nonprofits & Activism": 11.0,
}

# Open-source datasets supported without API keys
OPEN_SOURCE_DATASETS: Dict[str, Dict[str, str]] = {
    "kaggle_trending_classic": {
        "name": "Kaggle Trending YouTube Video Statistics (datasnaek/youtube-new)",
        "url": "https://www.kaggle.com/datasets/datasnaek/youtube-new",
        "license": "CC0: Public Domain",
        "format": "USvideos.csv, INvideos.csv, GBvideos.csv, CAvideos.csv + *_category_id.json",
    },
    "github_in_trending": {
        "name": "YouTube India Trending CSV Mirror (GitHub Raw, No API)",
        "url": "https://raw.githubusercontent.com/harshitjain-hj/Youtube-Trend-Analysis/master/IN_youtube_trending_data.csv",
        "license": "Public GitHub mirror of open Kaggle YouTube trending data",
        "format": "IN_youtube_trending_data.csv",
    },
    "github_dataset_sample": {
        "name": "Luminati YouTube Dataset Sample (GitHub)",
        "url": "https://github.com/luminati-io/YouTube-dataset-sample",
        "license": "Public Sample",
        "format": "CSV metadata sample",
    },
}


@dataclass
class AppConfig:
    """Runtime paths and model hyperparameters."""

    project_root: Path = field(default_factory=get_project_root)
    random_seed: int = 42
    benchmark_rows: int = 3000
    train_ratio: float = 0.80
    knn_k: int = 7
    dnn_epochs: int = 35
    dnn_lr: float = 0.015
    cnn_epochs: int = 20
    cnn_lr: float = 0.012
    nlp_topics: int = 6
    default_persona: str = "agency"

    @property
    def data_dir(self) -> Path:
        return self.project_root / "data"

    @property
    def raw_data_dir(self) -> Path:
        return self.data_dir / "raw"

    @property
    def sample_data_dir(self) -> Path:
        return self.data_dir / "sample"

    @property
    def processed_dir(self) -> Path:
        return self.data_dir / "processed"

    @property
    def output_dir(self) -> Path:
        return self.project_root / "outputs"

    @property
    def pitch_dir(self) -> Path:
        return self.output_dir / "pitch_pack"

    @property
    def charts_dir(self) -> Path:
        return self.output_dir / "charts"

    @property
    def reports_dir(self) -> Path:
        return self.output_dir / "reports"

    @property
    def db_path(self) -> Path:
        return self.processed_dir / "youtube_ip_warehouse.db"

    def ensure_dirs(self) -> None:
        for path in (
            self.raw_data_dir,
            self.sample_data_dir,
            self.processed_dir,
            self.output_dir,
            self.pitch_dir,
            self.charts_dir,
            self.reports_dir,
        ):
            path.mkdir(parents=True, exist_ok=True)
