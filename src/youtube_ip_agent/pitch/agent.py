"""Pitch Automation Agent orchestrating Charts + DOCX + XLSX + PPTX + HTML generation."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Sequence

from youtube_ip_agent.config import AppConfig, PERSONA_PROFILES
from youtube_ip_agent.models.ensemble import IntelligenceSuiteResult
from youtube_ip_agent.pitch.charts import generate_executive_charts
from youtube_ip_agent.pitch.html_dashboard import generate_html_dashboard
from youtube_ip_agent.pitch.ooxml_docs import generate_pitch_docx
from youtube_ip_agent.pitch.ooxml_sheets import generate_pitch_xlsx
from youtube_ip_agent.pitch.ooxml_slides import generate_pitch_pptx


def build_summary_kpis(
    video_scores: Sequence[Dict[str, object]],
    source_label: str,
    sql_results: Dict[str, object],
) -> Dict[str, object]:
    n = max(len(video_scores), 1)
    total_views = sum(int(r["views"]) for r in video_scores)
    avg_eng = sum(float(r["engagement_rate_pct"]) for r in video_scores) / n
    avg_cpm = sum(float(r["predicted_cpm_usd"]) for r in video_scores) / n
    safe_cnt = int(sql_results.get("brand_safe_video_count", 0))
    return {
        "data_source": source_label,
        "total_videos": len(video_scores),
        "channel_count": len({str(r["channel_title"]) for r in video_scores}),
        "region_count": len({str(r["region"]) for r in video_scores}),
        "total_views": total_views,
        "total_views_m": round(total_views / 1_000_000.0, 1),
        "avg_engagement_pct": round(avg_eng, 2),
        "avg_cpm_usd": round(avg_cpm, 2),
        "brand_safe_pct": round((safe_cnt / n) * 100.0, 1),
    }


VALID_OUTPUT_KINDS = ("docs", "sheets", "slides", "html")


def parse_requested_outputs(outputs: str | Sequence[str] | None) -> set[str]:
    """Parse 'all', 'docs,slides', or ['docs','slides'] into a normalized output set."""
    if outputs is None:
        return set(VALID_OUTPUT_KINDS)
    if isinstance(outputs, str):
        raw = [p.strip().lower() for p in outputs.split(",") if p.strip()]
    else:
        raw = [str(p).strip().lower() for p in outputs if str(p).strip()]
    if not raw or "all" in raw:
        return set(VALID_OUTPUT_KINDS)
    aliases = {"doc": "docs", "docx": "docs", "sheet": "sheets", "xlsx": "sheets", "slide": "slides", "pptx": "slides", "dashboard": "html"}
    selected: set[str] = set()
    for item in raw:
        mapped = aliases.get(item, item)
        if mapped in VALID_OUTPUT_KINDS:
            selected.add(mapped)
        else:
            raise ValueError(f"Unknown output '{item}'. Valid options: all, docs, sheets, slides, html")
    return selected or set(VALID_OUTPUT_KINDS)


def generate_pitch_pack(
    config: AppConfig,
    suite: IntelligenceSuiteResult,
    sql_results: Dict[str, object],
    hadoop_manifest: Dict[str, object],
    bq_report: Dict[str, object],
    source_label: str,
    persona_key: str = "agency",
    outputs: str | Sequence[str] | None = "all",
) -> Dict[str, str]:
    """Generate requested pitch deliverables (docs, sheets, slides, html) on demand."""
    config.ensure_dirs()
    selected = parse_requested_outputs(outputs)
    persona = PERSONA_PROFILES.get(persona_key, PERSONA_PROFILES["agency"])
    summary_kpis = build_summary_kpis(suite.video_scores, source_label, sql_results)
    narrative = suite.nlp_engine.generate_pitch_narrative(
        persona_key=persona.key,
        top_channels=suite.channel_leaderboard,
        summary_kpis=summary_kpis,
        top_topics=suite.topic_summary,
    )

    chart_paths = (
        generate_executive_charts(config.charts_dir, sql_results, suite.model_metrics)
        if ("docs" in selected or "slides" in selected)
        else {}
    )

    deliverables: Dict[str, str] = {}
    if "docs" in selected:
        deliverables["docx"] = str(
            generate_pitch_docx(
                config.pitch_dir / f"YouTube_IP_Brief_{persona.key}.docx",
                persona_key=persona.key,
                narrative=narrative,
                summary_kpis=summary_kpis,
                top_channels=suite.channel_leaderboard,
                model_metrics=suite.model_metrics,
                topic_summary=suite.topic_summary,
                hadoop_manifest=hadoop_manifest,
                bq_report=bq_report,
                chart_paths=chart_paths,
            )
        )
    if "sheets" in selected:
        deliverables["xlsx"] = str(
            generate_pitch_xlsx(
                config.pitch_dir / f"YouTube_IP_Media_Plan_{persona.key}.xlsx",
                persona_title=persona.title,
                summary_kpis=summary_kpis,
                top_channels=suite.channel_leaderboard,
                sql_results=sql_results,
                model_metrics=suite.model_metrics,
                video_scores=suite.video_scores,
            )
        )
    if "slides" in selected:
        deliverables["pptx"] = str(
            generate_pitch_pptx(
                config.pitch_dir / f"YouTube_IP_Pitch_Deck_{persona.key}.pptx",
                persona_key=persona.key,
                narrative=narrative,
                summary_kpis=summary_kpis,
                top_channels=suite.channel_leaderboard,
                model_metrics=suite.model_metrics,
                topic_summary=suite.topic_summary,
                hadoop_manifest=hadoop_manifest,
                bq_report=bq_report,
                chart_paths=chart_paths,
            )
        )
    if "html" in selected:
        deliverables["html"] = str(
            generate_html_dashboard(
                config.pitch_dir / "executive_dashboard.html",
                persona_key=persona.key,
                narrative=narrative,
                summary_kpis=summary_kpis,
                top_channels=suite.channel_leaderboard,
                sql_results=sql_results,
                model_metrics=suite.model_metrics,
                topic_summary=suite.topic_summary,
                video_scores=suite.video_scores,
                hadoop_manifest=hadoop_manifest,
                bq_report=bq_report,
            )
        )

    manifest = {
        "persona": persona.key,
        "requested_outputs": sorted(selected),
        "summary_kpis": summary_kpis,
        "narrative": narrative,
        "deliverables": {
            **deliverables,
            "charts": {k: str(v) for k, v in chart_paths.items()},
        },
        "model_metrics": suite.model_metrics,
        "feature_importance": suite.feature_importance,
    }
    (config.reports_dir / "pipeline_summary.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    return deliverables
