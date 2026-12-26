"""Spec-compliant OOXML PowerPoint (.pptx) generator — Google Slides & PowerPoint importable.

Creates a 10-slide widescreen (16:9) Executive Client Pitch Deck using a cohesive
dark-slate + cyan/violet/amber/emerald executive design system, native shapes, KPI cards,
formatted tables, and embedded PNG charts — zero third-party dependencies.
"""

from __future__ import annotations

import zipfile
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple
from xml.sax.saxutils import escape

from youtube_ip_agent.config import PERSONA_PROFILES

# Widescreen 16:9 dimensions in EMUs (13.333 in x 7.5 in)
SLIDE_W = 12192000
SLIDE_H = 6858000


def _rect(shape_id: int, x: int, y: int, cx: int, cy: int, fill_hex: str, line_hex: Optional[str] = None) -> str:
    ln = f'<a:ln w="12700"><a:solidFill><a:srgbClr val="{line_hex}"/></a:solidFill></a:ln>' if line_hex else "<a:ln><a:noFill/></a:ln>"
    return (
        f"<p:sp><p:nvSpPr><p:cNvPr id=\"{shape_id}\" name=\"Rect{shape_id}\"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>"
        f"<p:spPr><a:xfrm><a:off x=\"{x}\" y=\"{y}\"/><a:ext cx=\"{cx}\" cy=\"{cy}\"/></a:xfrm>"
        f"<a:prstGeom prst=\"rect\"><a:avLst/></a:prstGeom>"
        f"<a:solidFill><a:srgbClr val=\"{fill_hex}\"/></a:solidFill>{ln}</p:spPr></p:sp>"
    )


def _textbox(
    shape_id: int,
    x: int,
    y: int,
    cx: int,
    cy: int,
    text: str,
    font_size_pt: int = 16,
    color_hex: str = "F8FAFC",
    bold: bool = False,
    align: str = "l",
    italic: bool = False,
) -> str:
    b_attr = ' b="1"' if bold else ""
    i_attr = ' i="1"' if italic else ""
    sz = int(font_size_pt * 100)
    paras = []
    for line in text.split("\n"):
        paras.append(
            f'<a:p><a:pPr algn="{align}"/><a:r><a:rPr lang="en-US" sz="{sz}"{b_attr}{i_attr} dirty="0">'
            f'<a:solidFill><a:srgbClr val="{color_hex}"/></a:solidFill>'
            f'<a:latin typeface="Calibri"/></a:rPr><a:t>{escape(line)}</a:t></a:r></a:p>'
        )
    return (
        f"<p:sp><p:nvSpPr><p:cNvPr id=\"{shape_id}\" name=\"Txt{shape_id}\"/>"
        f"<p:cNvSpPr txBox=\"1\"/><p:nvPr/></p:nvSpPr>"
        f"<p:spPr><a:xfrm><a:off x=\"{x}\" y=\"{y}\"/><a:ext cx=\"{cx}\" cy=\"{cy}\"/></a:xfrm>"
        f"<a:prstGeom prst=\"rect\"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>"
        f"<p:txBody><a:bodyPr wrap=\"square\" lIns=\"60000\" rIns=\"60000\" tIns=\"30000\" bIns=\"30000\"/><a:lstStyle/>"
        + "".join(paras)
        + "</p:txBody></p:sp>"
    )


def _pic(shape_id: int, rel_id: str, x: int, y: int, cx: int, cy: int, name: str) -> str:
    return (
        f"<p:pic><p:nvPicPr><p:cNvPr id=\"{shape_id}\" name=\"{escape(name)}\"/>"
        f"<p:cNvPicPr><a:picLocks noChangeAspect=\"1\"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>"
        f"<p:blipFill><a:blip r:embed=\"{rel_id}\"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>"
        f"<p:spPr><a:xfrm><a:off x=\"{x}\" y=\"{y}\"/><a:ext cx=\"{cx}\" cy=\"{cy}\"/></a:xfrm>"
        f"<a:prstGeom prst=\"rect\"><a:avLst/></a:prstGeom></p:spPr></p:pic>"
    )


def _table_shape(
    shape_id: int,
    x: int,
    y: int,
    cx: int,
    cy: int,
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    col_widths: Sequence[int],
    font_pt: int = 11,
) -> str:
    grid = "".join(f'<a:gridCol w="{w}"/>' for w in col_widths)
    sz = font_pt * 100
    hdr_h = 400000
    row_h = max(310000, int((cy - hdr_h) / max(len(rows), 1)))

    def cell_xml(txt: str, fill: str, color: str, bold: bool) -> str:
        b_attr = ' b="1"' if bold else ""
        return (
            f'<a:tc><a:txBody><a:bodyPr lIns="65000" rIns="65000" tIns="25000" bIns="25000"/><a:lstStyle/>'
            f'<a:p><a:r><a:rPr lang="en-US" sz="{sz}"{b_attr} dirty="0">'
            f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'
            f'<a:latin typeface="Calibri"/></a:rPr><a:t>{escape(str(txt))}</a:t></a:r></a:p></a:txBody>'
            f'<a:tcPr><a:solidFill><a:srgbClr val="{fill}"/></a:solidFill></a:tcPr></a:tc>'
        )

    xml_rows = [
        f'<a:tr h="{hdr_h}">' + "".join(cell_xml(h, "06B6D4", "0F172A", True) for h in headers) + "</a:tr>"
    ]
    for i, row in enumerate(rows):
        bg = "1E293B" if i % 2 == 0 else "0F172A"
        xml_rows.append(
            f'<a:tr h="{row_h}">' + "".join(cell_xml(str(val), bg, "F1F5F9", False) for val in row) + "</a:tr>"
        )

    return (
        f"<p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id=\"{shape_id}\" name=\"Tbl{shape_id}\"/>"
        f"<p:cNvGraphicFramePr><a:graphicFrameLocks noGrp=\"1\"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>"
        f"<p:xfrm><a:off x=\"{x}\" y=\"{y}\"/><a:ext cx=\"{cx}\" cy=\"{cy}\"/></p:xfrm>"
        f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
        f"<a:tbl><a:tblPr firstRow=\"1\" bandRow=\"1\"/><a:tblGrid>{grid}</a:tblGrid>"
        + "".join(xml_rows)
        + "</a:tbl></a:graphicData></a:graphic></p:graphicFrame>"
    )


def _slide_xml(shapes: Sequence[str], bg_hex: str = "0F172A") -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        "<p:cSld>"
        f'<p:bg><p:bgPr><a:solidFill><a:srgbClr val="{bg_hex}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
        "<p:spTree>"
        '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        "<p:grpSpPr><a:xfrm><a:off x=\"0\" y=\"0\"/><a:ext cx=\"0\" cy=\"0\"/>"
        "<a:chOff x=\"0\" y=\"0\"/><a:chExt cx=\"0\" cy=\"0\"/></a:xfrm></p:grpSpPr>"
        + "".join(shapes)
        + "</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>"
    )


def _header(tag: str, title: str, slide_num: int, accent: str = "06B6D4") -> List[str]:
    return [
        _rect(2, 0, 0, SLIDE_W, 85000, accent),
        _textbox(3, 550000, 260000, 5000000, 280000, tag.upper(), 11, accent, bold=True),
        _textbox(4, 550000, 510000, 10600000, 540000, title, 28, "F8FAFC", bold=True),
        _rect(5, 550000, 1080000, 11092000, 22000, "334155"),
        _textbox(6, 550000, 6460000, 8800000, 280000, "YOUTUBE IP INTELLIGENCE & PITCH AUTOMATION AGENT  |  ZERO-API OPEN-SOURCE EDITION", 9, "64748B"),
        _textbox(7, 10800000, 6460000, 850000, 280000, f"{slide_num} / 10", 10, "94A3B8", bold=True, align="r"),
    ]


def _kpi_card(base_id: int, x: int, y: int, cx: int, cy: int, label: str, value: str, sub: str, accent: str) -> List[str]:
    return [
        _rect(base_id, x, y, cx, cy, "1E293B", "334155"),
        _rect(base_id + 1, x, y, cx, 55000, accent),
        _textbox(base_id + 2, x + 180000, y + 180000, cx - 360000, 320000, label.upper(), 11, "94A3B8", bold=True),
        _textbox(base_id + 3, x + 180000, y + 520000, cx - 360000, 620000, value, 32, "F8FAFC", bold=True),
        _textbox(base_id + 4, x + 180000, y + 1180000, cx - 360000, 320000, sub, 11, accent),
    ]


def generate_pitch_pptx(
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
    """Create a 10-slide Google Slides-importable .pptx Executive Pitch Deck."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    persona = PERSONA_PROFILES.get(persona_key, PERSONA_PROFILES["agency"])

    slides_data: List[Tuple[str, List[Tuple[str, str, Path]]]] = []

    # Slide 1: Cover Slide
    s1 = [
        _rect(2, 0, 0, 220000, SLIDE_H, "06B6D4"),
        _rect(3, 220000, 0, 90000, SLIDE_H, "8B5CF6"),
        _textbox(4, 900000, 1280000, 10200000, 360000, "AUTOMATED CLIENT PITCH PACK", 14, "06B6D4", bold=True),
        _textbox(5, 900000, 1780000, 10400000, 1600000, "YouTube IP Intelligence &\nPitch Automation Agent", 46, "F8FAFC", bold=True),
        _textbox(6, 900000, 3600000, 9600000, 700000, f"Prepared for: {persona.title}  —  {persona.audience}", 20, "CBD5E1"),
        _rect(7, 900000, 4560000, 9800000, 25000, "334155"),
        _textbox(8, 900000, 4820000, 9800000, 560000, "Auto-generated Google Docs Brief  •  Google Sheets Media Plan  •  Google Slides Pitch Deck  •  Interactive Studio", 14, "94A3B8", bold=True),
        _textbox(9, 900000, 5420000, 9800000, 400000, "Zero manual data entry  |  Brand-safe creator intelligence & sponsorship forecasts", 12, "64748B"),
    ]
    slides_data.append((_slide_xml(s1, "0B1120"), []))

    # Slide 2: Executive KPI Snapshot
    s2 = _header("Executive Overview", "Portfolio Intelligence Snapshot", 2, "06B6D4")
    s2.extend(_kpi_card(20, 550000, 1450000, 2600000, 1680000, "Videos Analyzed", f"{summary_kpis['total_videos']:,}", f"{summary_kpis['channel_count']} Creator IP Properties", "06B6D4"))
    s2.extend(_kpi_card(30, 3380000, 1450000, 2600000, 1680000, "Cumulative Views", f"{summary_kpis['total_views_m']}M", f"Across {summary_kpis['region_count']} Global Markets", "8B5CF6"))
    s2.extend(_kpi_card(40, 6210000, 1450000, 2600000, 1680000, "Avg Engagement", f"{summary_kpis['avg_engagement_pct']}%", "Likes + Comments / Views", "10B981"))
    s2.extend(_kpi_card(50, 9040000, 1450000, 2600000, 1680000, "Est. Portfolio CPM", f"${summary_kpis['avg_cpm_usd']:.2f}", f"{summary_kpis['brand_safe_pct']}% Brand-Safe Inventory", "F59E0B"))
    s2.append(_rect(60, 550000, 3450000, 11092000, 2600000, "1E293B", "334155"))
    s2.append(_textbox(61, 820000, 3680000, 4200000, 360000, "EXECUTIVE BRIEFING", 12, "06B6D4", bold=True))
    s2.append(_textbox(62, 820000, 4050000, 10550000, 1800000, narrative["exec_summary"], 16, "E2E8F0"))
    slides_data.append((_slide_xml(s2), []))

    # Slide 3: Category Reach Chart
    s3 = _header("Market Landscape", "Category Reach & Demand Concentration", 3, "06B6D4")
    s3_media: List[Tuple[str, str, Path]] = []
    if "category_views" in chart_paths and chart_paths["category_views"].exists():
        s3_media.append(("rIdImg1", "category_views_bar.png", chart_paths["category_views"]))
        s3.append(_pic(10, "rIdImg1", 550000, 1280000, 8800000, 4830000, "category_views"))
    s3.append(_rect(20, 9550000, 1280000, 2100000, 4830000, "1E293B", "334155"))
    s3.append(_textbox(21, 9720000, 1500000, 1780000, 4200000, "KEY TAKEAWAYS\n\n• High-reach categories drive top-of-funnel scale.\n\n• Tech & Education command highest sponsorship CPMs.\n\n• SQL window RANK() segments priority verticals.", 13, "E2E8F0"))
    slides_data.append((_slide_xml(s3), s3_media))

    # Slide 4: Regional CPM Arbitrage
    s4 = _header("Global Expansion", "Regional Sponsorship CPM Arbitrage", 4, "8B5CF6")
    s4_media: List[Tuple[str, str, Path]] = []
    if "regional_cpm" in chart_paths and chart_paths["regional_cpm"].exists():
        s4_media.append(("rIdImg1", "regional_cpm_bar.png", chart_paths["regional_cpm"]))
        s4.append(_pic(10, "rIdImg1", 1100000, 1280000, 9992000, 4950000, "regional_cpm"))
    slides_data.append((_slide_xml(s4), s4_media))

    # Slide 5: Top Creator IP Table
    s5 = _header("Talent & IP Leaderboard", "Top 8 Creator Partners & Similar Peers", 5, "10B981")
    tbl_rows = [
        [
            str(r["channel_title"]),
            str(r["category_name"]),
            f"{r['ip_score']}",
            f"{int(r['avg_views']):,}",
            f"{r['avg_engagement_pct']}%",
            f"${float(r['avg_cpm_usd']):.2f}",
            str(r["lookalike_comps"]),
        ]
        for r in top_channels[:8]
    ]
    s5.append(_table_shape(
        10, 550000, 1320000, 11092000, 4800000,
        ["Creator IP", "Category", "IP Score", "Avg Views", "Eng %", "CPM", "Similar Creator Comps"],
        tbl_rows,
        [1950000, 1800000, 900000, 1250000, 880000, 900000, 3412000],
        font_pt=11,
    ))
    slides_data.append((_slide_xml(s5), []))

    # Slide 6: Content Themes
    s6 = _header("Audience & Content Themes", "Top-Performing Content Pillars & Sentiment", 6, "F59E0B")
    nlp_rows = [
        [str(t["label"]), str(t["keywords"]), str(t["video_count"]), f"{int(t['avg_views']):,}", f"{t['avg_ip_score']}"]
        for t in topic_summary[:6]
    ]
    s6.append(_table_shape(
        10, 550000, 1350000, 11092000, 3400000,
        ["Content Pillar", "Key Themes", "Videos", "Avg Views", "Avg IP Score"],
        nlp_rows,
        [2700000, 4192000, 1100000, 1650000, 1450000],
        font_pt=12,
    ))
    s6.append(_rect(20, 550000, 4950000, 11092000, 1200000, "1E293B", "F59E0B"))
    s6.append(_textbox(21, 780000, 5130000, 10600000, 880000, narrative["opportunity_thesis"], 14, "F1F5F9"))
    slides_data.append((_slide_xml(s6), []))

    # Slide 7: Thumbnail & Publish Window
    s7 = _header("Creative & Timing Strategy", "Visual Thumbnail Style & Best Publish Windows", 7, "F59E0B")
    s7_media: List[Tuple[str, str, Path]] = []
    if "thumbnail_cnn" in chart_paths and chart_paths["thumbnail_cnn"].exists():
        s7_media.append(("rIdImg1", "thumbnail_cnn_bar.png", chart_paths["thumbnail_cnn"]))
        s7.append(_pic(10, "rIdImg1", 500000, 1500000, 5480000, 3010000, "thumbnail_cnn"))
    if "publish_window" in chart_paths and chart_paths["publish_window"].exists():
        s7_media.append(("rIdImg2", "publish_window_line.png", chart_paths["publish_window"]))
        s7.append(_pic(11, "rIdImg2", 6200000, 1500000, 5480000, 3010000, "publish_window"))
    s7.append(_rect(20, 500000, 4820000, 11180000, 1200000, "1E293B", "334155"))
    s7.append(_textbox(21, 750000, 5020000, 10700000, 820000, "ACTIONABLE CREATIVE INSIGHT:  High-salience visual styles (face reaction, bold contrast, neon gaming) paired with 13:00–19:00 UTC publish windows consistently outperform baseline uploads across both views and engagement.", 15, "F1F5F9"))
    slides_data.append((_slide_xml(s7), s7_media))

    # Slide 8: Appendix — Forecast Validation
    s8 = _header("Appendix: Forecast Confidence", "Automated Intelligence Engine Validation", 8, "8B5CF6")
    s8_media: List[Tuple[str, str, Path]] = []
    if "model_r2" in chart_paths and chart_paths["model_r2"].exists():
        s8_media.append(("rIdImg1", "model_comparison_r2.png", chart_paths["model_r2"]))
        s8.append(_pic(10, "rIdImg1", 500000, 1480000, 5480000, 3010000, "model_r2"))
    if "training_loss" in chart_paths and chart_paths["training_loss"].exists():
        s8_media.append(("rIdImg2", "training_loss_curves.png", chart_paths["training_loss"]))
        s8.append(_pic(11, "rIdImg2", 6200000, 1480000, 5480000, 3010000, "training_loss"))
    ens = model_metrics.get("Ensemble (DNN+KNN+CNN1D)", {})
    dnn_m = model_metrics.get("DNN (Multi-Task MLP)", {})
    s8.append(_rect(20, 500000, 4820000, 11180000, 1200000, "1E293B", "8B5CF6"))
    s8.append(_textbox(21, 750000, 5030000, 10700000, 820000, f"BACK-TEST VALIDATION:  Combined Forecast R² = {ens.get('r2', 0):.4f}  |  RMSE = {ens.get('rmse', 0):.4f}  |  IP Tier Accuracy = {float(dnn_m.get('accuracy', 0))*100:.1f}%  |  Powered internally by NLP, CNN, KNN & DNN.", 15, "F1F5F9", bold=True))
    slides_data.append((_slide_xml(s8), s8_media))

    # Slide 9: Appendix — Automation & Data Governance
    s9 = _header("Appendix: Automation Backend", "Data Pipeline & Cloud Readiness", 9, "10B981")
    s9.extend(_kpi_card(20, 550000, 1450000, 3450000, 2150000, "Data Warehouse", "SQL Star Schema", "Structured dimensions & fact tables\npowering instant pitch queries", "06B6D4"))
    s9.extend(_kpi_card(30, 4370000, 1450000, 3450000, 2150000, "Batch Reconciliation", f"{'PASS' if hadoop_manifest.get('sql_mapreduce_parity') else 'CHECK'} Parity", f"Hadoop MapReduce + Hive + Pig\n{hadoop_manifest.get('mr_total_views', 0):,} views verified", "10B981"))
    s9.extend(_kpi_card(40, 8190000, 1450000, 3450000, 2150000, "Cloud Warehouse", f"${bq_report.get('estimated_monthly_cost_usd', 0.0):.2f} / mo", "BigQuery Partitioned DDL & BQML\nFree Sandbox Tier ready", "8B5CF6"))
    s9.append(_rect(50, 550000, 4050000, 11092000, 2000000, "1E293B", "334155"))
    s9.append(_textbox(51, 820000, 4280000, 10550000, 1600000, "END-TO-END AUTOMATION\nYouTube Analytics Data  →  Intelligent Enrichment & Scoring  →  Verified Warehouse & Batch Reconciliation  →  Formatted Google Docs, Sheets, Slides & Interactive Studio.", 16, "E2E8F0"))
    slides_data.append((_slide_xml(s9), []))

    # Slide 10: Next Steps & Multi-Spectrum Reach
    s10 = _header("Roadmap & Activation", "Action Plan & Broad Stakeholder Spectrum", 10, "F59E0B")
    s10.append(_rect(10, 550000, 1420000, 6200000, 4620000, "1E293B", "06B6D4"))
    s10.append(_textbox(11, 820000, 1660000, 5650000, 380000, "RECOMMENDED EXECUTION ROADMAP", 14, "06B6D4", bold=True))
    s10.append(_textbox(12, 820000, 2120000, 5650000, 3600000, narrative["action_plan"].replace(") ", ")\n   ").replace(" 2)", "\n\n2)").replace(" 3)", "\n\n3)").replace(" 4)", "\n\n4)"), 15, "F1F5F9"))
    s10.append(_rect(20, 7050000, 1420000, 4592000, 4620000, "1E293B", "8B5CF6"))
    s10.append(_textbox(21, 7320000, 1660000, 4050000, 380000, "7 SUPPORTED USER PERSONAS", 14, "8B5CF6", bold=True))
    persona_lines = "\n\n".join(f"•  {p.title}" for p in PERSONA_PROFILES.values())
    s10.append(_textbox(22, 7320000, 2150000, 4050000, 3650000, persona_lines, 14, "E2E8F0"))
    slides_data.append((_slide_xml(s10), []))

    # Package complete valid OOXML .pptx archive
    n_slides = len(slides_data)
    slide_master_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        '<p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="0F172A"/></a:solidFill></p:bgPr></p:bg>'
        '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree></p:cSld>'
        '<p:clrMap bg1="dk1" tx1="lt1" bg2="dk2" tx2="lt2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
        '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>'
        '<p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles></p:sldMaster>'
    )
    slide_layout_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank" preserve="1">'
        '<p:cSld name="Blank"><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree></p:cSld>'
        '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>'
    )
    theme_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="YouTubeIPDark">'
        '<a:themeElements>'
        '<a:clrScheme name="ExecDark">'
        '<a:dk1><a:srgbClr val="0F172A"/></a:dk1><a:lt1><a:srgbClr val="F8FAFC"/></a:lt1>'
        '<a:dk2><a:srgbClr val="1E293B"/></a:dk2><a:lt2><a:srgbClr val="CBD5E1"/></a:lt2>'
        '<a:accent1><a:srgbClr val="06B6D4"/></a:accent1><a:accent2><a:srgbClr val="8B5CF6"/></a:accent2>'
        '<a:accent3><a:srgbClr val="10B981"/></a:accent3><a:accent4><a:srgbClr val="F59E0B"/></a:accent4>'
        '<a:accent5><a:srgbClr val="3B82F6"/></a:accent5><a:accent6><a:srgbClr val="F43F5E"/></a:accent6>'
        '<a:hlink><a:srgbClr val="06B6D4"/></a:hlink><a:folHlink><a:srgbClr val="8B5CF6"/></a:folHlink>'
        '</a:clrScheme>'
        '<a:fontScheme name="Clean"><a:majorFont><a:latin typeface="Calibri"/></a:majorFont><a:minorFont><a:latin typeface="Calibri"/></a:minorFont></a:fontScheme>'
        '<a:fmtScheme name="Std"><a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst>'
        '<a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst>'
        '<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>'
        '<a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst></a:fmtScheme>'
        '</a:themeElements></a:theme>'
    )

    sld_ids = "".join(f'<p:sldId id="{256 + i}" r:id="rIdSld{i}"/>' for i in range(1, n_slides + 1))
    pres_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rIdMaster"/></p:sldMasterIdLst>'
        f'<p:sldIdLst>{sld_ids}</p:sldIdLst>'
        f'<p:sldSz cx="{SLIDE_W}" cy="{SLIDE_H}" type="screen16x9"/>'
        '<p:notesSz cx="6858000" cy="9144000"/></p:presentation>'
    )
    pres_rels = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
        '<Relationship Id="rIdMaster" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>',
        '<Relationship Id="rIdTheme" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="theme/theme1.xml"/>',
    ]
    ct_overrides = [
        '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>',
        '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>',
        '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>',
        '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>',
    ]
    for i in range(1, n_slides + 1):
        pres_rels.append(
            f'<Relationship Id="rIdSld{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>'
        )
        ct_overrides.append(
            f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
        )
    pres_rels.append("</Relationships>")

    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>'
        "</Relationships>"
    )
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Default Extension="png" ContentType="image/png"/>'
        + "".join(ct_overrides)
        + "</Types>"
    )

    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("ppt/presentation.xml", pres_xml)
        zf.writestr("ppt/_rels/presentation.xml.rels", "".join(pres_rels))
        zf.writestr("ppt/slideMasters/slideMaster1.xml", slide_master_xml)
        zf.writestr(
            "ppt/slideMasters/_rels/slideMaster1.xml.rels",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>'
            "</Relationships>",
        )
        zf.writestr("ppt/slideLayouts/slideLayout1.xml", slide_layout_xml)
        zf.writestr(
            "ppt/slideLayouts/_rels/slideLayout1.xml.rels",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>'
            "</Relationships>",
        )
        zf.writestr("ppt/theme/theme1.xml", theme_xml)

        written_media: set[str] = set()
        for i, (s_xml, media_list) in enumerate(slides_data, start=1):
            zf.writestr(f"ppt/slides/slide{i}.xml", s_xml)
            s_rels = [
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
                '<Relationship Id="rIdLayout" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>',
            ]
            for rid, fname, pth in media_list:
                s_rels.append(
                    f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/{fname}"/>'
                )
                if fname not in written_media:
                    zf.write(pth, f"ppt/media/{fname}")
                    written_media.add(fname)
            s_rels.append("</Relationships>")
            zf.writestr(f"ppt/slides/_rels/slide{i}.xml.rels", "".join(s_rels))

    return output_path
