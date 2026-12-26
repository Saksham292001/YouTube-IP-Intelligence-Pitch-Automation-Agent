"""Spec-compliant OOXML Excel (.xlsx) generator — Google Sheets & Microsoft Excel importable.

Generates a 6-tab Media Plan & Analytics Workbook containing REAL dynamic Excel formulas
(=SUM, =AVERAGE, =ROUND, =IF, =COUNTA), styled executive headers, alternating rows,
column widths, and number formats — zero third-party dependencies.
"""

from __future__ import annotations

import zipfile
from pathlib import Path
from typing import Dict, List, Sequence, Tuple, Union
from xml.sax.saxutils import escape

CellValue = Union[str, int, float, bool]


def _col_letter(col_idx: int) -> str:
    """1-indexed column number -> Excel column letter (A, B, ..., AA)."""
    res = ""
    n = col_idx
    while n > 0:
        n, rem = divmod(n - 1, 26)
        res = chr(65 + rem) + res
    return res


def _is_formula(v: CellValue) -> bool:
    return isinstance(v, str) and v.startswith("=")


def _build_styles_xml() -> str:
    # Style indices:
    # 0: default body
    # 1: dark header white bold
    # 2: title banner (navy fill, large cyan/white bold)
    # 3: zebra body text
    # 4: integer #,##0
    # 5: decimal 0.00
    # 6: currency $#,##0.00
    # 7: bold totals row
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <numFmts count="3">
    <numFmt numFmtId="164" formatCode="#,##0"/>
    <numFmt numFmtId="165" formatCode="0.00"/>
    <numFmt numFmtId="166" formatCode="$#,##0.00"/>
  </numFmts>
  <fonts count="4">
    <font><sz val="10"/><color rgb="FF1E293B"/><name val="Calibri"/></font>
    <font><b/><sz val="10"/><color rgb="FFF8FAFC"/><name val="Calibri"/></font>
    <font><b/><sz val="14"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>
    <font><b/><sz val="10"/><color rgb="FF0F172A"/><name val="Calibri"/></font>
  </fonts>
  <fills count="5">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF0F172A"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFF1F5F9"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFE0F2FE"/></patternFill></fill>
  </fills>
  <borders count="2">
    <border><left/><right/><top/><bottom/><diagonal/></border>
    <border>
      <left style="thin"><color rgb="FFCBD5E1"/></left>
      <right style="thin"><color rgb="FFCBD5E1"/></right>
      <top style="thin"><color rgb="FFCBD5E1"/></top>
      <bottom style="thin"><color rgb="FF06B6D4"/></bottom>
      <diagonal/>
    </border>
  </borders>
  <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
  <cellXfs count="8">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="2" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/>
    <xf numFmtId="0" fontId="0" fillId="3" borderId="0" xfId="0" applyFill="1"/>
    <xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>
    <xf numFmtId="165" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>
    <xf numFmtId="166" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>
    <xf numFmtId="0" fontId="3" fillId="4" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1"/>
  </cellXfs>
</styleSheet>"""


def _build_sheet_xml(
    rows: Sequence[Sequence[Tuple[CellValue, int]]],
    col_widths: Sequence[int],
    title_banner: str | None = None,
) -> str:
    parts = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
        '<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>',
        "<cols>",
    ]
    for idx, w in enumerate(col_widths, start=1):
        parts.append(f'<col min="{idx}" max="{idx}" width="{w}" customWidth="1"/>')
    parts.append("</cols><sheetData>")

    start_r = 1
    if title_banner:
        parts.append(
            f'<row r="1" ht="26" customHeight="1">'
            f'<c r="A1" t="inlineStr" s="2"><is><t>{escape(title_banner)}</t></is></c>'
            f"</row>"
        )
        start_r = 2

    for r_off, row in enumerate(rows):
        r_num = start_r + r_off
        ht = ' ht="22" customHeight="1"' if r_off == 0 else ""
        parts.append(f'<row r="{r_num}"{ht}>')
        for c_off, (val, style_idx) in enumerate(row, start=1):
            ref = f"{_col_letter(c_off)}{r_num}"
            if _is_formula(val):
                formula = str(val)[1:]
                parts.append(f'<c r="{ref}" s="{style_idx}"><f>{escape(formula)}</f></c>')
            elif isinstance(val, bool):
                parts.append(f'<c r="{ref}" t="b" s="{style_idx}"><v>{1 if val else 0}</v></c>')
            elif isinstance(val, (int, float)):
                parts.append(f'<c r="{ref}" s="{style_idx}"><v>{val}</v></c>')
            else:
                parts.append(f'<c r="{ref}" t="inlineStr" s="{style_idx}"><is><t>{escape(str(val))}</t></is></c>')
        parts.append("</row>")

    parts.append("</sheetData></worksheet>")
    return "".join(parts)


def generate_pitch_xlsx(
    output_path: Path,
    persona_title: str,
    summary_kpis: Dict[str, object],
    top_channels: Sequence[Dict[str, object]],
    sql_results: Dict[str, object],
    model_metrics: Dict[str, Dict[str, object]],
    video_scores: Sequence[Dict[str, object]],
) -> Path:
    """Create a 6-tab Google Sheets-importable .xlsx workbook with live formulas."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Sheet 1: Executive Summary (with live cross-sheet formulas!)
    ch_end_row = min(len(top_channels), 60) + 1
    cat_stats = list(sql_results.get("category_stats", []))  # type: ignore[arg-type]
    cat_end_row = len(cat_stats) + 1
    s1_rows: List[List[Tuple[CellValue, int]]] = [
        [("Metric", 1), ("Value / Formula", 1), ("Notes", 1)],
        [("Persona Profile", 0), (persona_title, 0), ("Multi-spectrum pitch configuration", 0)],
        [("Data Source", 3), (str(summary_kpis["data_source"]), 3), ("Zero-API open-source schema", 3)],
        [("Total Videos Analyzed", 0), (int(summary_kpis["total_videos"]), 4), ("Loaded into SQLite Star Schema", 0)],
        [("Total Portfolio Views (Live SUM)", 3), (f"=SUM('Top Creator IP'!F2:F{ch_end_row})", 4), ("Dynamic Excel/Sheets formula", 3)],
        [("Avg Creator IP Score (Live AVG)", 0), (f"=ROUND(AVERAGE('Top Creator IP'!N2:N{ch_end_row}),1)", 5), ("Blended NLP+CNN+KNN+DNN score", 0)],
        [("Avg Sponsorship CPM (Live AVG)", 3), (f"=ROUND(AVERAGE('Category Benchmarks'!F2:F{cat_end_row}),2)", 6), ("USD per 1,000 impressions", 3)],
        [("Total Est. Creator Revenue (USD)", 0), (f"=SUM('Top Creator IP'!J2:J{ch_end_row})", 6), ("Indicative sponsorship run-rate", 0)],
        [("Brand-Safe Inventory Share (%)", 3), (float(summary_kpis["brand_safe_pct"]), 5), ("NLP safety >= 82 & non-Caution", 3)],
        [("Active Regions", 0), (int(summary_kpis["region_count"]), 4), ("Cross-market CPM arbitrage", 0)],
        [("Best Portfolio Model", 3), ("Ensemble (DNN+KNN+CNN1D)", 3), ("Check 'Model Benchmarks' tab", 3)],
    ]

    # Sheet 2: Top Creator IP
    s2_rows: List[List[Tuple[CellValue, int]]] = [
        [
            ("Creator IP", 1), ("Category", 1), ("Videos", 1), ("Regions", 1),
            ("Subscribers", 1), ("Total Views", 1), ("Avg Views", 1), ("Engagement %", 1),
            ("Avg CPM ($)", 1), ("Est. Revenue ($)", 1), ("Brand Safety", 1),
            ("CNN Thumb", 1), ("Sentiment", 1), ("IP Score", 1), ("Tier", 1), ("KNN Lookalikes", 1),
        ]
    ]
    for idx, ch in enumerate(top_channels[:60], start=2):
        st = 3 if idx % 2 == 1 else 0
        s2_rows.append([
            (str(ch["channel_title"]), st),
            (str(ch["category_name"]), st),
            (int(ch["video_count"]), 4),
            (int(ch["regions_reached"]), 4),
            (int(ch["subscriber_estimate"]), 4),
            (int(ch["total_views"]), 4),
            (f"=ROUND(F{idx}/C{idx},0)", 4),
            (float(ch["avg_engagement_pct"]), 5),
            (float(ch["avg_cpm_usd"]), 6),
            (float(ch["est_total_revenue_usd"]), 6),
            (float(ch["avg_brand_safety"]), 5),
            (float(ch["avg_cnn_thumbnail"]), 5),
            (float(ch["avg_sentiment"]), 5),
            (float(ch["ip_score"]), 5),
            (str(ch["predicted_tier"]), st),
            (str(ch["lookalike_comps"]), st),
        ])
    # Totals row
    tr = len(s2_rows) + 1
    s2_rows.append([
        ("TOTAL / AVG", 7), ("—", 7),
        (f"=SUM(C2:C{tr-1})", 7), ("—", 7), ("—", 7),
        (f"=SUM(F2:F{tr-1})", 7), (f"=AVERAGE(G2:G{tr-1})", 7),
        (f"=ROUND(AVERAGE(H2:H{tr-1}),2)", 7), (f"=ROUND(AVERAGE(I2:I{tr-1}),2)", 7),
        (f"=SUM(J2:J{tr-1})", 7), (f"=ROUND(AVERAGE(K2:K{tr-1}),1)", 7),
        (f"=ROUND(AVERAGE(L2:L{tr-1}),1)", 7), (f"=ROUND(AVERAGE(M2:M{tr-1}),3)", 7),
        (f"=ROUND(AVERAGE(N2:N{tr-1}),1)", 7), ("—", 7), ("—", 7),
    ])

    # Sheet 3: Category Benchmarks
    s3_rows: List[List[Tuple[CellValue, int]]] = [
        [("Category", 1), ("Videos", 1), ("Total Views", 1), ("View Share %", 1), ("Avg Eng %", 1), ("Avg CPM ($)", 1), ("Est. Revenue ($)", 1), ("Avg IP Score", 1), ("Status", 1)]
    ]
    cat_total_row = len(cat_stats) + 2
    for idx, c in enumerate(cat_stats, start=2):
        st = 3 if idx % 2 == 1 else 0
        s3_rows.append([
            (str(c["category_name"]), st),
            (int(c["video_count"]), 4),
            (int(c["total_views"]), 4),
            (f"=ROUND(C{idx}/SUM($C$2:$C${cat_total_row-1})*100,2)", 5),
            (float(c["avg_engagement_pct"]), 5),
            (float(c["avg_cpm_usd"]), 6),
            (float(c["est_revenue_usd"]), 6),
            (float(c["avg_ip_score"]), 5),
            (f'=IF(H{idx}>=65,"PRIORITY","STANDARD")', st),
        ])

    # Sheet 4: Regional CPM Plan
    reg_stats = list(sql_results.get("region_stats", []))  # type: ignore[arg-type]
    s4_rows: List[List[Tuple[CellValue, int]]] = [
        [("Region", 1), ("Market Name", 1), ("Videos", 1), ("Total Views", 1), ("Avg Eng %", 1), ("Avg CPM ($)", 1), ("Brand Safety", 1), ("Est. Revenue ($)", 1), ("Suggested Budget ($50K)", 1)]
    ]
    reg_end = len(reg_stats) + 1
    for idx, r in enumerate(reg_stats, start=2):
        st = 3 if idx % 2 == 1 else 0
        s4_rows.append([
            (str(r["region_code"]), st),
            (str(r["region_name"]), st),
            (int(r["video_count"]), 4),
            (int(r["total_views"]), 4),
            (float(r["avg_engagement_pct"]), 5),
            (float(r["avg_cpm_usd"]), 6),
            (float(r["avg_brand_safety"]), 5),
            (float(r["est_revenue_usd"]), 6),
            (f"=ROUND(50000*D{idx}/SUM($D$2:$D${reg_end}),2)", 6),
        ])

    # Sheet 5: Model Benchmarks
    s5_rows: List[List[Tuple[CellValue, int]]] = [
        [("Model", 1), ("R2 Score", 1), ("RMSE", 1), ("MAE", 1), ("MAPE %", 1), ("Tier Accuracy", 1), ("Macro F1", 1), ("Architecture / Notes", 1)]
    ]
    for idx, (m_name, mv) in enumerate(model_metrics.items(), start=2):
        st = 3 if idx % 2 == 1 else 0
        s5_rows.append([
            (m_name, st),
            (float(mv.get("r2", 0.0)), 5),
            (float(mv.get("rmse", 0.0)), 5),
            (float(mv.get("mae", 0.0)), 5),
            (float(mv.get("mape", 0.0)), 5),
            (float(mv.get("accuracy", 0.0)), 5),
            (float(mv.get("macro_f1", 0.0)), 5),
            (str(mv.get("architecture", f"Vocab={mv.get('vocab_size', '-')}")), st),
        ])

    # Sheet 6: Scored Videos (top 300 by IP score for fast load)
    top_vids = sorted(video_scores, key=lambda x: float(x["ip_score"]), reverse=True)[:300]
    s6_rows: List[List[Tuple[CellValue, int]]] = [
        [("Video ID", 1), ("Title", 1), ("Channel", 1), ("Category", 1), ("Region", 1), ("Views", 1), ("Pred Views", 1), ("Eng %", 1), ("CPM ($)", 1), ("CNN Thumb", 1), ("Sentiment", 1), ("Safety", 1), ("IP Score", 1), ("Tier", 1)]
    ]
    for idx, v in enumerate(top_vids, start=2):
        st = 3 if idx % 2 == 1 else 0
        s6_rows.append([
            (str(v["video_id"]), st),
            (str(v["title"]), st),
            (str(v["channel_title"]), st),
            (str(v["category_name"]), st),
            (str(v["region"]), st),
            (int(v["views"]), 4),
            (int(v["predicted_views"]), 4),
            (float(v["engagement_rate_pct"]), 5),
            (float(v["predicted_cpm_usd"]), 6),
            (float(v["cnn_thumbnail_score"]), 5),
            (str(v["nlp_sentiment_label"]), st),
            (float(v["brand_safety_score"]), 5),
            (float(v["ip_score"]), 5),
            (str(v["predicted_tier"]), st),
        ])

    sheets = [
        ("Executive Summary", s1_rows, [32, 28, 36], "YouTube IP Intelligence — Executive Pitch Summary"),
        ("Top Creator IP", s2_rows, [22, 22, 9, 9, 14, 15, 13, 13, 12, 16, 12, 11, 11, 10, 13, 34], None),
        ("Category Benchmarks", s3_rows, [24, 10, 15, 13, 12, 13, 16, 13, 14], None),
        ("Regional CPM Plan", s4_rows, [9, 18, 10, 15, 12, 13, 13, 16, 22], None),
        ("Model Benchmarks", s5_rows, [28, 12, 12, 12, 12, 14, 12, 46], None),
        ("Scored Videos", s6_rows, [14, 42, 22, 20, 9, 14, 14, 10, 12, 11, 11, 10, 10, 13], None),
    ]

    workbook_xml_parts = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>',
    ]
    wb_rels_parts = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
        '<Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>',
    ]
    ct_overrides = [
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>',
    ]

    sheet_xmls: List[tuple[str, str]] = []
    for i, (name, rows, widths, banner) in enumerate(sheets, start=1):
        workbook_xml_parts.append(f'<sheet name="{escape(name)}" sheetId="{i}" r:id="rId{i}"/>')
        wb_rels_parts.append(
            f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>'
        )
        ct_overrides.append(
            f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        )
        sheet_xmls.append((f"xl/worksheets/sheet{i}.xml", _build_sheet_xml(rows, widths, title_banner=banner)))

    workbook_xml_parts.append("</sheets></workbook>")
    wb_rels_parts.append("</Relationships>")

    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        "</Relationships>"
    )
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        + "".join(ct_overrides)
        + "</Types>"
    )

    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("xl/workbook.xml", "".join(workbook_xml_parts))
        zf.writestr("xl/_rels/workbook.xml.rels", "".join(wb_rels_parts))
        zf.writestr("xl/styles.xml", _build_styles_xml())
        for path_in_zip, content in sheet_xmls:
            zf.writestr(path_in_zip, content)

    return output_path
