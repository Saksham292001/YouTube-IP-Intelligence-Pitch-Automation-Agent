"""Zero-dependency pure-Python PNG chart generator for Slides, Docs, and Reports.

Produces crisp RGBA/RGB PNG images using only Python stdlib (zlib + struct)
with a clean 5x7 bitmap font renderer and a cohesive executive dark palette.
"""

from __future__ import annotations

import math
import struct
import zlib
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

RGB = Tuple[int, int, int]

# Executive Dark-Slate Palette
BG_DARK: RGB = (15, 23, 42)      # #0F172A
CARD_BG: RGB = (30, 41, 59)      # #1E293B
GRID_LINE: RGB = (51, 65, 85)    # #334155
TEXT_WHITE: RGB = (248, 250, 252)
TEXT_MUTED: RGB = (148, 163, 184)
CYAN: RGB = (6, 182, 212)
VIOLET: RGB = (139, 92, 246)
AMBER: RGB = (245, 158, 11)
EMERALD: RGB = (16, 185, 129)
CORAL: RGB = (244, 63, 94)
BLUE: RGB = (59, 130, 246)

SERIES_COLORS: List[RGB] = [CYAN, VIOLET, EMERALD, AMBER, BLUE, CORAL]

# Compact uppercase/digit/symbol 5x7 bitmap font
FONT_5X7: Dict[str, List[str]] = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10011", "10101", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ",": ["00000", "00000", "00000", "00000", "00100", "00100", "01000"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "_": ["00000", "00000", "00000", "00000", "00000", "00000", "11111"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "%": ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    "$": ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    "&": ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    "=": ["00000", "00000", "11111", "00000", "11111", "00000", "00000"],
    "^": ["00100", "01010", "10001", "00000", "00000", "00000", "00000"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}


class Canvas:
    """Minimal RGB pixel canvas with PNG encoding using Python stdlib only."""

    def __init__(self, width: int = 1000, height: int = 560, bg: RGB = BG_DARK) -> None:
        self.width = width
        self.height = height
        row_bytes = bytes(bg) * width
        self.buf = bytearray(row_bytes * height)

    def set_pixel(self, x: int, y: int, color: RGB) -> None:
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.buf[i] = color[0]
            self.buf[i + 1] = color[1]
            self.buf[i + 2] = color[2]

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, color: RGB) -> None:
        x0 = max(0, min(self.width, int(x0)))
        x1 = max(0, min(self.width, int(x1)))
        y0 = max(0, min(self.height, int(y0)))
        y1 = max(0, min(self.height, int(y1)))
        if x1 <= x0 or y1 <= y0:
            return
        span = bytes(color) * (x1 - x0)
        stride = self.width * 3
        row_off = x0 * 3
        for y in range(y0, y1):
            start = y * stride + row_off
            self.buf[start : start + len(span)] = span

    def draw_line(self, x0: int, y0: int, x1: int, y1: int, color: RGB, thickness: int = 2) -> None:
        dx = x1 - x0
        dy = y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        r = max(0, thickness // 2)
        for s in range(steps + 1):
            x = int(round(x0 + dx * s / steps))
            y = int(round(y0 + dy * s / steps))
            if r == 0:
                self.set_pixel(x, y, color)
            else:
                self.fill_rect(x - r, y - r, x + r + 1, y + r + 1, color)

    def fill_circle(self, cx: int, cy: int, radius: int, color: RGB) -> None:
        r2 = radius * radius
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                if dx * dx + dy * dy <= r2:
                    self.set_pixel(cx + dx, cy + dy, color)

    def draw_text(self, x: int, y: int, text: str, color: RGB = TEXT_WHITE, scale: int = 2) -> None:
        cx = int(x)
        cy = int(y)
        for ch in text.upper():
            glyph = FONT_5X7.get(ch, FONT_5X7[" "])
            for r_i, row in enumerate(glyph):
                for c_i, bit in enumerate(row):
                    if bit == "1":
                        self.fill_rect(
                            cx + c_i * scale,
                            cy + r_i * scale,
                            cx + (c_i + 1) * scale,
                            cy + (r_i + 1) * scale,
                            color,
                        )
            cx += 6 * scale

    def text_width(self, text: str, scale: int = 2) -> int:
        return len(text) * 6 * scale

    def save_png(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        stride = self.width * 3
        raw = bytearray()
        for y in range(self.height):
            raw.append(0)  # filter byte None
            raw.extend(self.buf[y * stride : (y + 1) * stride])

        def chunk(ctype: bytes, data: bytes) -> bytes:
            crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
            return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", crc)

        ihdr = struct.pack(">IIBBBBB", self.width, self.height, 8, 2, 0, 0, 0)
        idat = zlib.compress(bytes(raw), level=6)
        png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
        path.write_bytes(png)
        return path


def _truncate(label: str, max_chars: int = 20) -> str:
    s = str(label)
    return s if len(s) <= max_chars else s[: max_chars - 2] + ".."


def render_horizontal_bar_chart(
    output_path: Path,
    title: str,
    subtitle: str,
    labels: Sequence[str],
    values: Sequence[float],
    unit_suffix: str = "",
    value_prefix: str = "",
    accent: RGB = CYAN,
) -> Path:
    c = Canvas(1020, 560, BG_DARK)
    # Card shell
    c.fill_rect(22, 20, 998, 540, CARD_BG)
    c.fill_rect(22, 20, 998, 26, accent)
    c.draw_text(48, 44, title, TEXT_WHITE, scale=3)
    c.draw_text(48, 76, subtitle, TEXT_MUTED, scale=2)

    items = list(zip(labels, values))[:10]
    if not items:
        return c.save_png(output_path)

    max_v = max(max(v for _, v in items), 1e-6)
    plot_left = 308
    plot_right = 885
    plot_top = 122
    plot_bottom = 505
    n = len(items)
    slot = (plot_bottom - plot_top) / max(n, 1)
    bar_h = max(16, int(slot * 0.62))

    # Gridlines
    for step in range(5):
        gx = int(plot_left + (plot_right - plot_left) * step / 4)
        c.fill_rect(gx, plot_top - 8, gx + 1, plot_bottom + 4, GRID_LINE)
        tick = f"{value_prefix}{max_v * step / 4:.1f}{unit_suffix}"
        c.draw_text(gx - 18, plot_bottom + 12, tick, TEXT_MUTED, scale=1)

    for idx, (lbl, val) in enumerate(items):
        cy = int(plot_top + idx * slot + (slot - bar_h) / 2)
        bar_w = int((val / max_v) * (plot_right - plot_left))
        color = SERIES_COLORS[idx % len(SERIES_COLORS)] if accent == CYAN else accent
        lbl_str = _truncate(lbl, 21)
        lw = c.text_width(lbl_str, 2)
        c.draw_text(plot_left - lw - 14, cy + max(0, (bar_h - 14) // 2), lbl_str, TEXT_WHITE, scale=2)
        c.fill_rect(plot_left, cy, plot_left + max(bar_w, 4), cy + bar_h, color)
        val_txt = f"{value_prefix}{val:.1f}{unit_suffix}" if isinstance(val, float) and val < 100 else f"{value_prefix}{val:.0f}{unit_suffix}"
        c.draw_text(plot_left + bar_w + 10, cy + max(0, (bar_h - 14) // 2), val_txt, TEXT_WHITE, scale=2)

    return c.save_png(output_path)


def render_vertical_bar_chart(
    output_path: Path,
    title: str,
    subtitle: str,
    labels: Sequence[str],
    values: Sequence[float],
    unit_suffix: str = "",
    value_prefix: str = "",
    colors: Sequence[RGB] = SERIES_COLORS,
) -> Path:
    c = Canvas(1020, 560, BG_DARK)
    c.fill_rect(22, 20, 998, 540, CARD_BG)
    c.fill_rect(22, 20, 998, 26, VIOLET)
    c.draw_text(48, 44, title, TEXT_WHITE, scale=3)
    c.draw_text(48, 76, subtitle, TEXT_MUTED, scale=2)

    items = list(zip(labels, values))[:10]
    if not items:
        return c.save_png(output_path)

    max_v = max(max(v for _, v in items), 0.1) * 1.15
    plot_left, plot_right = 88, 962
    plot_top, plot_bottom = 132, 470

    for step in range(5):
        gy = int(plot_bottom - (plot_bottom - plot_top) * step / 4)
        c.fill_rect(plot_left, gy, plot_right, gy + 1, GRID_LINE)
        tick = f"{value_prefix}{max_v * step / 4:.2f}{unit_suffix}" if max_v <= 2 else f"{value_prefix}{max_v * step / 4:.0f}{unit_suffix}"
        c.draw_text(28, gy - 4, tick, TEXT_MUTED, scale=1)

    n = len(items)
    slot = (plot_right - plot_left) / max(n, 1)
    bar_w = max(24, int(slot * 0.56))
    for i, (lbl, val) in enumerate(items):
        bx = int(plot_left + i * slot + (slot - bar_w) / 2)
        bh = int((max(val, 0.0) / max_v) * (plot_bottom - plot_top))
        by = plot_bottom - bh
        col = colors[i % len(colors)]
        c.fill_rect(bx, by, bx + bar_w, plot_bottom, col)
        vtxt = f"{value_prefix}{val:.3f}{unit_suffix}" if max_v <= 2 else f"{value_prefix}{val:.1f}{unit_suffix}"
        tw = c.text_width(vtxt, 2)
        c.draw_text(bx + (bar_w - tw) // 2, by - 20, vtxt, TEXT_WHITE, scale=2)
        lt = _truncate(lbl, 10)
        lw = c.text_width(lt, 1)
        c.draw_text(bx + (bar_w - lw) // 2, plot_bottom + 14, lt, TEXT_MUTED, scale=1)

    return c.save_png(output_path)


def render_multi_line_chart(
    output_path: Path,
    title: str,
    subtitle: str,
    x_labels: Sequence[str],
    series: Dict[str, Sequence[float]],
    y_unit: str = "",
) -> Path:
    c = Canvas(1020, 560, BG_DARK)
    c.fill_rect(22, 20, 998, 540, CARD_BG)
    c.fill_rect(22, 20, 998, 26, EMERALD)
    c.draw_text(48, 44, title, TEXT_WHITE, scale=3)
    c.draw_text(48, 76, subtitle, TEXT_MUTED, scale=2)

    all_vals = [v for vals in series.values() for v in vals]
    if not all_vals:
        return c.save_png(output_path)
    lo = min(all_vals)
    hi = max(all_vals)
    if abs(hi - lo) < 1e-6:
        hi = lo + 1.0
    pad = (hi - lo) * 0.12
    lo = max(0.0, lo - pad)
    hi = hi + pad

    plot_left, plot_right = 92, 958
    plot_top, plot_bottom = 148, 480

    # Legend
    lx = 48
    for idx, name in enumerate(series.keys()):
        col = SERIES_COLORS[idx % len(SERIES_COLORS)]
        c.fill_rect(lx, 112, lx + 22, 122, col)
        c.draw_text(lx + 30, 110, name, TEXT_WHITE, scale=2)
        lx += 30 + c.text_width(name, 2) + 36

    for step in range(5):
        gy = int(plot_bottom - (plot_bottom - plot_top) * step / 4)
        c.fill_rect(plot_left, gy, plot_right, gy + 1, GRID_LINE)
        tv = lo + (hi - lo) * step / 4
        txt = f"{tv:.2f}{y_unit}" if hi < 10 else f"{tv:.0f}{y_unit}"
        c.draw_text(28, gy - 4, txt, TEXT_MUTED, scale=1)

    for idx, (name, vals) in enumerate(series.items()):
        col = SERIES_COLORS[idx % len(SERIES_COLORS)]
        m = len(vals)
        if m == 0:
            continue
        pts: List[Tuple[int, int]] = []
        for i, v in enumerate(vals):
            px = int(plot_left + (plot_right - plot_left) * (i / max(m - 1, 1)))
            py = int(plot_bottom - ((v - lo) / (hi - lo)) * (plot_bottom - plot_top))
            pts.append((px, py))
        for i in range(len(pts) - 1):
            c.draw_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], col, thickness=3)
        for px, py in pts[:: max(1, m // 12)]:
            c.fill_circle(px, py, 4, col)

    # X axis labels
    total_x = len(x_labels)
    step_x = max(1, total_x // 8)
    for i in range(0, total_x, step_x):
        px = int(plot_left + (plot_right - plot_left) * (i / max(total_x - 1, 1)))
        lbl = str(x_labels[i])
        c.draw_text(px - c.text_width(lbl, 1) // 2, plot_bottom + 14, lbl, TEXT_MUTED, scale=1)

    return c.save_png(output_path)


def generate_executive_charts(
    charts_dir: Path,
    sql_results: Dict[str, object],
    model_metrics: Dict[str, Dict[str, object]],
) -> Dict[str, Path]:
    """Generate all 6 PNG charts consumed by PPTX, DOCX, and README."""
    charts_dir.mkdir(parents=True, exist_ok=True)
    paths: Dict[str, Path] = {}

    cat_rows = list(sql_results.get("category_stats", []))[:8]  # type: ignore[arg-type]
    paths["category_views"] = render_horizontal_bar_chart(
        charts_dir / "category_views_bar.png",
        "CATEGORY REACH (M VIEWS)",
        "TOP 8 YOUTUBE CATEGORIES BY CUMULATIVE VIEWS",
        [str(r["category_name"]) for r in cat_rows],
        [round(int(r["total_views"]) / 1_000_000.0, 1) for r in cat_rows],
        unit_suffix="M",
        accent=CYAN,
    )

    reg_rows = sorted(
        list(sql_results.get("region_stats", [])),  # type: ignore[arg-type]
        key=lambda r: float(r["avg_cpm_usd"]),
        reverse=True,
    )[:10]
    paths["regional_cpm"] = render_vertical_bar_chart(
        charts_dir / "regional_cpm_bar.png",
        "REGIONAL CPM ARBITRAGE",
        "INDICATIVE SPONSORSHIP CPM (USD) ACROSS MARKETS",
        [str(r["region_code"]) for r in reg_rows],
        [float(r["avg_cpm_usd"]) for r in reg_rows],
        value_prefix="$",
    )

    # Model R2 comparison
    bench_labels = ["1D-CNN", "2D-CNN", "KNN K7", "DNN MLP", "ENSEMBLE"]
    bench_keys = [
        "1D-CNN (Sequence Net)",
        "2D-CNN (Thumbnail Net)",
        "KNN (Weighted k=7)",
        "DNN (Multi-Task MLP)",
        "Ensemble (DNN+KNN+CNN1D)",
    ]
    bench_vals = [max(0.0, float(model_metrics.get(k, {}).get("r2", 0.0))) for k in bench_keys]
    paths["model_r2"] = render_vertical_bar_chart(
        charts_dir / "model_comparison_r2.png",
        "AI MODEL BENCHMARK (R2)",
        "HELD-OUT TEST SET EXPLAINED VARIANCE SCORE",
        bench_labels,
        bench_vals,
        colors=[CYAN, BLUE, AMBER, VIOLET, EMERALD],
    )

    # Training loss curves
    dnn_loss = list(model_metrics.get("DNN (Multi-Task MLP)", {}).get("loss_history", []))  # type: ignore[arg-type]
    c1_loss = list(model_metrics.get("1D-CNN (Sequence Net)", {}).get("loss_history", []))  # type: ignore[arg-type]
    c2_loss = list(model_metrics.get("2D-CNN (Thumbnail Net)", {}).get("loss_history", []))  # type: ignore[arg-type]
    max_ep = max(len(dnn_loss), len(c1_loss), len(c2_loss), 1)
    paths["training_loss"] = render_multi_line_chart(
        charts_dir / "training_loss_curves.png",
        "TRAINING CONVERGENCE",
        "EPOCH LOSS CURVES: DNN, 1D-CNN AND 2D-CNN",
        [f"E{i+1}" for i in range(max_ep)],
        {
            "DNN": [float(v) for v in dnn_loss],
            "1D-CNN": [float(v) for v in c1_loss],
            "2D-CNN": [float(v) for v in c2_loss],
        },
    )

    # Publish window curve
    pw_rows = list(sql_results.get("publish_window", []))  # type: ignore[arg-type]
    paths["publish_window"] = render_multi_line_chart(
        charts_dir / "publish_window_line.png",
        "OPTIMAL PUBLISH WINDOW",
        "AVERAGE VIEWS (K) BY UPLOAD HOUR (UTC)",
        [f"{int(r['publish_hour']):02d}H" for r in pw_rows],
        {"AVG VIEWS (K)": [round(float(r["avg_views"]) / 1000.0, 1) for r in pw_rows]},
        y_unit="K",
    )

    # Thumbnail 2D-CNN bar
    th_rows = list(sql_results.get("thumbnail_stats", []))  # type: ignore[arg-type]
    paths["thumbnail_cnn"] = render_horizontal_bar_chart(
        charts_dir / "thumbnail_cnn_bar.png",
        "2D-CNN THUMBNAIL LIFT",
        "VISUAL SALIENCE PERFORMANCE SCORE BY STYLE",
        [str(r["thumbnail_style"]).replace("_", " ") for r in th_rows],
        [float(r["avg_cnn_score"]) for r in th_rows],
        unit_suffix="",
        accent=AMBER,
    )

    return paths
