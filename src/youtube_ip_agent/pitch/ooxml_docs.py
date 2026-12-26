"""Spec-compliant OOXML Word (.docx) generator — Google Docs & Microsoft Word importable.

Creates an executive-formatted YouTube IP Intelligence Pitch Brief with styled headings,
KPI summary table, NLP-generated narrative, creator leaderboard with KNN comps,
embedded PNG analytics chart, and action roadmap — zero third-party dependencies.
"""

from __future__ import annotations

import zipfile
from pathlib import Path
from typing import Dict, List, Optional, Sequence
from xml.sax.saxutils import escape

from youtube_ip_agent.config import PERSONA_PROFILES


def _p(
    text: str,
    size_half_pt: int = 21,
    color: str = "1E293B",
    bold: bool = False,
    italic: bool = False,
    space_before: int = 60,
    space_after: int = 100,
    shading: Optional[str] = None,
    border_bottom: Optional[str] = None,
) -> str:
    b_tag = "<w:b/>" if bold else ""
    i_tag = "<w:i/>" if italic else ""
    shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{shading}"/>' if shading else ""
    bdr = (
        f'<w:pBdr><w:bottom w:val="single" w:sz="12" w:space="4" w:color="{border_bottom}"/></w:pBdr>'
        if border_bottom
        else ""
    )
    return (
        f"<w:p>"
        f"<w:pPr>{shd}{bdr}<w:spacing w:before=\"{space_before}\" w:after=\"{space_after}\"/></w:pPr>"
        f"<w:r><w:rPr><w:rFonts w:ascii=\"Calibri\" w:hAnsi=\"Calibri\"/>"
        f"{b_tag}{i_tag}<w:color w:val=\"{color}\"/><w:sz w:val=\"{size_half_pt}\"/><w:szCs w:val=\"{size_half_pt}\"/>"
        f"</w:rPr><w:t xml:space=\"preserve\">{escape(text)}</w:t></w:r>"
        f"</w:p>"
    )


def _cell(text: str, width_dxa: int = 2200, fill: str = "FFFFFF", color: str = "1E293B", bold: bool = False, sz: int = 18) -> str:
    b_tag = "<w:b/>" if bold else ""
    return (
        f"<w:tc>"
        f"<w:tcPr><w:tcW w:w=\"{width_dxa}\" w:type=\"dxa\"/>"
        f"<w:shd w:val=\"clear\" w:color=\"auto\" w:fill=\"{fill}\"/>"
        f"<w:tcMar><w:top w:w=\"90\" w:type=\"dxa\"/><w:bottom w:w=\"90\" w:type=\"dxa\"/>"
        f"<w:left w:w=\"120\" w:type=\"dxa\"/><w:right w:w=\"120\" w:type=\"dxa\"/></w:tcMar></w:tcPr>"
        f"<w:p><w:pPr><w:spacing w:before=\"0\" w:after=\"0\"/></w:pPr>"
        f"<w:r><w:rPr><w:rFonts w:ascii=\"Calibri\" w:hAnsi=\"Calibri\"/>{b_tag}"
        f"<w:color w:val=\"{color}\"/><w:sz w:val=\"{sz}\"/><w:szCs w:val=\"{sz}\"/></w:rPr>"
        f"<w:t xml:space=\"preserve\">{escape(text)}</w:t></w:r></w:p></w:tc>"
    )


def _table(headers: Sequence[str], rows: Sequence[Sequence[str]], widths: Sequence[int]) -> str:
    total_w = sum(widths)
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    hdr_row = "<w:tr>" + "".join(_cell(h, w, fill="0F172A", color="F8FAFC", bold=True, sz=18) for h, w in zip(headers, widths)) + "</w:tr>"
    body_rows = []
    for idx, r in enumerate(rows):
        bg = "F1F5F9" if idx % 2 == 1 else "FFFFFF"
        body_rows.append(
            "<w:tr>" + "".join(_cell(str(val), w, fill=bg, color="0F172A", sz=17) for val, w in zip(r, widths)) + "</w:tr>"
        )
    return (
        f"<w:tbl><w:tblPr><w:tblW w:w=\"{total_w}\" w:type=\"dxa\"/>"
        f"<w:tblBorders>"
        f"<w:top w:val=\"single\" w:sz=\"6\" w:color=\"CBD5E1\"/>"
        f"<w:left w:val=\"single\" w:sz=\"4\" w:color=\"CBD5E1\"/>"
        f"<w:bottom w:val=\"single\" w:sz=\"6\" w:color=\"06B6D4\"/>"
        f"<w:right w:val=\"single\" w:sz=\"4\" w:color=\"CBD5E1\"/>"
        f"<w:insideH w:val=\"single\" w:sz=\"4\" w:color=\"E2E8F0\"/>"
        f"<w:insideV w:val=\"single\" w:sz=\"4\" w:color=\"E2E8F0\"/>"
        f"</w:tblBorders></w:tblPr><w:tblGrid>{grid}</w:tblGrid>"
        + hdr_row
        + "".join(body_rows)
        + "</w:tbl>"
    )


def _image_paragraph(rel_id: str, width_emu: int = 5850000, height_emu: int = 3210000, name: str = "chart.png") -> str:
    return f"""<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:before="120" w:after="160"/></w:pPr>
<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">
<wp:extent cx="{width_emu}" cy="{height_emu}"/>
<wp:effectExtent l="0" t="0" r="0" b="0"/>
<wp:docPr id="1" name="{escape(name)}"/>
<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>
<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">
<pic:nvPicPr><pic:cNvPr id="0" name="{escape(name)}"/><pic:cNvPicPr/></pic:nvPicPr>
<pic:blipFill><a:blip r:embed="{rel_id}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>
<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{width_emu}" cy="{height_emu}"/></a:xfrm>
<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>
</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>"""


def generate_pitch_docx(
    output_path: Path,
    persona_key: str,
    narrative: Dict[str, str],
    summary_kpis: Dict[str, object],
    top_channels: Sequence[Dict[str, object]],
    model_metrics: Dict[str, Dict[str, object]],
    topic_summary: Sequence[Dict[str, object]],
    hadoop_manifest: Dict[str, object],
    bq_report: Dict[str, object],
    chart_paths: Dict[str, Path],
) -> Path:
    """Write a complete, Google Docs-importable .docx Pitch Intelligence Brief."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    persona = PERSONA_PROFILES.get(persona_key, PERSONA_PROFILES["agency"])

    body_parts: List[str] = []
    # Title banner
    body_parts.append(_p("YOUTUBE IP INTELLIGENCE & PITCH AUTOMATION AGENT", 20, "06B6D4", bold=True, space_before=40, space_after=40, shading="0F172A"))
    body_parts.append(_p(narrative["headline"], 34, "F8FAFC", bold=True, space_before=20, space_after=60, shading="0F172A"))
    body_parts.append(_p(f"Prepared for: {persona.audience}  |  Zero-API Open-Source Intelligence Pipeline  |  Dataset: {summary_kpis['data_source']}", 17, "CBD5E1", italic=True, space_before=0, space_after=120, shading="0F172A"))

    # Executive Summary
    body_parts.append(_p("1. Executive Summary", 28, "0F172A", bold=True, space_before=180, space_after=80, border_bottom="06B6D4"))
    body_parts.append(_p(narrative["exec_summary"], 21, "1E293B", space_after=120))

    kpi_rows = [
        [
            f"{summary_kpis['total_videos']:,}",
            f"{summary_kpis['total_views_m']}M",
            f"{summary_kpis['avg_engagement_pct']}%",
            f"${summary_kpis['avg_cpm_usd']:.2f}",
            f"{summary_kpis['brand_safe_pct']}%",
        ]
    ]
    body_parts.append(_table(["Videos Analyzed", "Cumulative Views", "Avg Engagement", "Est. CPM (USD)", "Brand-Safe Share"], kpi_rows, [1950, 1950, 1950, 1950, 1950]))

    # Opportunity Thesis
    body_parts.append(_p("2. Strategic Thesis & Top Content Pillars", 28, "0F172A", bold=True, space_before=200, space_after=80, border_bottom="06B6D4"))
    body_parts.append(_p(narrative["opportunity_thesis"], 21, "1E293B", space_after=100))
    topic_rows = [
        [str(t["label"]), str(t["keywords"]), str(t["video_count"]), f"{int(t['avg_views']):,}", f"{t['avg_ip_score']}"]
        for t in topic_summary[:6]
    ]
    body_parts.append(_table(["Content Pillar", "Key Audience Themes", "Videos", "Avg Views", "Avg IP"], topic_rows, [2400, 3450, 1050, 1650, 1200]))

    # Embedded chart 1 if available
    media_entries: List[tuple[str, str, Path]] = []
    if "category_views" in chart_paths and chart_paths["category_views"].exists():
        media_entries.append(("rIdImg1", "category_views_bar.png", chart_paths["category_views"]))
        body_parts.append(_p("Figure 1: Category Reach Distribution (Cumulative Views in Millions)", 18, "475569", italic=True, space_before=140, space_after=40))
        body_parts.append(_image_paragraph("rIdImg1", name="category_views_bar.png"))

    # Top Creator IP Leaderboard
    body_parts.append(_p("3. Top Recommended Creator Partners & Similar Comps", 28, "0F172A", bold=True, space_before=200, space_after=80, border_bottom="06B6D4"))
    ch_rows = [
        [
            str(r["channel_title"]),
            str(r["category_name"]),
            f"{r['ip_score']}",
            f"{int(r['avg_views']):,}",
            f"${float(r['avg_cpm_usd']):.2f}",
            str(r["lookalike_comps"]),
        ]
        for r in top_channels[:10]
    ]
    body_parts.append(_table(["Creator IP", "Category", "IP Score", "Avg Views", "CPM", "Similar Creator Comps"], ch_rows, [1800, 1600, 950, 1300, 900, 3200]))

    # Appendix: Engine Validation
    body_parts.append(_p("Appendix A: Automated Forecast Engine Validation", 26, "0F172A", bold=True, space_before=200, space_after=80, border_bottom="8B5CF6"))
    body_parts.append(_p("Behind the scenes, the Pitch Automation Agent combines NLP, 1D/2D CNN, KNN, and a Multi-Task DNN to score titles, thumbnails, sentiment, peer comps, and reach forecasts.", 18, "475569", italic=True, space_after=80))
    model_rows = []
    for m_name, m_val in model_metrics.items():
        model_rows.append([
            m_name,
            str(m_val.get("r2", f"Acc {m_val.get('accuracy', 'N/A')}")),
            str(m_val.get("rmse", "—")),
            str(m_val.get("mae", "—")),
            str(m_val.get("accuracy", "—")),
        ])
    body_parts.append(_table(["Backend Component", "R2 / Score", "RMSE", "MAE", "Tier Acc"], model_rows, [3200, 1750, 1550, 1550, 1700]))

    if "model_r2" in chart_paths and chart_paths["model_r2"].exists():
        media_entries.append(("rIdImg2", "model_comparison_r2.png", chart_paths["model_r2"]))
        body_parts.append(_p("Figure 2: Back-Test Forecast Accuracy by Engine Component (R-Squared)", 18, "475569", italic=True, space_before=140, space_after=40))
        body_parts.append(_image_paragraph("rIdImg2", name="model_comparison_r2.png"))

    # Appendix B: Data Engineering Governance
    body_parts.append(_p("Appendix B: Data Pipeline & Cloud Readiness", 26, "0F172A", bold=True, space_before=200, space_after=80, border_bottom="10B981"))
    parity_txt = (
        f"• SQL Star-Schema Warehouse: Populated dimensions (dim_category, dim_region, dim_channel) and fact tables "
        f"(fact_video_trending, fact_ip_scores) supporting CTEs, window functions (RANK, DENSE_RANK, NTILE, ROW_NUMBER), and pitch views.\n"
        f"• Hadoop MapReduce Parity: Executed 3 streaming MapReduce jobs locally totaling {hadoop_manifest.get('mr_total_views', 0):,} views "
        f"(Parity with SQL: {hadoop_manifest.get('sql_mapreduce_parity', True)}). Hive HQL & Apache Pig scripts included.\n"
        f"• BigQuery Sandbox Readiness: {bq_report.get('total_sql_files', 4)} SQL/BQML scripts validated "
        f"(Partition: {bq_report.get('partition_key')}; Estimated monthly cost: ${bq_report.get('estimated_monthly_cost_usd', 0.0):.2f} on free Sandbox tier)."
    )
    for line in parity_txt.split("\n"):
        body_parts.append(_p(line, 20, "1E293B", space_after=70))

    # Action Plan
    body_parts.append(_p("6. Recommended Execution Plan", 28, "0F172A", bold=True, space_before=180, space_after=80, border_bottom="F59E0B"))
    body_parts.append(_p(narrative["action_plan"], 21, "1E293B", space_after=120))
    body_parts.append(_p("Deliverable note: Directly importable into Google Docs with zero API keys or formatting loss.", 16, "64748B", italic=True, space_before=120))

    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing">'
        "<w:body>"
        + "".join(body_parts)
        + '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/>'
        '<w:pgMar w:top="850" w:right="850" w:bottom="850" w:left="850"/></w:sectPr>'
        "</w:body></w:document>"
    )

    doc_rels = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
    ]
    for rid, fname, _ in media_entries:
        doc_rels.append(
            f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{fname}"/>'
        )
    doc_rels.append("</Relationships>")

    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        "</Relationships>"
    )

    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Default Extension="png" ContentType="image/png"/>'
        '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        "</Types>"
    )

    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("word/document.xml", doc_xml)
        zf.writestr("word/_rels/document.xml.rels", "".join(doc_rels))
        for _, fname, pth in media_entries:
            zf.write(pth, f"word/media/{fname}")

    return output_path
