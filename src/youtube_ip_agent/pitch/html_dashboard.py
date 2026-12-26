"""Antigravity-inspired, animated, zero-dependency interactive HTML Executive Dashboard & Quick Studio.

100% offline, single-file output (zero CDN, zero API keys). Features:
- Deep cosmic glassmorphic design with drifting aurora mesh & subtle antigravity particle canvas
- Mouse-tracking spotlight hover cards, gliding pill navigation, staggered entrance animations
- Animated KPI count-ups, SVG radial gauges, draw-in line charts with hover tooltips, animated bars
- Everyday Quick Studio: live typing title/hook/safety analyzer, preset idea chips, sponsor rate
  sliders with FX conversion, one-click pitch email copy/download, and private drag-and-drop CSV tool
"""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Dict, Sequence

from youtube_ip_agent.config import PERSONA_PROFILES


def generate_html_dashboard(
    output_path: Path,
    persona_key: str,
    narrative: Dict[str, str],
    summary_kpis: Dict[str, object],
    top_channels: Sequence[Dict[str, object]],
    sql_results: Dict[str, object],
    model_metrics: Dict[str, Dict[str, object]],
    topic_summary: Sequence[Dict[str, object]],
    video_scores: Sequence[Dict[str, object]],
    hadoop_manifest: Dict[str, object],
    bq_report: Dict[str, object],
) -> Path:
    """Emit a single-file, ultra-modern, animated offline HTML dashboard & everyday studio."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    persona = PERSONA_PROFILES.get(persona_key, PERSONA_PROFILES["agency"])

    payload = {
        "kpis": summary_kpis,
        "persona": {"key": persona.key, "title": persona.title, "audience": persona.audience, "goal": persona.primary_goal},
        "all_personas": [
            {"key": p.key, "title": p.title, "audience": p.audience, "goal": p.primary_goal, "focus": p.pitch_focus}
            for p in PERSONA_PROFILES.values()
        ],
        "narrative": narrative,
        "channels": list(top_channels),
        "categories": list(sql_results.get("category_stats", [])),  # type: ignore[arg-type]
        "regions": list(sql_results.get("region_stats", [])),  # type: ignore[arg-type]
        "publish_window": list(sql_results.get("publish_window", [])),  # type: ignore[arg-type]
        "thumbnails": list(sql_results.get("thumbnail_stats", [])),  # type: ignore[arg-type]
        "models": [
            {
                "name": k,
                "r2": float(v.get("r2", 0.0)),
                "rmse": float(v.get("rmse", 0.0)),
                "mae": float(v.get("mae", 0.0)),
                "accuracy": float(v.get("accuracy", 0.0)),
                "macro_f1": float(v.get("macro_f1", 0.0)),
                "loss_history": list(v.get("loss_history", [])),  # type: ignore[arg-type]
            }
            for k, v in model_metrics.items()
        ],
        "topics": list(topic_summary),
        "videos": sorted(video_scores, key=lambda r: float(r["ip_score"]), reverse=True)[:220],
        "hadoop": {
            "parity": hadoop_manifest.get("sql_mapreduce_parity"),
            "mr_views": hadoop_manifest.get("mr_total_views"),
            "jobs": hadoop_manifest.get("jobs_executed", []),
            "top_tags": hadoop_manifest.get("top_tags", [])[:12],
        },
        "bigquery": bq_report,
    }
    data_json = json.dumps(payload).replace("</", "<\\/")

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>YouTube IP Intelligence &amp; Pitch Automation Agent</title>
<style>
  :root {{
    --bg: #05070e;
    --bg-2: #0a0f1d;
    --glass: rgba(15, 23, 42, 0.56);
    --glass-strong: rgba(15, 23, 42, 0.78);
    --border: rgba(148, 163, 184, 0.16);
    --border-bright: rgba(56, 189, 248, 0.42);
    --text: #f1f5f9;
    --text-dim: #94a3b8;
    --text-faint: #64748b;
    --cyan: #38bdf8;
    --blue: #60a5fa;
    --violet: #a78bfa;
    --emerald: #34d399;
    --amber: #fbbf24;
    --rose: #fb7185;
    --radius: 20px;
    --radius-sm: 12px;
    --ease: cubic-bezier(0.22, 1, 0.36, 1);
  }}

  * {{ box-sizing: border-box; }}
  html {{ scroll-behavior: smooth; }}
  body {{
    margin: 0;
    min-height: 100vh;
    font-family: ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Roboto, Inter, sans-serif;
    background: var(--bg);
    color: var(--text);
    overflow-x: hidden;
    -webkit-font-smoothing: antialiased;
  }}

  /* Cosmic Aurora & Particle Backdrop */
  .aurora-wrap {{
    position: fixed; inset: 0; z-index: -2; overflow: hidden; pointer-events: none;
    background:
      radial-gradient(circle at 12% 18%, rgba(56, 189, 248, 0.14), transparent 38%),
      radial-gradient(circle at 86% 14%, rgba(167, 139, 250, 0.14), transparent 42%),
      radial-gradient(circle at 52% 88%, rgba(52, 211, 153, 0.10), transparent 45%),
      linear-gradient(180deg, #05070e 0%, #070b16 50%, #04060c 100%);
  }}
  .orb {{
    position: absolute; border-radius: 50%; filter: blur(90px); opacity: 0.45;
    animation: drift 22s var(--ease) infinite alternate;
  }}
  .orb-1 {{ width: 520px; height: 520px; background: rgba(56,189,248,0.28); top: -140px; left: -120px; }}
  .orb-2 {{ width: 480px; height: 480px; background: rgba(139,92,246,0.26); top: 8%; right: -140px; animation-duration: 28s; animation-delay: -6s; }}
  .orb-3 {{ width: 420px; height: 420px; background: rgba(16,185,129,0.20); bottom: -120px; left: 32%; animation-duration: 25s; animation-delay: -11s; }}
  .grid-overlay {{
    position: fixed; inset: 0; z-index: -1; pointer-events: none;
    background-image:
      linear-gradient(rgba(148,163,184,0.045) 1px, transparent 1px),
      linear-gradient(90deg, rgba(148,163,184,0.045) 1px, transparent 1px);
    background-size: 56px 56px;
    mask-image: radial-gradient(ellipse 80% 70% at 50% 25%, #000 30%, transparent 100%);
  }}
  #starfield {{ position: fixed; inset: 0; z-index: -1; pointer-events: none; opacity: 0.65; }}

  @keyframes drift {{
    0% {{ transform: translate3d(0, 0, 0) scale(1); }}
    50% {{ transform: translate3d(60px, 40px, 0) scale(1.08); }}
    100% {{ transform: translate3d(-40px, 75px, 0) scale(0.95); }}
  }}
  @keyframes fadeUp {{
    from {{ opacity: 0; transform: translateY(18px); }}
    to {{ opacity: 1; transform: translateY(0); }}
  }}
  @keyframes pulseDot {{
    0%, 100% {{ transform: scale(1); box-shadow: 0 0 0 0 rgba(52,211,153,0.65); }}
    50% {{ transform: scale(1.08); box-shadow: 0 0 0 8px rgba(52,211,153,0); }}
  }}
  @keyframes shimmer {{
    0% {{ background-position: -200% 0; }}
    100% {{ background-position: 200% 0; }}
  }}
  @keyframes floatSlow {{
    0%, 100% {{ transform: translateY(0); }}
    50% {{ transform: translateY(-6px); }}
  }}

  /* Sticky Minimal Glass Top Bar */
  .topbar {{
    position: sticky; top: 0; z-index: 40;
    backdrop-filter: blur(22px); -webkit-backdrop-filter: blur(22px);
    background: rgba(5, 7, 14, 0.72);
    border-bottom: 1px solid rgba(148, 163, 184, 0.12);
    padding: 12px 28px;
    display: flex; align-items: center; justify-content: space-between; gap: 16px;
  }}
  .brand {{ display: flex; align-items: center; gap: 12px; font-weight: 700; letter-spacing: -0.02em; }}
  .logo-mark {{
    width: 34px; height: 34px; border-radius: 10px;
    background: linear-gradient(135deg, #38bdf8, #818cf8 55%, #a78bfa);
    display: grid; place-items: center;
    box-shadow: 0 0 24px rgba(56,189,248,0.45);
    animation: floatSlow 6s ease-in-out infinite;
  }}
  .status-pill {{
    display: inline-flex; align-items: center; gap: 8px;
    padding: 5px 12px; border-radius: 999px;
    background: rgba(52,211,153,0.10); border: 1px solid rgba(52,211,153,0.28);
    color: #a7f3d0; font-size: 0.74rem; font-weight: 600;
  }}
  .dot-live {{ width: 7px; height: 7px; border-radius: 50%; background: var(--emerald); animation: pulseDot 2.2s infinite; }}

  .container {{ max-width: 1380px; margin: 0 auto; padding: 30px 26px 64px; }}

  /* Hero */
  .hero {{
    text-align: center; padding: 28px 16px 26px; margin-bottom: 22px;
    animation: fadeUp 0.8s var(--ease) both;
  }}
  .hero-kicker {{
    display: inline-flex; align-items: center; gap: 8px;
    padding: 6px 14px; border-radius: 999px;
    background: rgba(56,189,248,0.08); border: 1px solid rgba(56,189,248,0.28);
    color: #7dd3fc; font-size: 0.76rem; font-weight: 600; letter-spacing: 0.04em; text-transform: uppercase;
    margin-bottom: 18px;
  }}
  .hero h1 {{
    margin: 0 auto 14px; max-width: 860px;
    font-size: clamp(2.1rem, 4.6vw, 3.65rem); line-height: 1.07; letter-spacing: -0.04em; font-weight: 800;
    background: linear-gradient(125deg, #ffffff 10%, #bae6fd 42%, #c4b5fd 72%, #6ee7b7 100%);
    background-size: 200% auto;
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    animation: shimmer 9s linear infinite;
  }}
  .hero p {{
    margin: 0 auto 22px; max-width: 680px;
    color: var(--text-dim); font-size: 1.04rem; line-height: 1.6;
  }}
  .chip-row {{ display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; }}
  .tech-chip {{
    font-size: 0.72rem; font-weight: 600; letter-spacing: 0.04em;
    padding: 5px 11px; border-radius: 999px;
    background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.10); color: #cbd5e1;
    transition: transform 0.25s var(--ease), border-color 0.25s;
  }}
  .tech-chip:hover {{ transform: translateY(-2px); border-color: var(--cyan); color: #fff; }}

  /* Glass Spotlight Cards */
  .glass {{
    position: relative; overflow: hidden;
    background: var(--glass);
    backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 22px;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.35);
    transition: transform 0.32s var(--ease), border-color 0.32s var(--ease), box-shadow 0.32s var(--ease);
  }}
  .glass::before {{
    content: ""; position: absolute; inset: 0; pointer-events: none; opacity: 0;
    transition: opacity 0.35s var(--ease);
    background: radial-gradient(360px circle at var(--mx, 50%) var(--my, 50%), rgba(56,189,248,0.13), transparent 45%);
  }}
  .glass:hover {{ border-color: rgba(125,211,252,0.34); box-shadow: 0 26px 70px rgba(2,6,23,0.55); }}
  .glass:hover::before {{ opacity: 1; }}
  .glass h3 {{
    margin: 0 0 14px; font-size: 0.98rem; font-weight: 700; letter-spacing: -0.01em;
    display: flex; align-items: center; justify-content: space-between; gap: 10px; color: #f8fafc;
  }}
  .sub-tag {{ font-size: 0.7rem; font-weight: 600; color: var(--cyan); background: rgba(56,189,248,0.10); border: 1px solid rgba(56,189,248,0.22); padding: 3px 9px; border-radius: 999px; }}

  /* Filter Toolbar */
  .toolbar {{
    display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between;
    padding: 12px 16px; margin-bottom: 20px; border-radius: 16px;
    background: rgba(15,23,42,0.55); border: 1px solid var(--border);
    backdrop-filter: blur(18px);
    animation: fadeUp 0.8s var(--ease) 0.08s both;
  }}
  .toolbar-group {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}

  select, input[type="text"], input[type="number"], textarea {{
    background: rgba(7, 11, 22, 0.78); color: var(--text);
    border: 1px solid rgba(148,163,184,0.20); border-radius: 11px;
    padding: 9px 13px; font-size: 0.86rem; font-family: inherit;
    outline: none; transition: border-color 0.25s, box-shadow 0.25s, background 0.25s;
  }}
  select:focus, input:focus, textarea:focus {{
    border-color: var(--cyan);
    box-shadow: 0 0 0 3px rgba(56,189,248,0.18);
    background: rgba(10,16,32,0.95);
  }}
  input[type="range"] {{ accent-color: var(--cyan); cursor: pointer; width: 100%; }}

  .btn {{
    display: inline-flex; align-items: center; justify-content: center; gap: 7px;
    cursor: pointer; border: none; border-radius: 11px; padding: 9px 15px;
    font-size: 0.84rem; font-weight: 700; font-family: inherit;
    color: #030712;
    background: linear-gradient(135deg, #38bdf8, #818cf8);
    box-shadow: 0 8px 24px rgba(56,189,248,0.28);
    transition: transform 0.22s var(--ease), box-shadow 0.22s var(--ease), filter 0.22s;
  }}
  .btn:hover {{ transform: translateY(-2px); filter: brightness(1.08); box-shadow: 0 12px 30px rgba(56,189,248,0.40); }}
  .btn:active {{ transform: translateY(0); }}
  .btn.ghost {{
    background: rgba(255,255,255,0.05); color: var(--text);
    border: 1px solid var(--border); box-shadow: none;
  }}
  .btn.ghost:hover {{ border-color: var(--cyan); background: rgba(56,189,248,0.10); box-shadow: none; }}

  /* KPI Grid */
  .kpis {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    gap: 14px; margin-bottom: 24px;
    animation: fadeUp 0.85s var(--ease) 0.14s both;
  }}
  .kpi {{
    padding: 18px 20px; border-radius: 18px;
    background: linear-gradient(160deg, rgba(15,23,42,0.72), rgba(10,15,29,0.52));
    border: 1px solid var(--border);
    position: relative; overflow: hidden;
    transition: transform 0.3s var(--ease), border-color 0.3s var(--ease);
  }}
  .kpi:hover {{ transform: translateY(-4px); border-color: var(--accent, var(--cyan)); }}
  .kpi::after {{
    content: ""; position: absolute; left: 0; top: 0; width: 100%; height: 2px;
    background: linear-gradient(90deg, transparent, var(--accent, var(--cyan)), transparent);
  }}
  .kpi-label {{ color: var(--text-dim); font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.08em; font-weight: 700; }}
  .kpi-val {{ font-size: 1.95rem; font-weight: 800; letter-spacing: -0.03em; margin: 8px 0 4px; font-variant-numeric: tabular-nums; }}
  .kpi-sub {{ font-size: 0.78rem; color: var(--text-faint); }}

  /* Gliding Pill Navigation */
  .nav-shell {{
    display: flex; justify-content: center; margin-bottom: 24px;
    animation: fadeUp 0.85s var(--ease) 0.18s both;
  }}
  .tabs {{
    position: relative; display: inline-flex; flex-wrap: wrap; gap: 4px;
    padding: 5px; border-radius: 16px;
    background: rgba(15,23,42,0.68); border: 1px solid var(--border);
    backdrop-filter: blur(20px);
  }}
  .tab-indicator {{
    position: absolute; top: 5px; left: 5px; height: calc(100% - 10px);
    border-radius: 12px;
    background: linear-gradient(135deg, rgba(56,189,248,0.22), rgba(167,139,250,0.22));
    border: 1px solid rgba(125,211,252,0.40);
    box-shadow: 0 0 24px rgba(56,189,248,0.20);
    transition: transform 0.36s var(--ease), width 0.36s var(--ease);
    pointer-events: none; z-index: 0;
  }}
  .tab {{
    position: relative; z-index: 1;
    padding: 10px 16px; border-radius: 12px;
    color: var(--text-dim); font-size: 0.84rem; font-weight: 600;
    cursor: pointer; user-select: none;
    transition: color 0.25s var(--ease);
  }}
  .tab:hover {{ color: #fff; }}
  .tab.active {{ color: #ffffff; }}

  .panel {{ display: none; }}
  .panel.active {{ display: block; animation: fadeUp 0.48s var(--ease) both; }}

  .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(460px, 1fr)); gap: 18px; margin-bottom: 18px; }}
  .grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }}
  @media (max-width: 960px) {{ .grid-2 {{ grid-template-columns: 1fr; }} .grid-3 {{ grid-template-columns: 1fr; }} }}

  /* Quick Studio Preset Chips */
  .preset-row {{ display: flex; flex-wrap: wrap; gap: 7px; margin-bottom: 12px; }}
  .preset {{
    padding: 5px 11px; border-radius: 999px; font-size: 0.74rem; font-weight: 600;
    cursor: pointer; color: #bae6fd;
    background: rgba(56,189,248,0.08); border: 1px solid rgba(56,189,248,0.22);
    transition: all 0.22s var(--ease);
  }}
  .preset:hover {{ background: rgba(56,189,248,0.20); transform: translateY(-1px); color: #fff; }}

  /* SVG Radial Gauges */
  .gauge-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin: 14px 0; }}
  @media (max-width: 640px) {{ .gauge-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
  .gauge-card {{
    background: rgba(5, 7, 14, 0.58); border: 1px solid rgba(148,163,184,0.12);
    border-radius: 14px; padding: 12px 8px; text-align: center;
  }}
  .gauge-svg {{ width: 74px; height: 74px; transform: rotate(-90deg); }}
  .gauge-bg {{ fill: none; stroke: rgba(148,163,184,0.14); stroke-width: 7; }}
  .gauge-fg {{ fill: none; stroke-width: 7; stroke-linecap: round; transition: stroke-dashoffset 0.75s var(--ease); }}
  .gauge-num {{ font-size: 1.18rem; font-weight: 800; margin-top: -50px; margin-bottom: 26px; font-variant-numeric: tabular-nums; }}
  .gauge-lbl {{ font-size: 0.69rem; color: var(--text-dim); text-transform: uppercase; letter-spacing: 0.06em; font-weight: 700; }}

  /* Rate Range Meter */
  .range-track {{
    height: 10px; border-radius: 999px; position: relative; margin: 14px 0 8px;
    background: linear-gradient(90deg, rgba(148,163,184,0.3), rgba(56,189,248,0.85), rgba(52,211,153,0.95), rgba(167,139,250,0.95));
  }}
  .range-pin {{
    position: absolute; top: -5px; left: 52%; width: 20px; height: 20px; border-radius: 50%;
    background: #fff; border: 3px solid #05070e; box-shadow: 0 0 18px rgba(56,189,248,0.9);
    transform: translateX(-50%); transition: left 0.4s var(--ease);
  }}

  /* Animated Bars */
  .bar-row {{ display: flex; align-items: center; gap: 12px; margin-bottom: 11px; font-size: 0.82rem; }}
  .bar-label {{ width: 158px; color: #cbd5e1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .bar-track {{ flex: 1; background: rgba(5,7,14,0.65); border: 1px solid rgba(148,163,184,0.08); border-radius: 999px; height: 14px; overflow: hidden; }}
  .bar-fill {{
    height: 100%; border-radius: 999px; width: 0%;
    background: linear-gradient(90deg, #38bdf8, #818cf8, #a78bfa);
    box-shadow: 0 0 14px rgba(56,189,248,0.35);
    transition: width 0.85s var(--ease);
  }}
  .bar-val {{ width: 78px; text-align: right; font-variant-numeric: tabular-nums; font-weight: 700; color: #e2e8f0; }}

  /* Dropzone */
  .dropzone {{
    border: 1.5px dashed rgba(56,189,248,0.38); border-radius: 16px;
    padding: 24px; text-align: center; cursor: pointer;
    background: rgba(56,189,248,0.04);
    transition: all 0.25s var(--ease);
  }}
  .dropzone:hover, .dropzone.drag {{
    border-color: var(--cyan); background: rgba(56,189,248,0.12); transform: scale(1.005);
  }}

  /* Tables */
  .scroll {{ max-height: 440px; overflow: auto; border: 1px solid rgba(148,163,184,0.12); border-radius: 14px; background: rgba(5,7,14,0.45); }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.82rem; }}
  th, td {{ padding: 11px 12px; border-bottom: 1px solid rgba(148,163,184,0.09); text-align: left; }}
  th {{
    color: #7dd3fc; background: rgba(7,11,22,0.92); backdrop-filter: blur(8px);
    position: sticky; top: 0; font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.06em;
    cursor: pointer; user-select: none;
  }}
  th:hover {{ color: #fff; }}
  tbody tr {{ transition: background 0.18s; }}
  tbody tr:hover td {{ background: rgba(56,189,248,0.06); }}

  .pill {{ padding: 3px 9px; border-radius: 999px; font-size: 0.71rem; font-weight: 700; display: inline-block; }}
  .pill.Positive {{ background: rgba(52,211,153,0.16); color: #6ee7b7; border: 1px solid rgba(52,211,153,0.3); }}
  .pill.Neutral {{ background: rgba(148,163,184,0.16); color: #cbd5e1; border: 1px solid rgba(148,163,184,0.28); }}
  .pill.Caution {{ background: rgba(251,113,133,0.16); color: #fda4af; border: 1px solid rgba(251,113,133,0.3); }}

  /* Email Pre */
  .email-box {{
    white-space: pre-wrap; background: rgba(5,7,14,0.72);
    border: 1px solid rgba(148,163,184,0.14); border-radius: 14px;
    padding: 15px; font-size: 0.82rem; line-height: 1.55; color: #e2e8f0;
    min-height: 215px; margin: 0 0 12px; font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  }}

  /* SVG Curve draw animation */
  .draw-line {{ transition: stroke-dashoffset 1.2s var(--ease); }}

  /* Toast */
  #toast {{
    position: fixed; bottom: 26px; right: 26px; z-index: 99;
    padding: 11px 18px; border-radius: 12px; font-size: 0.84rem; font-weight: 600;
    background: rgba(15,23,42,0.92); border: 1px solid rgba(52,211,153,0.45); color: #a7f3d0;
    box-shadow: 0 16px 40px rgba(0,0,0,0.45); backdrop-filter: blur(14px);
    opacity: 0; transform: translateY(16px); pointer-events: none;
    transition: all 0.3s var(--ease);
  }}
  #toast.show {{ opacity: 1; transform: translateY(0); }}

  .footer {{
    text-align: center; color: var(--text-faint); font-size: 0.78rem;
    margin-top: 40px; padding-top: 20px; border-top: 1px solid rgba(148,163,184,0.10);
  }}

  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ animation: none !important; transition: none !important; }}
  }}
  @media print {{
    .aurora-wrap, .grid-overlay, #starfield, .topbar, .toolbar, .nav-shell, .btn, .dropzone, #toast {{ display: none !important; }}
    body {{ background: #fff; color: #0f172a; }}
    .glass, .kpi {{ background: #fff; color: #0f172a; border: 1px solid #cbd5e1; box-shadow: none; }}
    .panel {{ display: block !important; margin-bottom: 20px; }}
  }}
</style>
</head>
<body>

<div class="aurora-wrap"><div class="orb orb-1"></div><div class="orb orb-2"></div><div class="orb orb-3"></div></div>
<div class="grid-overlay"></div>
<canvas id="starfield"></canvas>

<header class="topbar">
  <div class="brand">
    <div class="logo-mark" aria-hidden="true">
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#030712" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">
        <polygon points="5 3 19 12 5 21 5 3"></polygon>
      </svg>
    </div>
    <span>YouTube IP Intelligence</span>
  </div>
  <div style="display:flex;align-items:center;gap:10px;">
    <span class="status-pill"><span class="dot-live"></span>Zero-API • 100% Local</span>
    <button class="btn ghost" onclick="window.print()" style="padding:6px 12px;font-size:0.78rem;">Print View</button>
  </div>
</header>

<main class="container">
  <section class="hero">
    <div class="hero-kicker">YouTube IP Intelligence &amp; Pitch Automation Agent</div>
    <h1>Automated Analytics &amp; Client Pitch Packs in Seconds.</h1>
    <p>Eliminate manual spreadsheets and slide prep. Turn YouTube analytics into formatted Google Docs, Sheets, and Slides — plus instant title scoring, sponsor rate cards, and outreach emails for any creator or brand.</p>
    <div class="chip-row">
      <span class="tech-chip">Auto Docs Briefs</span>
      <span class="tech-chip">Live Sheets Media Plans</span>
      <span class="tech-chip">10-Slide Pitch Decks</span>
      <span class="tech-chip">Instant Title &amp; Safety Check</span>
      <span class="tech-chip">Sponsor Rate Calculator</span>
      <span class="tech-chip">Brand-Safe Creator Discovery</span>
    </div>
  </section>

  <div class="toolbar">
    <div class="toolbar-group">
      <select id="personaSel" title="Choose stakeholder persona"></select>
      <select id="catSel" title="Filter category"><option value="">All Categories</option></select>
      <select id="regSel" title="Filter region"><option value="">All Regions</option></select>
      <input id="searchBox" type="text" placeholder="Search creators or videos..." style="min-width:210px;" />
    </div>
    <div class="toolbar-group">
      <button class="btn" onclick="exportCSV()">Export Filtered CSV</button>
    </div>
  </div>

  <section class="kpis" id="kpiGrid"></section>

  <div class="nav-shell">
    <nav class="tabs" id="tabBar">
      <div class="tab-indicator" id="tabIndicator"></div>
      <div class="tab active" data-tab="studio">⚡ Pitch Studio</div>
      <div class="tab" data-tab="overview">Overview</div>
      <div class="tab" data-tab="creators">Creator Comps</div>
      <div class="tab" data-tab="timing">Posting &amp; Trends</div>
      <div class="tab" data-tab="videos">Video Explorer</div>
    </nav>
  </div>

  <!-- TAB 1: EVERYDAY QUICK STUDIO -->
  <section class="panel active" id="panel-studio">
    <div class="grid-2">
      <div class="glass">
        <h3>Title, Hook &amp; Brand-Safety Studio <span class="sub-tag">Live Typing</span></h3>
        <div class="preset-row">
          <span class="preset" onclick="applyPreset('student')">Student AI Guide</span>
          <span class="preset" onclick="applyPreset('tech')">Tech Review</span>
          <span class="preset" onclick="applyPreset('travel')">Travel Vlog</span>
          <span class="preset" onclick="applyPreset('brand')">Brand Launch</span>
          <span class="preset" onclick="applyPreset('risk')">Risk Check Demo</span>
        </div>
        <div style="display:grid;gap:10px;">
          <input id="stTitle" type="text" value="Top 5 Free AI Tools for Students in 2026 — Full Guide" placeholder="Type your YouTube video title or idea..." />
          <textarea id="stDesc" rows="3" placeholder="Brief video outline or talking points...">Practical step-by-step tutorial with verified benchmarks and helpful free templates loved by viewers.</textarea>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
            <select id="stCat">
              <option>Science &amp; Technology</option><option selected>Education</option><option>Gaming</option>
              <option>Entertainment</option><option>Howto &amp; Style</option><option>Comedy</option>
              <option>Music</option><option>Sports</option><option>Travel &amp; Events</option>
              <option>Autos &amp; Vehicles</option><option>News &amp; Politics</option><option>People &amp; Blogs</option>
            </select>
            <select id="stReg">
              <option value="US">US — United States (USD)</option><option value="IN" selected>IN — India (INR)</option>
              <option value="GB">GB — United Kingdom (GBP)</option><option value="CA">CA — Canada (CAD)</option>
              <option value="DE">DE — Germany (EUR)</option><option value="FR">FR — France (EUR)</option>
              <option value="JP">JP — Japan (JPY)</option><option value="KR">KR — South Korea (KRW)</option>
              <option value="BR">BR — Brazil (BRL)</option><option value="MX">MX — Mexico (MXN)</option>
            </select>
          </div>
          <div class="grid-3">
            <input id="stSubs" type="number" value="50000" min="100" title="Subscribers" placeholder="Subscribers" />
            <input id="stChannel" type="text" value="StudySpark" placeholder="Your channel" />
            <input id="stBrand" type="text" value="Brand Partner" placeholder="Target brand" />
          </div>
          <select id="stThumb">
            <option value="face_reaction_bright">Thumbnail: Face Reaction (Bright)</option>
            <option value="bold_contrast_tech" selected>Thumbnail: Bold Contrast Tech</option>
            <option value="neon_gaming">Thumbnail: Neon Gaming</option>
            <option value="cinematic_dark">Thumbnail: Cinematic Dark</option>
            <option value="diagram_overlay">Thumbnail: Diagram / Chart Overlay</option>
            <option value="clean_editorial">Thumbnail: Clean Editorial</option>
            <option value="minimal_product">Thumbnail: Minimal Product</option>
          </select>
        </div>
        <div id="studioResult"></div>
      </div>

      <div class="glass">
        <h3>Outreach Pitch Email <span class="sub-tag">1-Click Copy</span></h3>
        <pre id="pitchEmailOut" class="email-box"></pre>
        <div style="display:flex;gap:8px;margin-bottom:22px;flex-wrap:wrap;">
          <button class="btn" onclick="copyPitchEmail()">Copy Pitch Email</button>
          <button class="btn ghost" onclick="downloadPitchEmail()">Download .txt</button>
        </div>

        <h3 style="margin-top:4px;">Interactive Sponsor Rate Calculator <span class="sub-tag">Local FX</span></h3>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:10px;">
          <div>
            <div style="display:flex;justify-content:space-between;font-size:0.75rem;color:var(--text-dim);margin-bottom:4px;">
              <span>Expected Views</span><strong id="rcViewsLbl" style="color:#fff;">75,000</strong>
            </div>
            <input id="rcViews" type="range" min="1000" max="500000" step="1000" value="75000" />
          </div>
          <div>
            <div style="display:flex;justify-content:space-between;font-size:0.75rem;color:var(--text-dim);margin-bottom:4px;">
              <span>Engagement %</span><strong id="rcEngLbl" style="color:#fff;">5.2%</strong>
            </div>
            <input id="rcEng" type="range" min="1" max="15" step="0.1" value="5.2" />
          </div>
        </div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:12px;">
          <select id="rcDeal">
            <option value="midroll_60s">60s Mid-Roll (1.0x)</option>
            <option value="mention_15s">15s Mention (0.65x)</option>
            <option value="dedicated_video">Dedicated Video (2.35x)</option>
            <option value="shorts_integration">Shorts Integration (0.50x)</option>
            <option value="series_bundle_3x">3-Video Bundle (2.60x)</option>
          </select>
          <select id="rcRights">
            <option value="organic_only">Organic Only (1.0x)</option>
            <option value="whitelisting_30d">Whitelisting 30d (1.25x)</option>
            <option value="paid_ads_90d">Paid Ads 90d (1.60x)</option>
            <option value="full_exclusivity_6m">Exclusivity 6m (2.0x)</option>
          </select>
        </div>
        <div id="rcOutput"></div>
      </div>
    </div>

    <div class="grid-2">
      <div class="glass">
        <h3>Generate Pitch Pack On Demand <span class="sub-tag">2 Data Sources</span></h3>
        <p style="margin:-4px 0 12px;color:var(--text-dim);font-size:0.83rem;">Choose <strong>Local CSV / Dummy Data</strong> (offline) or <strong>YouTube Data API v3</strong> (live), and check only the files you want created.</p>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:10px;">
          <select id="genSource" onchange="toggleApiField()">
            <option value="dummy">Local Dummy CSV (500 rows, offline)</option>
            <option value="csv">Local Full CSV (3,000 rows, offline)</option>
            <option value="youtube-api">Live YouTube Data API v3</option>
          </select>
          <select id="genRegion">
            <option value="US">Region: US</option><option value="IN">Region: IN</option>
            <option value="GB">Region: GB</option><option value="CA">Region: CA</option>
            <option value="DE">Region: DE</option><option value="JP">Region: JP</option>
          </select>
        </div>
        <input id="genApiKey" type="text" placeholder="Paste YouTube API v3 key (never stored, optional)" style="width:100%;margin-bottom:10px;display:none;" />
        <div style="display:flex;flex-wrap:wrap;gap:12px;margin-bottom:12px;font-size:0.83rem;color:#cbd5e1;">
          <label style="display:flex;align-items:center;gap:5px;cursor:pointer;"><input type="checkbox" id="outDocs" checked /> Docs (.docx)</label>
          <label style="display:flex;align-items:center;gap:5px;cursor:pointer;"><input type="checkbox" id="outSheets" checked /> Sheets (.xlsx)</label>
          <label style="display:flex;align-items:center;gap:5px;cursor:pointer;"><input type="checkbox" id="outSlides" checked /> Slides (.pptx)</label>
          <label style="display:flex;align-items:center;gap:5px;cursor:pointer;"><input type="checkbox" id="outHtml" /> Refresh Dashboard</label>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <button class="btn" onclick="triggerGenerate()">Generate Selected Files</button>
          <button class="btn ghost" onclick="copyGenCmd()">Copy CLI Command</button>
        </div>
        <pre id="genCmdPreview" class="email-box" style="min-height:60px;margin-top:12px;font-size:0.76rem;padding:10px 12px;"></pre>
        <div id="genDownloads" style="display:flex;flex-wrap:wrap;gap:8px;margin-top:8px;"></div>
      </div>

      <div class="glass">
        <h3>Private Local CSV Analyzer <span class="sub-tag">Zero Upload</span></h3>
        <div class="dropzone" id="dropzone" onclick="document.getElementById('csvDropInput').click()">
          <div style="font-size:0.98rem;font-weight:700;margin-bottom:4px;">Drop any YouTube Studio, Kaggle, or Dummy CSV here</div>
          <div style="color:var(--text-dim);font-size:0.81rem;">Click to browse — 100% processed inside your browser, never leaves your device.</div>
          <input id="csvDropInput" type="file" accept=".csv" style="display:none;" />
        </div>
        <div id="csvLocalOut" style="margin-top:14px;"></div>
      </div>
    </div>
  </section>

  <!-- TAB 2: OVERVIEW -->
  <section class="panel" id="panel-overview">
    <div class="glass" style="margin-bottom:18px;">
      <h3>{html.escape(narrative['headline'])} <span class="sub-tag" id="personaTag">{html.escape(persona.title)}</span></h3>
      <p style="margin:0 0 10px;line-height:1.65;color:#cbd5e1;" id="personaBanner"></p>
      <p style="margin:0 0 10px;line-height:1.65;color:#e2e8f0;">{html.escape(narrative['exec_summary'])}</p>
      <p style="margin:0;line-height:1.65;color:#94a3b8;">{html.escape(narrative['opportunity_thesis'])}</p>
    </div>
    <div class="grid-2">
      <div class="glass"><h3>Top Categories by Cumulative Views</h3><div id="catBars"></div></div>
      <div class="glass"><h3>Regional CPM Arbitrage (USD)</h3><div id="regBars"></div></div>
    </div>
    <div class="grid-2">
      <div class="glass"><h3>Thumbnail Visual Performance</h3><div id="thumbBars"></div></div>
      <div class="glass"><h3>Top Audience Content Themes</h3><div id="topicTableWrap"></div></div>
    </div>
  </section>

  <!-- TAB 3: CREATORS -->
  <section class="panel" id="panel-creators">
    <div class="glass">
      <h3>Creator IP Leaderboard &amp; Similar Creator Comps <span class="sub-tag">Click headers to sort</span></h3>
      <div class="scroll"><table id="creatorTable"></table></div>
    </div>
  </section>

  <!-- TAB 4: POSTING & TIMING -->
  <section class="panel" id="panel-timing">
    <div class="glass" style="margin-bottom:18px;">
      <h3>Best Time to Publish (UTC Average Views) <span class="sub-tag">Hover for details</span></h3>
      <p style="margin:-6px 0 12px;color:var(--text-dim);font-size:0.84rem;">Peak audience discovery consistently lands between 13:00 and 19:00 UTC. Use the Pitch Studio tab to convert this automatically into your local timezone.</p>
      <svg id="pwSvg" viewBox="0 0 920 245" style="width:100%;height:auto;"></svg>
    </div>
    <div class="grid-2">
      <div class="glass"><h3>Trending Keywords &amp; Hashtags</h3><div id="tagSummaryBox"></div></div>
      <div class="glass"><h3>Ready-Made Pitch Pack Files</h3>
        <p style="color:var(--text-dim);font-size:0.85rem;line-height:1.65;margin-top:0;">All formatted client deliverables are generated automatically in <code>outputs/pitch_pack/</code> and import cleanly into Google Workspace:</p>
        <ul style="color:#e2e8f0;font-size:0.85rem;line-height:1.9;padding-left:18px;margin:0;">
          <li><strong>Google Docs Brief:</strong> <code>YouTube_IP_Brief_*.docx</code></li>
          <li><strong>Google Sheets Media Plan:</strong> <code>YouTube_IP_Media_Plan_*.xlsx</code> (live formulas)</li>
          <li><strong>Google Slides Pitch Deck:</strong> <code>YouTube_IP_Pitch_Deck_*.pptx</code> (10 slides, 16:9)</li>
          <li><strong>Offline Studio App:</strong> <code>executive_dashboard.html</code></li>
        </ul>
      </div>
    </div>
  </section>

  <!-- TAB 5: VIDEO EXPLORER -->
  <section class="panel" id="panel-videos">
    <div class="glass">
      <h3>Top Scored Video Intelligence Feed <span class="sub-tag" id="videoCountTag">220 Videos</span></h3>
      <div class="scroll"><table id="videoTable"></table></div>
    </div>
  </section>

  <!-- SUBTLE COLLAPSIBLE BACKEND DIAGNOSTICS (for technical reviewers / viva) -->
  <section style="margin-top:34px;">
    <details class="glass" style="padding:14px 20px;">
      <summary style="cursor:pointer;font-size:0.84rem;font-weight:700;color:var(--text-dim);list-style:none;display:flex;align-items:center;justify-content:space-between;">
        <span>⚙ Under the Hood — Backend AI &amp; Data Engine Diagnostics</span>
        <span class="sub-tag">Technical View</span>
      </summary>
      <div style="margin-top:16px;">
        <div class="grid-2">
          <div><h3>Backend Forecast Engine (NLP, CNN, KNN, DNN)</h3><div class="scroll" style="max-height:280px;"><table id="modelTable"></table></div></div>
          <div><h3>Model Convergence Curves</h3><svg id="lossSvg" viewBox="0 0 600 260" style="width:100%;height:auto;"></svg></div>
        </div>
        <div class="grid-2" style="margin-bottom:0;">
          <div><h3>SQL Warehouse ↔ Hadoop MapReduce Parity</h3><div id="hadoopBox"></div></div>
          <div><h3>BigQuery Sandbox Readiness</h3><div id="bqBox"></div></div>
        </div>
      </div>
    </details>
  </section>

  <footer class="footer">
    YouTube IP Intelligence &amp; Pitch Automation Agent &bull; Zero-API Open-Source Edition
  </footer>
</main>

<div id="toast"></div>

<script>
const DATA = {data_json};
const fmtNum = n => Number(n).toLocaleString();
const toastEl = document.getElementById('toast');
function toast(msg) {{
  toastEl.textContent = msg;
  toastEl.classList.add('show');
  setTimeout(() => toastEl.classList.remove('show'), 2200);
}}

// === Ambient Antigravity Particle Starfield ===
(function initParticles() {{
  const cv = document.getElementById('starfield');
  if (!cv || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const ctx = cv.getContext('2d');
  let w, h, pts = [];
  function resize() {{
    w = cv.width = window.innerWidth;
    h = cv.height = window.innerHeight;
  }}
  resize();
  window.addEventListener('resize', resize);
  const count = Math.min(54, Math.floor((w * h) / 26000));
  for (let i = 0; i < count; i++) {{
    pts.push({{
      x: Math.random() * w, y: Math.random() * h,
      vx: (Math.random() - 0.5) * 0.22, vy: (Math.random() - 0.5) * 0.22,
      r: Math.random() * 1.7 + 0.6
    }});
  }}
  function frame() {{
    ctx.clearRect(0, 0, w, h);
    for (let i = 0; i < pts.length; i++) {{
      const p = pts[i];
      p.x += p.vx; p.y += p.vy;
      if (p.x < 0) p.x = w; if (p.x > w) p.x = 0;
      if (p.y < 0) p.y = h; if (p.y > h) p.y = 0;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fillStyle = i % 3 === 0 ? 'rgba(56,189,248,0.65)' : (i % 3 === 1 ? 'rgba(167,139,250,0.55)' : 'rgba(52,211,153,0.45)');
      ctx.fill();
      for (let j = i + 1; j < pts.length; j++) {{
        const q = pts[j];
        const dx = p.x - q.x, dy = p.y - q.y, d = Math.hypot(dx, dy);
        if (d < 125) {{
          ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y);
          ctx.strokeStyle = `rgba(125,211,252,${{(1 - d/125) * 0.14}})`;
          ctx.lineWidth = 0.7; ctx.stroke();
        }}
      }}
    }}
    requestAnimationFrame(frame);
  }}
  frame();
}})();

// === Mouse-tracking Spotlight Glow ===
document.addEventListener('pointermove', e => {{
  document.querySelectorAll('.glass').forEach(card => {{
    const r = card.getBoundingClientRect();
    card.style.setProperty('--mx', (e.clientX - r.left) + 'px');
    card.style.setProperty('--my', (e.clientY - r.top) + 'px');
  }});
}}, {{ passive: true }});

// === Gliding Pill Tabs ===
const tabBar = document.getElementById('tabBar');
const tabInd = document.getElementById('tabIndicator');
function moveIndicator(activeTab) {{
  if (!activeTab) return;
  const br = tabBar.getBoundingClientRect();
  const tr = activeTab.getBoundingClientRect();
  tabInd.style.width = tr.width + 'px';
  tabInd.style.transform = `translateX(${{tr.left - br.left - 5}}px)`;
}}
document.querySelectorAll('.tab').forEach(t => {{
  t.onclick = () => {{
    document.querySelectorAll('.tab').forEach(x => x.classList.remove('active'));
    document.querySelectorAll('.panel').forEach(x => x.classList.remove('active'));
    t.classList.add('active');
    document.getElementById('panel-' + t.dataset.tab).classList.add('active');
    moveIndicator(t);
    setTimeout(animateBarsAndCurves, 60);
  }};
}});
window.addEventListener('resize', () => moveIndicator(document.querySelector('.tab.active')));

// === Populate Filters ===
const personaSel = document.getElementById('personaSel');
DATA.all_personas.forEach(p => {{
  const o = document.createElement('option'); o.value = p.key; o.textContent = p.title;
  if (p.key === DATA.persona.key) o.selected = true;
  personaSel.appendChild(o);
}});
const catSel = document.getElementById('catSel');
DATA.categories.forEach(c => {{
  const o = document.createElement('option'); o.value = c.category_name; o.textContent = c.category_name;
  catSel.appendChild(o);
}});
const regSel = document.getElementById('regSel');
DATA.regions.forEach(r => {{
  const o = document.createElement('option'); o.value = r.region_code; o.textContent = r.region_code + ' — ' + r.region_name;
  regSel.appendChild(o);
}});

// === Count-Up KPIs ===
let kpiAnimated = false;
function animateCount(el, target, prefix, suffix, decimals) {{
  const start = performance.now(), dur = 950;
  function step(now) {{
    const p = Math.min(1, (now - start) / dur);
    const ease = 1 - Math.pow(1 - p, 3);
    const val = target * ease;
    el.textContent = prefix + (decimals ? val.toFixed(decimals) : Math.round(val).toLocaleString()) + suffix;
    if (p < 1) requestAnimationFrame(step);
  }}
  requestAnimationFrame(step);
}}

function renderKpis() {{
  const k = DATA.kpis;
  const defs = [
    {{ lbl:'Videos Analyzed', val:Number(k.total_videos), pre:'', suf:'', dec:0, sub:`${{k.channel_count}} creator IP properties`, acc:'#38bdf8' }},
    {{ lbl:'Cumulative Views', val:Number(k.total_views_m), pre:'', suf:'M', dec:1, sub:`Across ${{k.region_count}} global markets`, acc:'#a78bfa' }},
    {{ lbl:'Avg Engagement', val:Number(k.avg_engagement_pct), pre:'', suf:'%', dec:2, sub:'Likes + Comments / Views', acc:'#34d399' }},
    {{ lbl:'Est. CPM (USD)', val:Number(k.avg_cpm_usd), pre:'$', suf:'', dec:2, sub:'Indicative sponsorship rate', acc:'#fbbf24' }},
    {{ lbl:'Brand-Safe Share', val:Number(k.brand_safe_pct), pre:'', suf:'%', dec:1, sub:'Low-risk sponsor inventory', acc:'#34d399' }},
  ];
  document.getElementById('kpiGrid').innerHTML = defs.map((d, i) => `
    <div class="kpi" style="--accent:${{d.acc}}">
      <div class="kpi-label">${{d.lbl}}</div>
      <div class="kpi-val" id="kpiv-${{i}}">${{d.raw ? d.val : d.pre + '0' + d.suf}}</div>
      <div class="kpi-sub">${{d.sub}}</div>
    </div>`).join('');
  if (!kpiAnimated) {{
    kpiAnimated = true;
    defs.forEach((d, i) => {{
      if (!d.raw) animateCount(document.getElementById('kpiv-' + i), d.val, d.pre, d.suf, d.dec);
    }});
  }} else {{
    defs.forEach((d, i) => {{
      if (!d.raw) document.getElementById('kpiv-' + i).textContent = d.pre + (d.dec ? d.val.toFixed(d.dec) : Math.round(d.val).toLocaleString()) + d.suf;
    }});
  }}
}}

function renderBars(elId, rows, labelFn, valFn, displayFn, maxOverride) {{
  const el = document.getElementById(elId);
  const mx = maxOverride || Math.max(...rows.map(valFn), 1);
  el.innerHTML = rows.slice(0, 10).map(r => {{
    const pct = Math.max(2, (valFn(r) / mx) * 100);
    return `<div class="bar-row"><div class="bar-label" title="${{labelFn(r)}}">${{labelFn(r)}}</div><div class="bar-track"><div class="bar-fill" data-w="${{pct.toFixed(1)}}%"></div></div><div class="bar-val">${{displayFn(r)}}</div></div>`;
  }}).join('');
}}

function animateBarsAndCurves() {{
  document.querySelectorAll('.bar-fill').forEach(b => {{
    b.style.width = b.dataset.w || '0%';
  }});
  document.querySelectorAll('.draw-line').forEach(p => {{
    p.style.strokeDashoffset = '0';
  }});
}}

let chSortKey = 'ip_score', chSortDir = -1;
function sortCreators(key) {{
  if (chSortKey === key) chSortDir *= -1; else {{ chSortKey = key; chSortDir = -1; }}
  renderAll();
}}

function renderAll() {{
  const cat = catSel.value, reg = regSel.value, q = document.getElementById('searchBox').value.trim().toLowerCase();
  const pObj = DATA.all_personas.find(x => x.key === personaSel.value) || DATA.all_personas[0];
  document.getElementById('personaTag').textContent = pObj.title;
  document.getElementById('personaBanner').innerHTML = `<strong style="color:#38bdf8;">${{pObj.title}} Focus:</strong> ${{pObj.goal}} <em style="color:#94a3b8;">(${{pObj.focus}})</em>`;
  renderKpis();

  renderBars('catBars', DATA.categories, r => r.category_name, r => r.total_views, r => (r.total_views/1e6).toFixed(1)+'M');
  renderBars('regBars', [...DATA.regions].sort((a,b)=>b.avg_cpm_usd-a.avg_cpm_usd), r => r.region_code+' '+r.region_name, r => r.avg_cpm_usd, r => '$'+Number(r.avg_cpm_usd).toFixed(2));
  renderBars('thumbBars', DATA.thumbnails, r => r.thumbnail_style.replaceAll('_',' '), r => r.avg_cnn_score, r => Number(r.avg_cnn_score).toFixed(1), 100);

  document.getElementById('topicTableWrap').innerHTML = `<table><thead><tr><th>Pillar</th><th>Keywords</th><th>Videos</th><th>Avg IP</th></tr></thead><tbody>` +
    DATA.topics.map(t => `<tr><td><strong>${{t.label}}</strong></td><td style="color:var(--text-dim)">${{t.keywords}}</td><td>${{t.video_count}}</td><td style="color:var(--cyan);font-weight:700">${{t.avg_ip_score}}</td></tr>`).join('') + `</tbody></table>`;

  const filtCh = DATA.channels
    .filter(c => (!cat || c.category_name === cat) && (!q || c.channel_title.toLowerCase().includes(q)))
    .sort((a,b) => (Number(a[chSortKey]) > Number(b[chSortKey]) ? 1 : -1) * chSortDir);

  document.getElementById('creatorTable').innerHTML = `<thead><tr>
    <th onclick="sortCreators('channel_title')">Creator IP</th>
    <th>Category</th>
    <th onclick="sortCreators('ip_score')">IP Score ⇅</th>
    <th onclick="sortCreators('total_views')">Total Views ⇅</th>
    <th onclick="sortCreators('avg_engagement_pct')">Eng % ⇅</th>
    <th onclick="sortCreators('avg_cpm_usd')">CPM ⇅</th>
    <th onclick="sortCreators('avg_brand_safety')">Safety ⇅</th>
    <th>Similar Creators</th>
  </tr></thead><tbody>` +
    filtCh.map(c => `<tr><td><strong>${{c.channel_title}}</strong></td><td>${{c.category_name}}</td><td><strong style="color:#38bdf8">${{c.ip_score}}</strong></td><td>${{fmtNum(c.total_views)}}</td><td>${{c.avg_engagement_pct}}%</td><td>$${{Number(c.avg_cpm_usd).toFixed(2)}}</td><td>${{c.avg_brand_safety}}</td><td style="color:var(--text-dim)">${{c.lookalike_comps}}</td></tr>`).join('') + `</tbody>`;

  const filtVid = DATA.videos.filter(v => (!cat || v.category_name === cat) && (!reg || v.region === reg) && (!q || v.title.toLowerCase().includes(q) || v.channel_title.toLowerCase().includes(q)));
  document.getElementById('videoCountTag').textContent = `${{filtVid.length}} Videos`;
  document.getElementById('videoTable').innerHTML = `<thead><tr><th>Title</th><th>Channel</th><th>Region</th><th>Views</th><th>Est. Views</th><th>Thumb Score</th><th>Sentiment</th><th>IP</th></tr></thead><tbody>` +
    filtVid.map(v => `<tr><td>${{v.title}}</td><td>${{v.channel_title}}</td><td>${{v.region}}</td><td>${{fmtNum(v.views)}}</td><td>${{fmtNum(v.predicted_views)}}</td><td>${{v.cnn_thumbnail_score}}</td><td><span class="pill ${{v.nlp_sentiment_label}}">${{v.nlp_sentiment_label}}</span></td><td><strong style="color:#38bdf8">${{v.ip_score}}</strong></td></tr>`).join('') + `</tbody>`;

  const tagEl = document.getElementById('tagSummaryBox');
  if (tagEl) {{
    tagEl.innerHTML = `<div class="scroll" style="max-height:220px;"><table><thead><tr><th>Trending Tag</th><th>Videos</th><th>Avg Views</th></tr></thead><tbody>` +
      DATA.hadoop.top_tags.map(t => `<tr><td><strong>#${{t.tag}}</strong></td><td>${{t.doc_freq}}</td><td>${{fmtNum(Math.round(t.avg_views))}}</td></tr>`).join('') + `</tbody></table></div>`;
  }}

  document.getElementById('modelTable').innerHTML = `<thead><tr><th>Model</th><th>R²</th><th>RMSE</th><th>MAE</th><th>Acc</th></tr></thead><tbody>` +
    DATA.models.map(m => `<tr><td><strong>${{m.name}}</strong></td><td style="color:var(--cyan);font-weight:700">${{m.r2.toFixed(4)}}</td><td>${{m.rmse.toFixed(4)}}</td><td>${{m.mae.toFixed(4)}}</td><td>${{(m.accuracy*100).toFixed(1)}}%</td></tr>`).join('') + `</tbody>`;

  // Loss Curve SVG (with draw animation)
  const lossModels = DATA.models.filter(m => m.loss_history && m.loss_history.length > 1);
  const colors = ['#38bdf8', '#a78bfa', '#34d399'];
  const allL = lossModels.flatMap(m => m.loss_history);
  const maxL = Math.max(...allL, 0.5);
  let paths = '';
  for (let g = 0; g <= 4; g++) {{
    const gy = 220 - (g/4)*172;
    paths += `<line x1="46" y1="${{gy}}" x2="576" y2="${{gy}}" stroke="rgba(148,163,184,0.10)" stroke-dasharray="4 4"/>`;
    paths += `<text x="10" y="${{gy+4}}" fill="#64748b" font-size="10">${{(maxL*g/4).toFixed(2)}}</text>`;
  }}
  lossModels.forEach((m, mi) => {{
    const pts = m.loss_history.map((v, i) => {{
      const x = 46 + (i / Math.max(m.loss_history.length - 1, 1)) * 530;
      const y = 220 - (v / maxL) * 172;
      return `${{x.toFixed(1)}},${{y.toFixed(1)}}`;
    }}).join(' ');
    const len = 900;
    paths += `<polyline class="draw-line" fill="none" stroke="${{colors[mi%colors.length]}}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="${{len}}" stroke-dashoffset="${{len}}" points="${{pts}}" />`;
    paths += `<circle cx="${{50+mi*160}}" cy="18" r="4" fill="${{colors[mi%colors.length]}}"/><text x="${{60+mi*160}}" y="22" fill="#e2e8f0" font-size="12" font-weight="600">${{m.name.split(' ')[0]}}</text>`;
  }});
  document.getElementById('lossSvg').innerHTML = `<rect width="600" height="260" fill="rgba(5,7,14,0.55)" rx="12"/>${{paths}}`;

  // Publish Window Curve SVG with hover area glow
  const pw = DATA.publish_window;
  const maxV = Math.max(...pw.map(p => p.avg_views), 1);
  const pwCoords = pw.map((p, i) => [48 + (i / Math.max(pw.length - 1, 1)) * 840, 200 - (p.avg_views / maxV) * 155]);
  const pwLine = pwCoords.map(c => `${{c[0].toFixed(1)}},${{c[1].toFixed(1)}}`).join(' ');
  const pwArea = `48,200 ${{pwLine}} 888,200`;
  const pwDots = pw.map((p, i) => `<circle cx="${{pwCoords[i][0].toFixed(1)}}" cy="${{pwCoords[i][1].toFixed(1)}}" r="3.6" fill="#34d399"><title>${{String(p.publish_hour).padStart(2,'0')}}:00 UTC — ${{fmtNum(Math.round(p.avg_views))}} avg views</title></circle>`).join('');
  const pwTicks = pw.filter((_, i) => i % 3 === 0).map((p, idx) => `<text x="${{(48 + (idx * 3 / Math.max(pw.length - 1, 1)) * 840).toFixed(1)}}" y="228" fill="#64748b" font-size="10" text-anchor="middle">${{String(p.publish_hour).padStart(2,'0')}}h</text>`).join('');
  document.getElementById('pwSvg').innerHTML = `
    <defs><linearGradient id="pwGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#34d399" stop-opacity="0.32"/><stop offset="100%" stop-color="#34d399" stop-opacity="0.01"/></linearGradient></defs>
    <rect width="920" height="245" fill="rgba(5,7,14,0.55)" rx="12"/>
    <polygon points="${{pwArea}}" fill="url(#pwGrad)"/>
    <polyline class="draw-line" fill="none" stroke="#34d399" stroke-width="2.8" stroke-linecap="round" stroke-dasharray="1400" stroke-dashoffset="1400" points="${{pwLine}}"/>
    ${{pwDots}}${{pwTicks}}`;

  document.getElementById('hadoopBox').innerHTML = `
    <p style="margin-top:0;"><strong>SQL ↔ MapReduce Parity:</strong> <span class="pill Positive">${{DATA.hadoop.parity ? 'VERIFIED PASS' : 'CHECK'}}</span> &nbsp; ${{fmtNum(DATA.hadoop.mr_views)}} total views</p>
    <p style="color:var(--text-dim);font-size:0.81rem;">Jobs: ${{DATA.hadoop.jobs.join(' • ')}}</p>
    <div class="scroll" style="max-height:310px;"><table><thead><tr><th>Tag</th><th>Docs</th><th>Avg Views</th></tr></thead><tbody>` +
    DATA.hadoop.top_tags.map(t => `<tr><td><strong>${{t.tag}}</strong></td><td>${{t.doc_freq}}</td><td>${{fmtNum(Math.round(t.avg_views))}}</td></tr>`).join('') + `</tbody></table></div>`;

  const bq = DATA.bigquery;
  document.getElementById('bqBox').innerHTML = `
    <div style="background:rgba(5,7,14,0.6);border:1px solid rgba(52,211,153,0.28);border-radius:14px;padding:16px;margin-bottom:14px;">
      <div style="font-size:0.74rem;color:var(--text-dim);text-transform:uppercase;letter-spacing:0.06em;">Estimated Monthly Cost (BigQuery Sandbox)</div>
      <div style="font-size:2.1rem;font-weight:800;color:var(--emerald);margin-top:4px;">$${{Number(bq.estimated_monthly_cost_usd).toFixed(2)}} <span style="font-size:0.9rem;color:var(--text-dim);font-weight:500;">/ month</span></div>
    </div>
    <p style="font-size:0.85rem;color:#cbd5e1;line-height:1.6;"><strong>Partition Key:</strong> <code>${{bq.partition_key}}</code><br/><strong>Cluster Keys:</strong> <code>${{bq.cluster_keys.join(', ')}}</code><br/><strong>Table Size:</strong> ${{bq.estimated_table_mb}} MB (${{bq.sandbox_storage_utilization_pct}}% of 10 GB free)<br/><strong>Monthly Scans:</strong> ${{bq.estimated_monthly_scan_gb}} GB (${{bq.sandbox_query_utilization_pct}}% of 1 TB free)<br/><strong>BQML Models:</strong> ${{bq.bqml_models.join(' • ')}}</p>`;

  setTimeout(animateBarsAndCurves, 60);
}}

function exportCSV() {{
  const headers = ['channel_title','category_name','ip_score','total_views','avg_engagement_pct','avg_cpm_usd','avg_brand_safety','lookalike_comps'];
  const csv = [headers.join(',')].concat(DATA.channels.map(c => headers.map(h => `"${{String(c[h]).replaceAll('"','""')}}"`).join(','))).join('\\n');
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([csv], {{type:'text/csv'}}));
  a.download = 'youtube_ip_shortlist.csv';
  a.click();
  toast('Exported youtube_ip_shortlist.csv');
}}

// === Everyday Quick Studio ===
const ST_CPM = {{ 'Science & Technology':28,'Education':24,'Autos & Vehicles':22,'Howto & Style':19.5,'Travel & Events':18,'News & Politics':16.5,'Sports':16,'Gaming':14.5,'Film & Animation':15,'Entertainment':13.5,'People & Blogs':13,'Comedy':12.5,'Pets & Animals':12,'Music':10.5 }};
const ST_REG = {{ US:{{m:1.45,c:'USD',fx:1,tz:-5}}, GB:{{m:1.25,c:'GBP',fx:0.79,tz:0}}, CA:{{m:1.2,c:'CAD',fx:1.38,tz:-5}}, DE:{{m:1.15,c:'EUR',fx:0.92,tz:1}}, FR:{{m:1.05,c:'EUR',fx:0.92,tz:1}}, IN:{{m:0.38,c:'INR',fx:84.5,tz:5.5}}, JP:{{m:1.1,c:'JPY',fx:152,tz:9}}, KR:{{m:0.95,c:'KRW',fx:1380,tz:9}}, BR:{{m:0.45,c:'BRL',fx:5.8,tz:-3}}, MX:{{m:0.42,c:'MXN',fx:20.1,tz:-6}} }};
const ST_THUMB = {{ face_reaction_bright:[0.92,0.95,0.88], bold_contrast_tech:[0.68,0.35,0.95], neon_gaming:[0.76,0.45,0.92], cinematic_dark:[0.28,0.48,0.82], diagram_overlay:[0.62,0.15,0.76], clean_editorial:[0.7,0.42,0.62], minimal_product:[0.74,0.12,0.58] }};
const ST_DEAL = {{ midroll_60s:1, mention_15s:0.65, dedicated_video:2.35, shorts_integration:0.5, series_bundle_3x:2.6 }};
const ST_RIGHTS = {{ organic_only:1, whitelisting_30d:1.25, paid_ads_90d:1.6, full_exclusivity_6m:2 }};
const ST_POS = ['inspiring','brilliant','helpful','amazing','ultimate','practical','verified','guide','tutorial','free','best','master','loved','smart'];
const ST_RISK = ['controversy','scandal','boycott','backlash','disaster','rumor','fraud','lawsuit','toxic','crisis'];
const ST_POWER = ['ultimate','secret','honest','review','guide','roadmap','explained','viral','challenge','master','breakdown','complete','pro','first','new','free','top'];

const PRESETS = {{
  student: {{ t:'Top 5 Free AI Tools for Students in 2026 — Full Guide', d:'Helpful step-by-step tutorial with verified benchmarks and templates loved by viewers.', c:'Education', r:'IN', s:50000, ch:'StudySpark', br:'Notion', th:'bold_contrast_tech' }},
  tech:    {{ t:'Honest Review: Is This AI Laptop Worth the Hype in 2026?', d:'Real-world speed test, battery benchmark, and practical buying advice.', c:'Science & Technology', r:'US', s:120000, ch:'ByteBench', br:'Dell', th:'bold_contrast_tech' }},
  travel:  {{ t:'48 Hours in Kyoto: Hidden Gems & Complete Budget Guide', d:'Amazing cinematic 4K food, transit, and stay breakdown for solo travelers.', c:'Travel & Events', r:'GB', s:85000, ch:'NomadAtlas', br:'Airbnb', th:'cinematic_dark' }},
  brand:   {{ t:'7 Smart Desk Upgrades Under $50 That Save Hours Daily', d:'Clean practical workspace guide with verified links and setup breakdown.', c:'Howto & Style', r:'US', s:95000, ch:'MinimalDesk', br:'Logitech', th:'minimal_product' }},
  risk:    {{ t:'Shocking Scandal Rumor Triggers Massive Boycott Backlash', d:'Controversy and heated criticism amid lawsuit crisis.', c:'News & Politics', r:'US', s:60000, ch:'DailyBrief', br:'SponsorCo', th:'clean_editorial' }},
}};

function applyPreset(key) {{
  const p = PRESETS[key]; if (!p) return;
  document.getElementById('stTitle').value = p.t;
  document.getElementById('stDesc').value = p.d;
  document.getElementById('stCat').value = p.c;
  document.getElementById('stReg').value = p.r;
  document.getElementById('stSubs').value = p.s;
  document.getElementById('stChannel').value = p.ch;
  document.getElementById('stBrand').value = p.br;
  document.getElementById('stThumb').value = p.th;
  runStudio();
  toast('Loaded preset: ' + key.toUpperCase());
}}

function gaugeHtml(label, value, color, suffix='') {{
  const pct = Math.max(0, Math.min(100, Number(value)));
  const r = 30, circ = 2 * Math.PI * r;
  const off = circ * (1 - pct / 100);
  return `<div class="gauge-card">
    <svg class="gauge-svg" viewBox="0 0 74 74">
      <circle class="gauge-bg" cx="37" cy="37" r="${{r}}"/>
      <circle class="gauge-fg" cx="37" cy="37" r="${{r}}" stroke="${{color}}" stroke-dasharray="${{circ.toFixed(1)}}" stroke-dashoffset="${{off.toFixed(1)}}"/>
    </svg>
    <div class="gauge-num" style="color:${{color}}">${{value}}${{suffix}}</div>
    <div class="gauge-lbl">${{label}}</div>
  </div>`;
}}

function fmtTz(h) {{
  h = ((h % 24) + 24) % 24;
  const hh = Math.floor(h), mm = Math.round((h - hh) * 60);
  return `${{String(hh).padStart(2,'0')}}:${{String(mm === 60 ? 0 : mm).padStart(2,'0')}}`;
}}

function calcRate() {{
  const views = Number(document.getElementById('rcViews').value) || 75000;
  const eng = Number(document.getElementById('rcEng').value) || 5.2;
  document.getElementById('rcViewsLbl').textContent = fmtNum(views);
  document.getElementById('rcEngLbl').textContent = eng.toFixed(1) + '%';
  const cat = document.getElementById('stCat').value;
  const reg = ST_REG[document.getElementById('stReg').value] || ST_REG.US;
  const d = ST_DEAL[document.getElementById('rcDeal').value] || 1;
  const r = ST_RIGHTS[document.getElementById('rcRights').value] || 1;
  const cpm = (ST_CPM[cat] || 14) * reg.m * Math.max(0.75, Math.min(1.55, 0.8 + (eng/5)*0.25));
  const fair = (views / 1000) * cpm * d * r;
  const pinPct = Math.max(15, Math.min(88, 35 + eng * 4));
  document.getElementById('rcOutput').innerHTML = `
    <div style="background:rgba(5,7,14,0.62);border:1px solid rgba(148,163,184,0.14);border-radius:14px;padding:14px;">
      <div style="display:grid;grid-template-columns:repeat(3,1fr);text-align:center;gap:6px;">
        <div><div style="font-size:0.68rem;color:var(--text-faint);text-transform:uppercase;">Low Floor</div><strong style="font-size:1.08rem;">$${{Math.round(fair*0.8).toLocaleString()}}</strong></div>
        <div><div style="font-size:0.68rem;color:var(--cyan);text-transform:uppercase;">Fair Target</div><strong style="font-size:1.35rem;color:var(--emerald);">$${{Math.round(fair).toLocaleString()}}</strong></div>
        <div><div style="font-size:0.68rem;color:var(--text-faint);text-transform:uppercase;">Anchor High</div><strong style="font-size:1.08rem;color:var(--violet);">$${{Math.round(fair*1.3).toLocaleString()}}</strong></div>
      </div>
      <div class="range-track"><div class="range-pin" style="left:${{pinPct}}%"></div></div>
      <div style="font-size:0.79rem;color:#cbd5e1;text-align:center;">Local equivalent: <strong style="color:#fff;">${{reg.c}} ${{Math.round(fair*reg.fx).toLocaleString()}}</strong> &bull; Effective CPM: <strong style="color:var(--cyan);">$${{cpm.toFixed(2)}}</strong></div>
    </div>`;
}}

function runStudio() {{
  const title = (document.getElementById('stTitle').value || 'Untitled Video').trim();
  const desc = (document.getElementById('stDesc').value || '').toLowerCase();
  const cat = document.getElementById('stCat').value;
  const regCode = document.getElementById('stReg').value;
  const reg = ST_REG[regCode] || ST_REG.US;
  const subs = Math.max(100, Number(document.getElementById('stSubs').value) || 50000);
  const channel = document.getElementById('stChannel').value || 'Your Channel';
  const brand = document.getElementById('stBrand').value || 'Brand Partner';
  const thumb = ST_THUMB[document.getElementById('stThumb').value] || ST_THUMB.clean_editorial;

  const corpus = (title + ' ' + desc).toLowerCase();
  const words = corpus.match(/[a-z]{{3,}}/g) || [];
  const tWords = title.toLowerCase().split(/\\s+/);
  const posHits = words.filter(w => ST_POS.includes(w)).length;
  const risks = [...new Set(words.filter(w => ST_RISK.includes(w)))];
  const powerHits = tWords.filter(w => ST_POWER.includes(w.replace(/[^a-z]/g,''))).length;
  const hasNum = /\\d/.test(title), hasPunct = /[?!:—-]/.test(title);
  const lenScore = (title.length >= 35 && title.length <= 68) ? 1 : (title.length >= 20 ? 0.8 : 0.55);
  const hook = Math.min(100, Math.round(38*lenScore + (hasNum?18:0) + (hasPunct?16:0) + Math.min(18,powerHits*9) + Math.min(10,posHits*4)));
  const safety = Math.max(15, Math.min(100, 95 - risks.length*16));
  const thumbScore = Math.min(99, Math.round(50 + thumb[0]*14 + thumb[1]*18 + thumb[2]*16));
  const projViews = Math.round(Math.max(1000, subs * 0.24 * (0.75 + hook/180) * (0.8 + thumbScore/220)));
  const sentLabel = risks.length ? 'Caution' : (posHits >= 2 ? 'Positive' : 'Neutral');
  const win = `${{fmtTz(13+reg.tz)}}–${{fmtTz(19+reg.tz)}} local (13:00–19:00 UTC)`;

  const tips = [];
  if (title.length < 35) tips.push('Add a clear outcome — aim for 40–65 characters.');
  if (title.length > 70) tips.push('Trim slightly so mobile viewers see the full hook.');
  if (!hasNum) tips.push('Try adding a concrete number (5 Steps, 10 Min, 2026).');
  if (!hasPunct) tips.push('Add curiosity punctuation (:, —, or ?).');
  if (!powerHits) tips.push('Include a strong hook word like Guide, Breakdown, or Explained.');
  if (risks.length) tips.push('Reframe flagged terms: ' + risks.join(', '));
  if (!tips.length) tips.push('Headline looks crisp! Pair with 2–4 bold words on your thumbnail.');

  const safeColor = safety >= 80 ? '#34d399' : (safety >= 60 ? '#fbbf24' : '#fb7185');
  document.getElementById('studioResult').innerHTML = `
    <div class="gauge-grid">
      ${{gaugeHtml('Title Hook', hook, '#38bdf8')}}
      ${{gaugeHtml('Brand Safe', safety, safeColor)}}
      ${{gaugeHtml('Thumb Lift', thumbScore, '#a78bfa')}}
      <div class="gauge-card" style="display:flex;flex-direction:column;justify-content:center;">
        <div style="font-size:1.35rem;font-weight:800;color:#fbbf24;font-variant-numeric:tabular-nums;">${{projViews.toLocaleString()}}</div>
        <div class="gauge-lbl" style="margin-top:6px;">Proj. Views</div>
        <div style="margin-top:8px;"><span class="pill ${{sentLabel}}">${{sentLabel}}</span></div>
      </div>
    </div>
    <div style="background:rgba(5,7,14,0.55);border:1px solid rgba(148,163,184,0.12);border-radius:12px;padding:12px 14px;font-size:0.82rem;line-height:1.6;color:#cbd5e1;">
      <div><strong style="color:#7dd3fc;">Best Upload Window:</strong> ${{win}}</div>
      <div><strong style="color:#a78bfa;">Actionable Tips:</strong> ${{tips.join(' • ')}}</div>
    </div>`;

  const cpm = (ST_CPM[cat] || 14) * reg.m;
  const fair = (projViews / 1000) * cpm;
  document.getElementById('pitchEmailOut').textContent =
`Subject: Partnership Idea — ${{channel}} x ${{brand}} (${{title.slice(0,48)}})

Hi ${{brand}} Team,

I'm reaching out from ${{channel}} (${{subs.toLocaleString()}} subscribers in ${{cat}}, ${{regCode}}). We're producing "${{title}}", projected to reach ~${{projViews.toLocaleString()}} views (Brand-Safety: ${{safety}}/100, Title Hook: ${{hook}}/100).

Proposed placement: 60s mid-roll integration + pinned description CTA.
Indicative investment: $${{fair.toFixed(2)}} USD (~${{reg.c}} ${{Math.round(fair*reg.fx).toLocaleString()}}, CPM $${{cpm.toFixed(2)}}).

Happy to share our formatted Docs brief, Sheets media plan, and Slides pitch deck. Would a quick 10-minute chat this week work?

Best regards,
${{channel}}`;

  document.getElementById('rcViews').value = Math.min(500000, Math.max(1000, Math.round(projViews / 1000) * 1000));
  calcRate();
}}

function copyPitchEmail() {{
  navigator.clipboard?.writeText(document.getElementById('pitchEmailOut').textContent);
  toast('Pitch email copied to clipboard');
}}
function downloadPitchEmail() {{
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([document.getElementById('pitchEmailOut').textContent], {{type:'text/plain'}}));
  a.download = 'youtube_pitch_email.txt';
  a.click();
  toast('Downloaded youtube_pitch_email.txt');
}}

// Drag & Drop CSV
const dz = document.getElementById('dropzone');
const fi = document.getElementById('csvDropInput');
function parseLocalCsv(file) {{
  if (!file) return;
  const reader = new FileReader();
  reader.onload = ev => {{
    const lines = String(ev.target.result || '').split(/\\r?\\n/).filter(Boolean);
    if (lines.length < 2) return;
    const hdr = lines[0].split(',').map(h => h.replace(/^"|"$/g,'').trim().toLowerCase());
    const idxT = hdr.findIndex(h => h.includes('title'));
    const idxV = hdr.findIndex(h => h === 'views' || h === 'view_count');
    const idxL = hdr.findIndex(h => h === 'likes');
    let totV = 0, totL = 0; const items = [];
    for (let i = 1; i < Math.min(lines.length, 5000); i++) {{
      const cols = lines[i].match(/(".*?"|[^",]+)(?=\\s*,|\\s*$)/g) || lines[i].split(',');
      const v = Number((cols[idxV] || '0').replace(/[^0-9.]/g,'')) || 0;
      const l = Number((cols[idxL] || '0').replace(/[^0-9.]/g,'')) || 0;
      const t = (cols[idxT] || 'Video').replace(/^"|"$/g,'');
      totV += v; totL += l; items.push({{t, v, l}});
    }}
    items.sort((a,b) => b.v - a.v);
    document.getElementById('csvLocalOut').innerHTML = `
      <p style="font-size:0.86rem;margin:0 0 10px;"><strong>${{items.length.toLocaleString()}} rows from ${{file.name}}</strong> &bull; Total Views: <strong style="color:var(--cyan)">${{totV.toLocaleString()}}</strong> &bull; Avg Like Rate: <strong style="color:var(--emerald)">${{totV ? (totL/totV*100).toFixed(2) : '0.00'}}%</strong></p>
      <div class="scroll" style="max-height:260px;"><table><thead><tr><th>Top Videos</th><th>Views</th><th>Likes</th></tr></thead><tbody>` +
      items.slice(0,10).map(x => `<tr><td>${{x.t}}</td><td>${{x.v.toLocaleString()}}</td><td>${{x.l.toLocaleString()}}</td></tr>`).join('') + `</tbody></table></div>`;
    toast(`Analyzed ${{items.length.toLocaleString()}} rows locally`);
  }};
  reader.readAsText(file);
}}
fi.addEventListener('change', e => parseLocalCsv(e.target.files[0]));
['dragenter','dragover'].forEach(ev => dz.addEventListener(ev, e => {{ e.preventDefault(); dz.classList.add('drag'); }}));
['dragleave','drop'].forEach(ev => dz.addEventListener(ev, e => {{ e.preventDefault(); dz.classList.remove('drag'); }}));
dz.addEventListener('drop', e => parseLocalCsv(e.dataTransfer.files[0]));

// === On-Demand Docs / Sheets / Slides Generator ===
function selectedOutputs() {{
  const out = [];
  if (document.getElementById('outDocs')?.checked) out.push('docs');
  if (document.getElementById('outSheets')?.checked) out.push('sheets');
  if (document.getElementById('outSlides')?.checked) out.push('slides');
  if (document.getElementById('outHtml')?.checked) out.push('html');
  return out.length ? out : ['docs', 'slides'];
}}
function toggleApiField() {{
  const isApi = document.getElementById('genSource').value === 'youtube-api';
  document.getElementById('genApiKey').style.display = isApi ? 'block' : 'none';
  updateGenCmd();
}}
function updateGenCmd() {{
  const src = document.getElementById('genSource')?.value || 'dummy';
  const reg = document.getElementById('genRegion')?.value || 'US';
  const outs = selectedOutputs().join(',');
  const persona = personaSel?.value || 'agency';
  let cmd = `python -m youtube_ip_agent.cli run-all --source ${{src}} --persona ${{persona}} --outputs ${{outs}}`;
  if (src === 'youtube-api') cmd += ` --region ${{reg}} --api-key YOUR_KEY`;
  const el = document.getElementById('genCmdPreview');
  if (el) el.textContent = cmd;
  return cmd;
}}
function copyGenCmd() {{
  navigator.clipboard?.writeText(updateGenCmd());
  toast('CLI command copied');
}}
async function triggerGenerate() {{
  const cmd = updateGenCmd();
  const src = document.getElementById('genSource').value;
  const reg = document.getElementById('genRegion').value;
  const key = document.getElementById('genApiKey').value.trim();
  const outs = selectedOutputs().join(',');
  if (location.protocol === 'file:') {{
    navigator.clipboard?.writeText(cmd);
    toast('Offline mode: command copied — run in terminal or use cli serve');
    return;
  }}
  const dlBox = document.getElementById('genDownloads');
  const headers = {{ 'Content-Type': 'application/json' }};
  if (src === 'youtube-api' && key) headers['X-YouTube-API-Key'] = key;
  toast('Generating selected files...');
  try {{
    const res = await fetch('/generate', {{
      method: 'POST',
      headers,
      body: JSON.stringify({{ persona: personaSel.value, source: src, region: reg, outputs: outs }})
    }});
    const data = await res.json();
    if (!res.ok) {{ toast('Error: ' + (data.message || 'failed')); return; }}
    const urls = data.download_urls || {{}};
    if (dlBox) {{
      dlBox.innerHTML = Object.entries(urls).map(([k, u]) =>
        `<a class="btn ghost" style="text-decoration:none;font-size:0.78rem;padding:7px 12px;" href="${{u}}" download>Download ${{k.toUpperCase()}}</a>`
      ).join('');
    }}
    toast('Generated: ' + Object.keys(urls).join(', ').toUpperCase());
  }} catch (e) {{
    navigator.clipboard?.writeText(cmd);
    toast('Start server with "cli serve" — command copied!');
  }}
}}
['genSource','genRegion','outDocs','outSheets','outSlides','outHtml'].forEach(id => document.getElementById(id)?.addEventListener('change', updateGenCmd));
personaSel.addEventListener('change', updateGenCmd);

// Live typing bindings
['stTitle','stDesc','stSubs','stChannel','stBrand'].forEach(id => document.getElementById(id).addEventListener('input', runStudio));
['stCat','stReg','stThumb'].forEach(id => document.getElementById(id).addEventListener('change', runStudio));
['rcViews','rcEng'].forEach(id => document.getElementById(id).addEventListener('input', calcRate));
['rcDeal','rcRights'].forEach(id => document.getElementById(id).addEventListener('change', calcRate));
[personaSel, catSel, regSel].forEach(el => el.onchange = renderAll);
document.getElementById('searchBox').oninput = renderAll;

renderAll();
runStudio();
updateGenCmd();
setTimeout(() => moveIndicator(document.querySelector('.tab.active')), 40);
</script>
</body>
</html>"""
    output_path.write_text(doc, encoding="utf-8")
    return output_path
