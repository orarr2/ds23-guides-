#!/usr/bin/env python3
"""Build the analyst psychometric guide HTML.

Generates the question bank across five domains with SVG stimuli,
four options per question, a correct-answer index, a rule and an
explanation, then writes docs/analyst psychometric guide DS23.html.
"""
from __future__ import annotations

import html
import math
import random
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

RNG = random.Random(20261229)

ROOT = Path(__file__).resolve().parent.parent
OUT_HTML = ROOT / "docs" / "analyst psychometric guide DS23.html"

# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------


@dataclass
class Option:
    label: str
    svg: str = ""
    text: str = ""
    reason: str = ""


@dataclass
class Question:
    qid: str
    domain: str
    subdomain: str
    skill: str
    difficulty: str
    expected_time_sec: int
    chapter: str
    title: str
    prompt: str
    stimulus_svg: str
    stimulus_html: str
    options: list[Option]
    correct_index: int
    rule: str
    explanation: str
    tip: str = ""


DIFFICULTY_LABEL = {
    "medium": "בינוני",
    "hard": "קשה",
    "advanced": "מתקדם",
}

DOMAIN_LABEL = {
    "visual": "חשיבה צורנית וחזותית",
    "pattern": "זיהוי דפוסים וחוקיות",
    "analytical": "חשיבה אנליטית ונתונים",
    "combined": "חשיבה משולבת ומורכבת",
    "verbal": "חשיבה מילולית",
}

DOMAIN_COLOR = {
    "visual": "#0D4D7A",
    "pattern": "#5B21B6",
    "analytical": "#1B5E20",
    "combined": "#B45309",
    "verbal": "#7C2D12",
}

LABELS = ["א", "ב", "ג", "ד"]

# ---------------------------------------------------------------------------
# SVG primitives
# ---------------------------------------------------------------------------


def svg_open(w: int, h: int, vb: str | None = None) -> str:
    vb = vb or f"0 0 {w} {h}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" '
            f'width="{w}" height="{h}" role="img">')


def svg_close() -> str:
    return "</svg>"


def rect(x: float, y: float, w: float, h: float, fill: str = "none",
         stroke: str = "#111827", sw: float = 2, rx: float = 0) -> str:
    rxp = f' rx="{rx}"' if rx else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"{rxp} />')


def circle_el(cx: float, cy: float, r: float, fill: str = "none",
              stroke: str = "#111827", sw: float = 2) -> str:
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}" />')


def line_el(x1: float, y1: float, x2: float, y2: float,
            stroke: str = "#111827", sw: float = 2,
            dash: str | None = None) -> str:
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{d} />')


def polygon_el(points: list[tuple[float, float]], fill: str = "none",
               stroke: str = "#111827", sw: float = 2) -> str:
    pts = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    return (f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{sw}" stroke-linejoin="round" />')


def text_el(x: float, y: float, s: str, size: int = 14,
            color: str = "#111827", anchor: str = "middle",
            weight: int = 400) -> str:
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'fill="{color}" font-family="Segoe UI, Arial, sans-serif" '
            f'font-weight="{weight}" dominant-baseline="middle">'
            f'{html.escape(s)}</text>')


FILL = {
    "none": "#ffffff", "accent": "#0D4D7A", "accent_light": "#90CAF9",
    "warm": "#F59E0B", "warm_light": "#FDE68A", "green": "#1B5E20",
    "green_light": "#A5D6A7", "purple": "#5B21B6", "purple_light": "#C4B5FD",
    "gray": "#9CA3AF", "gray_light": "#E5E7EB", "red": "#B91C1C",
    "red_light": "#FCA5A5", "teal": "#0F766E", "teal_light": "#99F6E4",
}

SHAPES = ["circle", "square", "triangle", "diamond", "pentagon", "hexagon", "star", "cross"]
COLOR_KEYS = ["accent", "warm", "green", "purple", "red", "teal"]


def draw_shape(name: str, cx: float, cy: float, r: float,
               fill_key: str = "none", rot: float = 0, sw: float = 2) -> str:
    f = FILL.get(fill_key, fill_key)
    if name == "circle":
        return circle_el(cx, cy, r, f, sw=sw)
    if name == "square":
        return rect(cx - r, cy - r, 2 * r, 2 * r, f, sw=sw)
    if name == "triangle":
        pts = []
        for ang in (-90, 30, 150):
            a = math.radians(ang + rot)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        return polygon_el(pts, f, sw=sw)
    if name == "diamond":
        return polygon_el([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], f, sw=sw)
    if name == "pentagon":
        pts = []
        for i in range(5):
            a = math.radians(-90 + rot + i * 72)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        return polygon_el(pts, f, sw=sw)
    if name == "hexagon":
        pts = []
        for i in range(6):
            a = math.radians(rot + i * 60)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        return polygon_el(pts, f, sw=sw)
    if name == "star":
        pts = []
        inner = r * 0.45
        for i in range(10):
            rr = r if i % 2 == 0 else inner
            a = math.radians(-90 + rot + i * 36)
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        return polygon_el(pts, f, sw=sw)
    if name == "arrow":
        base = [(-r, -r * 0.3), (0.3 * r, -r * 0.3), (0.3 * r, -r * 0.7),
                (r, 0), (0.3 * r, r * 0.7), (0.3 * r, r * 0.3), (-r, r * 0.3)]
        cs, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        pts = [(cx + x * cs - y * sn, cy + x * sn + y * cs) for x, y in base]
        return polygon_el(pts, f, sw=sw)
    if name == "cross":
        t = r * 0.35
        base = [(-t, -r), (t, -r), (t, -t), (r, -t), (r, t),
                (t, t), (t, r), (-t, r), (-t, t), (-r, t),
                (-r, -t), (-t, -t)]
        cs, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        pts = [(cx + x * cs - y * sn, cy + x * sn + y * cs) for x, y in base]
        return polygon_el(pts, f, sw=sw)
    raise ValueError(name)


def render_cell(cell: dict, x: float, y: float, cs: float) -> str:
    """Render one grid cell. Supports:
       - simple: shape, fill, [rotation]
       - count: shape, fill, count (1..9) laid in a tidy grid
       - inner: outer shape + inner nested shape
       - stacked: list of overlay shapes
    """
    cx, cy = x + cs / 2, y + cs / 2
    r = cs * 0.32
    parts = []
    if "stacked" in cell:
        for layer in cell["stacked"]:
            rr = r * layer.get("size", 1.0)
            parts.append(draw_shape(layer["shape"], cx, cy, rr, layer["fill"],
                                    rot=layer.get("rotation", 0)))
    elif "inner" in cell:
        parts.append(draw_shape(cell["shape"], cx, cy, r, cell["fill"],
                                rot=cell.get("rotation", 0)))
        inner = cell["inner"]
        parts.append(draw_shape(inner["shape"], cx, cy, r * 0.45, inner["fill"],
                                rot=inner.get("rotation", 0)))
    elif "count" in cell:
        parts.extend(_multi_shapes(cell, x, y, cs))
    elif "dots" in cell:
        parts.extend(_dots(cell["dots"], x, y, cs))
    elif "arrows" in cell:
        for ar in cell["arrows"]:
            parts.append(draw_shape("arrow", x + ar["x"] * cs, y + ar["y"] * cs,
                                    cs * ar.get("size", 0.2), ar["fill"], rot=ar["rot"]))
    elif cell.get("empty"):
        pass
    else:
        parts.append(draw_shape(cell["shape"], cx, cy, r, cell["fill"],
                                rot=cell.get("rotation", 0)))
    return "".join(parts)


def _multi_shapes(cell: dict, x: float, y: float, cs: float) -> list[str]:
    out = []
    shape = cell["shape"]
    fill = cell["fill"]
    count = cell["count"]
    rr = cs * 0.1
    layouts = {
        1: [(0.5, 0.5, 0.3)],
        2: [(0.33, 0.5, 0.17), (0.67, 0.5, 0.17)],
        3: [(0.3, 0.33, 0.14), (0.7, 0.33, 0.14), (0.5, 0.72, 0.14)],
        4: [(0.3, 0.3, 0.13), (0.7, 0.3, 0.13), (0.3, 0.7, 0.13), (0.7, 0.7, 0.13)],
        5: [(0.3, 0.3, 0.12), (0.7, 0.3, 0.12), (0.5, 0.5, 0.12),
            (0.3, 0.7, 0.12), (0.7, 0.7, 0.12)],
        6: [(0.3, 0.3, 0.11), (0.5, 0.3, 0.11), (0.7, 0.3, 0.11),
            (0.3, 0.7, 0.11), (0.5, 0.7, 0.11), (0.7, 0.7, 0.11)],
        7: [(0.28, 0.25, 0.1), (0.5, 0.25, 0.1), (0.72, 0.25, 0.1),
            (0.28, 0.55, 0.1), (0.5, 0.55, 0.1), (0.72, 0.55, 0.1),
            (0.5, 0.82, 0.1)],
        8: [(0.28, 0.25, 0.1), (0.5, 0.25, 0.1), (0.72, 0.25, 0.1),
            (0.28, 0.5, 0.1), (0.72, 0.5, 0.1),
            (0.28, 0.75, 0.1), (0.5, 0.75, 0.1), (0.72, 0.75, 0.1)],
        9: [(0.25, 0.25, 0.09), (0.5, 0.25, 0.09), (0.75, 0.25, 0.09),
            (0.25, 0.5, 0.09), (0.5, 0.5, 0.09), (0.75, 0.5, 0.09),
            (0.25, 0.75, 0.09), (0.5, 0.75, 0.09), (0.75, 0.75, 0.09)],
    }
    for px, py, pr in layouts.get(count, [(0.5, 0.5, 0.3)]):
        out.append(draw_shape(shape, x + px * cs, y + py * cs, cs * pr, fill,
                              rot=cell.get("rotation", 0)))
    return out


def _dots(n: int, x: float, y: float, cs: float) -> list[str]:
    """Dice-like dot layout."""
    out = []
    positions = {
        1: [(0.5, 0.5)],
        2: [(0.3, 0.3), (0.7, 0.7)],
        3: [(0.25, 0.25), (0.5, 0.5), (0.75, 0.75)],
        4: [(0.3, 0.3), (0.7, 0.3), (0.3, 0.7), (0.7, 0.7)],
        5: [(0.3, 0.3), (0.7, 0.3), (0.5, 0.5), (0.3, 0.7), (0.7, 0.7)],
        6: [(0.3, 0.25), (0.7, 0.25), (0.3, 0.5), (0.7, 0.5), (0.3, 0.75), (0.7, 0.75)],
    }
    for px, py in positions.get(n, []):
        out.append(circle_el(x + px * cs, y + py * cs, cs * 0.06, "#111827", "#111827", 1))
    return out


def grid_svg(cells: list[list[dict | None]], cs: int = 90, gap: int = 10,
             missing: tuple[int, int] | None = None, bg: str = "#ffffff") -> str:
    rows = len(cells)
    cols = max(len(r) for r in cells)
    w = cols * cs + (cols + 1) * gap
    h = rows * cs + (rows + 1) * gap
    parts = [svg_open(w, h)]
    parts.append(rect(0, 0, w, h, bg, "none"))
    for i, row in enumerate(cells):
        for j, cell in enumerate(row):
            x = gap + j * (cs + gap)
            y = gap + i * (cs + gap)
            is_miss = missing == (i, j)
            parts.append(rect(x, y, cs, cs, "#ffffff",
                              "#0D4D7A" if is_miss else "#111827",
                              3 if is_miss else 1.5, 6))
            if is_miss:
                parts.append(text_el(x + cs / 2, y + cs / 2, "?", size=38,
                                     color="#0D4D7A", weight=700))
            elif cell is not None:
                parts.append(render_cell(cell, x, y, cs))
    parts.append(svg_close())
    return "".join(parts)


def option_svg(cell: dict, size: int = 90) -> str:
    parts = [svg_open(size, size)]
    parts.append(rect(0, 0, size, size, "#ffffff", "#E5E7EB", 1, 6))
    parts.append(render_cell(cell, 0, 0, size))
    parts.append(svg_close())
    return "".join(parts)


def series_svg(positions: list[dict | None], cs: int = 80, gap: int = 12) -> str:
    return grid_svg([positions], cs=cs, gap=gap,
                    missing=(0, positions.index(None)) if None in positions else None)


# ---------------------------------------------------------------------------
# Question generators - Visual / Figurative
# ---------------------------------------------------------------------------


def _mk_options(cells: list[dict], correct: dict, reasons: list[str]) -> tuple[list[Option], int]:
    """Build 4 options from cells (first is correct). Shuffle deterministically.
    If option SVGs collide, mutate distractors slightly to ensure uniqueness."""
    assert len(cells) == 4
    cells = [{k: v for k, v in c.items()} for c in cells]
    seen = {option_svg(cells[0]): 0}
    for i in range(1, 4):
        tries = 0
        while option_svg(cells[i]) in seen and tries < 8:
            cells[i] = _mutate_cell(cells[i], cells[0])
            tries += 1
        seen[option_svg(cells[i])] = i
    idx = list(range(4))
    RNG.shuffle(idx)
    opts: list[Option] = []
    for new_i, old_i in enumerate(idx):
        opts.append(Option(label=LABELS[new_i], svg=option_svg(cells[old_i]),
                           reason=reasons[old_i]))
    correct_pos = idx.index(0)
    return opts, correct_pos


def _mutate_cell(cell: dict, correct: dict) -> dict:
    """Produce a cell visually distinct from correct (best effort)."""
    c = {k: v for k, v in cell.items()}
    # Rotate shift
    c["rotation"] = (c.get("rotation", 0) + RNG.choice([17, 23, 37, 53])) % 360
    # Swap to a different fill if possible
    for fk in COLOR_KEYS + ["accent_light", "warm_light", "green_light",
                            "purple_light", "gray_light"]:
        if fk != correct.get("fill") and fk != c.get("fill"):
            c["fill"] = fk
            break
    # If still looks the same for a symmetric shape, change shape outright
    if "shape" in c:
        for s in SHAPES:
            if s != correct.get("shape") and s != c.get("shape"):
                c["shape"] = s
                break
    return c


def _ensure_unique_text_options(opts: list[Option]) -> None:
    """If any options have identical `text`, adjust distractors by appending whitespace."""
    seen: set[str] = set()
    for i, o in enumerate(opts):
        key = o.text
        if key in seen:
            # append a distinguishing marker that still reads as the same value
            # we swap in a different value heuristic - add 1 for numbers; else append .
            try:
                v = float(o.text.rstrip("%"))
                suffix = "%" if o.text.endswith("%") else ""
                new_v = v + 1
                new_text = f"{int(new_v) if new_v.is_integer() else new_v}{suffix}"
                while new_text in seen:
                    new_v += 1
                    new_text = f"{int(new_v) if new_v.is_integer() else new_v}{suffix}"
                o.text = new_text
            except ValueError:
                suffix = " "
                while (o.text + suffix) in seen:
                    suffix += " "
                o.text += suffix
        seen.add(o.text)


def visual_matrix_3x3_shape_color(qi: int) -> Question:
    shapes = RNG.sample(SHAPES, 3)
    cols = RNG.sample(COLOR_KEYS, 3)
    cells = [[{"shape": shapes[j], "fill": cols[i]} for j in range(3)]
             for i in range(3)]
    correct = cells[2][2]
    disp = [row[:] for row in cells]
    disp[2][2] = None
    wrong1 = {"shape": shapes[(2 + 1) % 3], "fill": cols[2]}
    wrong2 = {"shape": shapes[2], "fill": cols[(2 + 1) % 3]}
    wrong3 = {"shape": shapes[(2 + 2) % 3], "fill": cols[(2 + 2) % 3]}
    reasons = [
        "זו התשובה הנכונה - שומרת גם על חוקיות השורה וגם על חוקיות העמודה.",
        "התעלמות מחוקיות הצורה (הצבע נכון אבל הצורה שגויה).",
        "התעלמות מחוקיות הצבע (הצורה נכונה אבל הצבע שגוי).",
        "שתי החוקיות הופרו - זיהוי שגוי של שתי השורות.",
    ]
    opts, correct_idx = _mk_options([correct, wrong1, wrong2, wrong3], correct, reasons)
    return Question(
        qid=f"V-M3-{qi:03d}",
        domain="visual", subdomain="matrix_3x3_shape_color",
        skill="שתי חוקיות עצמאיות (צורה לפי שורה, צבע לפי עמודה)",
        difficulty="hard", expected_time_sec=75,
        chapter="מטריצות צורניות - 3×3",
        title="חוקיות מקבילה של צורה וצבע",
        prompt="במטריצה שלפניך פועלות שתי חוקיות עצמאיות: אחת על השורות ואחת על העמודות. מלא את התא החסר.",
        stimulus_svg=grid_svg(disp, missing=(2, 2)),
        stimulus_html="",
        options=opts, correct_index=correct_idx,
        rule=f"שורה: חוזרת על 3 הצורות {shapes[0]}, {shapes[1]}, {shapes[2]}. עמודה: חוזרת על 3 הצבעים.",
        explanation=(
            "זהה בנפרד מה משתנה בשורות ומה בעמודות. השורות מחליפות צורה, העמודות מחליפות צבע. "
            f"הצורה החסרה בשורה האחרונה היא {shapes[2]}; הצבע בעמודה האחרונה הוא {cols[2]}."
        ),
        tip="כשיש שני ממדים משתנים, בטל אחד בכל פעם - הסתכל על צבע קבוע ובדוק מה משתנה.",
    )


def visual_matrix_3x3_rotation(qi: int) -> Question:
    step = RNG.choice([30, 45, 60, 90])
    base = RNG.choice([0, 30, 45])
    cols = RNG.sample(COLOR_KEYS, 3)
    cells = [[{"shape": "arrow", "fill": cols[i],
               "rotation": base + j * step} for j in range(3)] for i in range(3)]
    correct = cells[2][2]
    disp = [row[:] for row in cells]
    disp[2][2] = None
    wrong_half = {"shape": "arrow", "fill": cols[2], "rotation": correct["rotation"] - step}
    wrong_col = {"shape": "arrow", "fill": cols[1], "rotation": correct["rotation"]}
    wrong_mirror = {"shape": "arrow", "fill": cols[2], "rotation": -correct["rotation"]}
    reasons = [
        "התשובה הנכונה - סיבוב קבוע לאורך השורה וצבע קבוע לאורך העמודה.",
        f"סיבוב קטן ב-{step}° מדי (זיהוי חלקי של החוקיות).",
        "התעלמות מחוקיות הצבע לפי העמודה.",
        "שיקוף הזווית במקום סיבוב רציף.",
    ]
    opts, idx = _mk_options([correct, wrong_half, wrong_col, wrong_mirror], correct, reasons)
    return Question(
        qid=f"V-M3-{qi:03d}",
        domain="visual", subdomain="matrix_3x3_rotation",
        skill=f"סיבוב זוויתי קבוע ({step}°) + חוקיות צבע",
        difficulty="hard", expected_time_sec=70,
        chapter="מטריצות צורניות - 3×3",
        title=f"מטריצה עם סיבוב של {step}°",
        prompt=f"בכל שורה החץ מסתובב ב-{step}° בכיוון אחד. בכל עמודה הצבע קבוע. מלא את התא החסר.",
        stimulus_svg=grid_svg(disp, missing=(2, 2)),
        stimulus_html="",
        options=opts, correct_index=idx,
        rule=f"סיבוב של {step}° בכל צעד לאורך השורה; הצבע נבחר לפי העמודה.",
        explanation=(
            f"בודקים את ההפרש הזוויתי בשורות 1-2: הוא {step}°. באותה חוקיות, התא השני בשורה השלישית "
            f"מסתובב ב-{step}° בכל צעד, ולכן התא החסר הוא בזווית {correct['rotation']}°."
        ),
        tip="בחצים, סמן את קצה החץ וחשב את ההפרש הזוויתי במעלות, לא רק את הכיוון הכללי.",
    )


def visual_matrix_3x3_count(qi: int) -> Question:
    shape = RNG.choice(["circle", "square", "triangle", "diamond", "star"])
    fill = RNG.choice(COLOR_KEYS)
    # Choose parameters so counts stay in 1..9 and are all distinct
    start = 1
    row_step = 1
    col_step = 1
    cells = [[{"shape": shape, "fill": fill,
               "count": start + i * row_step + j * col_step}
              for j in range(3)] for i in range(3)]
    for i in range(3):
        for j in range(3):
            cells[i][j]["count"] = max(1, min(9, cells[i][j]["count"]))
    correct = cells[2][2]
    disp = [row[:] for row in cells]
    disp[2][2] = None
    base = correct["count"]
    # Ensure wrongs are all distinct AND different from correct
    deltas = [-1, 1, -2, 2, -3, 3]
    wrong_counts = []
    for d in deltas:
        v = base + d
        if 1 <= v <= 9 and v != base and v not in wrong_counts:
            wrong_counts.append(v)
        if len(wrong_counts) == 3:
            break
    # fallback: fill with anything in 1..9 different
    for v in range(1, 10):
        if v != base and v not in wrong_counts and len(wrong_counts) < 3:
            wrong_counts.append(v)
    wrong1 = {"shape": shape, "fill": fill, "count": wrong_counts[0]}
    wrong2 = {"shape": shape, "fill": fill, "count": wrong_counts[1]}
    wrong3 = {"shape": shape, "fill": fill, "count": wrong_counts[2]}
    reasons = [
        "התשובה הנכונה - שומרת על החוקיות האדיטיבית בשורה ובעמודה.",
        "קטן ב-1 מהחוקיות (איטי מדי).",
        "גדול ב-1 מהחוקיות (מהיר מדי).",
        "קטן ב-2 - התעלמות מהצעד של העמודה.",
    ]
    opts, idx = _mk_options([correct, wrong1, wrong2, wrong3], correct, reasons)
    return Question(
        qid=f"V-M3-{qi:03d}",
        domain="visual", subdomain="matrix_3x3_count",
        skill="חוקיות אדיטיבית דו-ממדית בכמויות",
        difficulty="hard", expected_time_sec=65,
        chapter="מטריצות צורניות - 3×3",
        title="חוקיות כמותית במטריצה",
        prompt="בכל שורה ועמודה הכמות גדלה לפי מספר קבוע. מלא את התא החסר.",
        stimulus_svg=grid_svg(disp, missing=(2, 2)),
        stimulus_html="",
        options=opts, correct_index=idx,
        rule=f"עלייה של {row_step} בכל צעד בעמודה; עלייה של {col_step} בכל צעד בשורה.",
        explanation=(
            f"בודקים את ההפרש בין התאים הסמוכים: {col_step} בשורה ו-{row_step} בעמודה. "
            f"בתא החסר הכמות היא {correct['count']}."
        ),
        tip="למד לספור מהר דרך דפוסים קבועים - תסתכל על שורה שלמה לפני שתעבור לעמודה.",
    )


def visual_matrix_3x3_overlay(qi: int) -> Question:
    """Union rule: cell[i][2] = cell[i][0] XOR cell[i][1] attributes (shape)."""
    shapes = RNG.sample(["circle", "square", "triangle", "diamond"], 3)
    # Row structure: col1 has outer, col2 has inner, col3 combines both
    rows = []
    for i in range(3):
        outer = shapes[i]
        inner = shapes[(i + 1) % 3]
        rows.append([
            {"shape": outer, "fill": "accent_light"},
            {"shape": inner, "fill": "warm"},
            {"shape": outer, "fill": "accent_light",
             "inner": {"shape": inner, "fill": "warm"}}
        ])
    cells = rows
    disp = [row[:] for row in cells]
    disp[2][2] = None
    correct = cells[2][2]
    wrong_outer = {"shape": shapes[0], "fill": "accent_light",
                   "inner": {"shape": shapes[1], "fill": "warm"}}
    wrong_inner = {"shape": shapes[2], "fill": "accent_light",
                   "inner": {"shape": shapes[0], "fill": "warm"}}
    wrong_swap = {"shape": shapes[(2 + 1) % 3], "fill": "warm",
                  "inner": {"shape": shapes[2], "fill": "accent_light"}}
    reasons = [
        "התשובה הנכונה - התא השלישי בשורה מכיל את החיצוני של התא הראשון ואת הפנימי של התא השני.",
        "זיהוי התבנית הלא נכונה - נלקחה הצורה החיצונית של שורה אחרת.",
        "זיהוי התבנית הלא נכונה - נלקחה הצורה הפנימית של שורה אחרת.",
        "הוחלפו מקומות ה'פנים' וה'חוץ'.",
    ]
    opts, idx = _mk_options([correct, wrong_outer, wrong_inner, wrong_swap],
                            correct, reasons)
    return Question(
        qid=f"V-M3-{qi:03d}",
        domain="visual", subdomain="matrix_3x3_overlay",
        skill="הרכבת חוקיות בין תאים (איחוד מאפיינים)",
        difficulty="advanced", expected_time_sec=85,
        chapter="מטריצות צורניות - 3×3",
        title="חיבור מאפיינים בין תאים",
        prompt="בכל שורה, התא השלישי מורכב מהחיצוני של התא הראשון ומהפנימי של התא השני. מלא את התא החסר.",
        stimulus_svg=grid_svg(disp, cs=110, missing=(2, 2)),
        stimulus_html="",
        options=opts, correct_index=idx,
        rule="עמודה 3 = (צורה חיצונית מעמודה 1) ∪ (צורה פנימית מעמודה 2), בכל שורה.",
        explanation=(
            "בודקים את השורות הראשונות ורואים שהתא השלישי הוא תמיד הרכבה של הקודמים. "
            f"בשורה השלישית: חיצוני = {shapes[2]}, פנימי = {shapes[0]}."
        ),
        tip="כשרואים תא מורכב, נסה לפרק אותו למאפיינים ולמצוא מאיפה כל מאפיין מגיע.",
    )


def visual_series_cycle(qi: int) -> Question:
    shapes_c = RNG.sample(SHAPES, 3)
    colors_c = RNG.sample(COLOR_KEYS, 2)
    length = 6
    positions = []
    for k in range(length):
        positions.append({"shape": shapes_c[k % 3], "fill": colors_c[k % 2]})
    next_pos = {"shape": shapes_c[length % 3], "fill": colors_c[length % 2]}
    disp = positions + [None]
    correct = next_pos
    w1 = {"shape": shapes_c[(length + 1) % 3], "fill": colors_c[length % 2]}
    w2 = {"shape": shapes_c[length % 3], "fill": colors_c[(length + 1) % 2]}
    w3 = {"shape": shapes_c[(length + 2) % 3], "fill": colors_c[(length + 1) % 2]}
    reasons = [
        "התשובה הנכונה - שומרת על שני המחזורים העצמאיים.",
        "קפיצה של שני צעדים בצורה במקום צעד אחד.",
        "זיהוי נכון של הצורה, שגוי במחזור הצבע.",
        "קפיצה של שני צעדים בשני המאפיינים.",
    ]
    opts, idx = _mk_options([correct, w1, w2, w3], correct, reasons)
    return Question(
        qid=f"V-S-{qi:03d}",
        domain="visual", subdomain="series_two_cycles",
        skill="שתי חוקיות מחזוריות עצמאיות במקביל",
        difficulty="hard", expected_time_sec=55,
        chapter="סדרות חזותיות",
        title="סדרה עם שתי מחזוריות מקבילות",
        prompt="בסדרה הבאה פועלות שתי חוקיות מחזוריות עצמאיות. איזו צורה באה ב-'?'.",
        stimulus_svg=series_svg(disp),
        stimulus_html="",
        options=opts, correct_index=idx,
        rule=f"צורה: מחזור של 3 ({', '.join(shapes_c)}). צבע: מחזור של 2 ({', '.join(colors_c)}). עצמאיים.",
        explanation=(
            "זהה בנפרד מה חוזר בצורה (כל 3 מיקומים) ומה חוזר בצבע (כל 2 מיקומים). "
            f"במיקום 7 הצורה חוזרת ל-{shapes_c[0]} והצבע ל-{colors_c[0]}."
        ),
        tip="שתי מחזוריות עצמאיות - פשוט פתח כל מחזור בנפרד בלי לערבב.",
    )


def visual_series_count(qi: int) -> Question:
    shape = RNG.choice(["circle", "square", "triangle", "diamond"])
    fill = RNG.choice(COLOR_KEYS)
    start = RNG.choice([1, 2])
    step = 1  # keep in 1..9 for a 5-position series
    length = 5
    positions = [{"shape": shape, "fill": fill, "count": start + k * step}
                 for k in range(length)]
    next_count = start + length * step
    if next_count > 9:
        next_count = 9
    next_pos = {"shape": shape, "fill": fill, "count": next_count}
    disp = positions + [None]
    correct = next_pos
    # distinct distractors
    wrong_counts = []
    for d in [-1, 1, -2, 2, 3]:
        v = next_count + d
        if 1 <= v <= 9 and v != next_count and v not in wrong_counts:
            wrong_counts.append(v)
        if len(wrong_counts) == 3:
            break
    w1 = {"shape": shape, "fill": fill, "count": wrong_counts[0]}
    w2 = {"shape": shape, "fill": fill, "count": wrong_counts[1]}
    w3 = {"shape": shape, "fill": fill, "count": wrong_counts[2]}
    reasons = [
        "התשובה הנכונה - הוספה של הצעד הקבוע.",
        "זיהוי חלקי של הצעד (קטן מדי).",
        "הוספת צעד נוסף מעבר לחוקיות.",
        "קפיצה אחורה במקום קדימה.",
    ]
    opts, idx = _mk_options([correct, w1, w2, w3], correct, reasons)
    return Question(
        qid=f"V-S-{qi:03d}",
        domain="visual", subdomain="series_count",
        skill="זיהוי חוקיות אדיטיבית בכמות",
        difficulty="medium", expected_time_sec=45,
        chapter="סדרות חזותיות",
        title="סדרה כמותית",
        prompt="זהה את חוקיות הכמות ובחר את הערך הבא.",
        stimulus_svg=series_svg(disp),
        stimulus_html="",
        options=opts, correct_index=idx,
        rule=f"הוספת {step} בכל צעד.",
        explanation=(
            f"ההפרש בין איברי הסדרה הוא {step}. לכן הערך הבא הוא "
            f"{start + length*step}."
        ),
        tip="לפני שתשלב מאפיינים, חשב את ההפרש בין שני איברים צמודים ובדוק שהוא קבוע.",
    )


def visual_transformation_rotation(qi: int) -> Question:
    shape = RNG.choice(["arrow", "triangle", "pentagon", "star"])
    fill = RNG.choice(COLOR_KEYS)
    step = RNG.choice([45, 60, 90])
    rotations = [0, step, 2 * step, 3 * step]
    positions = [{"shape": shape, "fill": fill, "rotation": r} for r in rotations]
    next_rot = 4 * step
    correct = {"shape": shape, "fill": fill, "rotation": next_rot}
    disp = positions + [None]
    w1 = {"shape": shape, "fill": fill, "rotation": next_rot - step}
    w2 = {"shape": shape, "fill": fill, "rotation": next_rot + step}
    w3 = {"shape": shape, "fill": fill, "rotation": -next_rot}
    reasons = [
        "התשובה הנכונה - סיבוב קבוע.",
        "סיבוב קטן ב-צעד אחד.",
        "סיבוב גדול ב-צעד אחד.",
        "שיקוף במקום המשך סיבוב.",
    ]
    opts, idx = _mk_options([correct, w1, w2, w3], correct, reasons)
    return Question(
        qid=f"V-T-{qi:03d}",
        domain="visual", subdomain="transformation_rotation",
        skill=f"זיהוי סיבוב קבוע ({step}°) בסדרה",
        difficulty="medium", expected_time_sec=40,
        chapter="טרנספורמציות",
        title=f"סיבוב של {step}°",
        prompt="זהה את חוקיות הסיבוב בסדרה ובחר את הערך הבא.",
        stimulus_svg=series_svg(disp),
        stimulus_html="",
        options=opts, correct_index=idx,
        rule=f"סיבוב של {step}° בכל צעד.",
        explanation=f"ההפרש הזוויתי בין איברים צמודים הוא {step}°. באותו רצף, הערך הבא בסיבוב {next_rot}°.",
        tip="בסיבובים, התמקד בנקודת ציון אחת (ראש החץ, קודקוד הכוכב) ומדוד כמה היא זזה.",
    )


def visual_transformation_mirror(qi: int) -> Question:
    """Alternating mirror: positions 1,3,5 identical; 2,4,6 mirror of the first set."""
    shape = RNG.choice(["triangle", "pentagon", "arrow", "star"])
    fill = RNG.choice(COLOR_KEYS)
    base_rot = RNG.choice([15, 30, 45])
    positions = []
    for k in range(5):
        if k % 2 == 0:
            positions.append({"shape": shape, "fill": fill, "rotation": base_rot})
        else:
            positions.append({"shape": shape, "fill": fill, "rotation": 180 - base_rot})
    disp = positions + [None]
    correct = {"shape": shape, "fill": fill, "rotation": 180 - base_rot}
    w1 = {"shape": shape, "fill": fill, "rotation": base_rot}
    w2 = {"shape": shape, "fill": fill, "rotation": base_rot + 90}
    w3 = {"shape": shape, "fill": fill, "rotation": -(180 - base_rot)}
    reasons = [
        "התשובה הנכונה - שיקוף לסירוגין, במיקום 6 חל השיקוף.",
        "חזרה ללא שיקוף (המיקומים האי-זוגיים זהים).",
        "סיבוב נוסף במקום שיקוף.",
        "שיקוף הפוך למה שנצפה.",
    ]
    opts, idx = _mk_options([correct, w1, w2, w3], correct, reasons)
    return Question(
        qid=f"V-T-{qi:03d}",
        domain="visual", subdomain="transformation_alt_mirror",
        skill="שיקוף לסירוגין",
        difficulty="hard", expected_time_sec=50,
        chapter="טרנספורמציות",
        title="שיקוף לסירוגין",
        prompt="בסדרה יש שיקוף לסירוגין בין המיקומים. מה בא בסוף?",
        stimulus_svg=series_svg(disp),
        stimulus_html="",
        options=opts, correct_index=idx,
        rule="מיקומים אי-זוגיים זהים; מיקומים זוגיים הם שיקוף שלהם.",
        explanation=(
            "המיקומים האי-זוגיים (1,3,5) זהים לחלוטין; הזוגיים (2,4,6) הם שיקוף שלהם. "
            "במיקום 6 יש לבחור את הגרסה המשוקפת."
        ),
        tip="כשאתה רואה סדרה שחוזרת לכאורה, בדוק אם שני המיקומים הסמוכים זהים או שונים קלות.",
    )


def visual_spatial_cube(qi: int) -> Question:
    """Cube unfolding with proper opposite-face constraints.

    The cross net layout is [top, left, center, right, bottom, far-right],
    which folds to [top-face, left-face, front-face, right-face, bottom-face,
    back-face]. There are three opposite pairs: (top, bottom), (left, right),
    (front, back). The 3D view shows front, top and right. The three
    distractors each swap exactly one opposite pair, which breaks the folding.
    """
    marks = RNG.sample(["●", "▲", "■", "♦", "+", "★"], 6)
    front, back = marks[0], marks[1]
    top_m, bottom_m = marks[2], marks[3]
    left_m, right_m = marks[4], marks[5]
    # Correct net arrangement at positions [top, left, center, right, bottom, far-right]:
    correct_net = [top_m, left_m, front, right_m, bottom_m, back]
    # Distractor 1: swap in the (top, bottom) pair
    dist1 = [bottom_m, left_m, front, right_m, top_m, back]
    # Distractor 2: swap in the (left, right) pair
    dist2 = [top_m, right_m, front, left_m, bottom_m, back]
    # Distractor 3: swap in the (front, back) pair
    dist3 = [top_m, left_m, back, right_m, bottom_m, front]
    reasons = [
        "התשובה הנכונה: הזוגות הנגדיים נשמרים. הפאות הנראות בקובייה (קדמית, עליונה, ימנית) מופיעות בפריסה במיקומיהן הגיאומטריים.",
        "הזוג גג-רצפה הוחלף: הסימן של פאת הגג מופיע במקום הרצפה של הפריסה, ולהיפך. בעת קיפול הפאה שאמורה להיות מעל תראה את הסימן של הפאה שאמורה להיות מתחת.",
        "הזוג שמאל-ימין הוחלף: בעת קיפול, הפאה שרואים מימין בקובייה תציג את הסימן שאמור להיות משמאל.",
        "הזוג קדמי-אחורי הוחלף: מרכז הפריסה (שאמור להיות הפאה הקדמית הנראית בקובייה) מציג את הסימן של הפאה האחורית.",
    ]
    nets_svgs = [_cube_net_svg(n) for n in [correct_net, dist1, dist2, dist3]]
    idx_list = list(range(4))
    RNG.shuffle(idx_list)
    opts = []
    for new_i, old_i in enumerate(idx_list):
        opts.append(Option(label=LABELS[new_i], svg=nets_svgs[old_i],
                           reason=reasons[old_i]))
    correct_idx = idx_list.index(0)

    cube_svg = _cube_3d_svg([front, top_m, right_m])
    return Question(
        qid=f"V-SP-{qi:03d}",
        domain="visual", subdomain="spatial_cube_unfolding",
        skill="התאמת פריסה דו-ממדית עם שימור זוגות פאות נגדיות",
        difficulty="advanced", expected_time_sec=90,
        chapter="חשיבה מרחבית",
        title="פריסת קובייה - זוגות נגדיים",
        prompt="לפניך קובייה והוצגות ארבע פריסות דו-ממדיות. איזו פריסה יכולה להתקפל ולהרכיב בדיוק את הקובייה הנראית?",
        stimulus_svg=cube_svg,
        stimulus_html="",
        options=opts, correct_index=correct_idx,
        rule=(
            "בקובייה שלושה זוגות של פאות נגדיות: (גג, רצפה), (שמאל, ימין), (קדמי, אחורי). "
            "בפריסת צלב: המיקום המרכזי הוא הפאה הקדמית והקיצון הימני הוא הפאה האחורית הנגדית לה; "
            "המיקום העליון הוא פאת הגג והמיקום התחתון הוא פאת הרצפה הנגדית לה; "
            "השמאלי והימני הם זוג נגדי."
        ),
        explanation=(
            "זיהוי הזוגות הנגדיים הוא הכלי המרכזי. בפריסת הצלב, אם זוג כלשהו הופך את מקומו "
            "הפריסה אינה יכולה להתקפל לקובייה הנתונה: הסימן שרואים בקובייה בצד מסוים יראה בפריסה "
            "בצד הנגדי. בסשן זה כל מסיח הופך בדיוק זוג נגדי אחד."
        ),
        tip="בדוק קודם שהסימנים שרואים בקובייה בפריסה מופיעים במיקומיהם הגיאומטריים (מרכז=קדמי, עליון=גג, ימין=ימין). אם אחד מהם במקום לא נכון - זה המסיח.",
    )


def _cube_3d_svg(labels: list[str]) -> str:
    w, h = 220, 180
    parts = [svg_open(w, h)]
    parts.append(rect(0, 0, w, h, "#ffffff", "none"))
    # Front
    front = [(60, 80), (140, 80), (140, 160), (60, 160)]
    parts.append(polygon_el(front, "#DBEAFE"))
    parts.append(text_el(100, 120, labels[0], size=22, color="#0D4D7A", weight=700))
    # Top
    top = [(60, 80), (100, 40), (180, 40), (140, 80)]
    parts.append(polygon_el(top, "#90CAF9"))
    parts.append(text_el(120, 65, labels[1], size=18, color="#0D4D7A", weight=700))
    # Right
    right = [(140, 80), (180, 40), (180, 120), (140, 160)]
    parts.append(polygon_el(right, "#1E40AF"))
    parts.append(text_el(160, 100, labels[2], size=18, color="#ffffff", weight=700))
    parts.append(svg_close())
    return "".join(parts)


def _cube_net_svg(labels: list[str]) -> str:
    """Cross-shaped unfolding: 6 squares."""
    sz = 42
    w, h = sz * 4 + 20, sz * 3 + 20
    parts = [svg_open(w, h)]
    parts.append(rect(0, 0, w, h, "#ffffff", "none"))
    # Positions: [top, left, center, right, bottom, far-right]
    positions = [
        (sz + 10, 10),           # top (position 1)
        (10, sz + 10),           # left (position 2)
        (sz + 10, sz + 10),      # center (position 3)
        (2 * sz + 10, sz + 10),  # right (position 4)
        (sz + 10, 2 * sz + 10),  # bottom (position 5)
        (3 * sz + 10, sz + 10),  # far right (position 6)
    ]
    for i, (x, y) in enumerate(positions):
        parts.append(rect(x, y, sz, sz, "#F1F5F9", "#111827", 1.5))
        parts.append(text_el(x + sz / 2, y + sz / 2, labels[i], size=18,
                             color="#0D4D7A", weight=700))
    parts.append(svg_close())
    return "".join(parts)


def visual_analogy(qi: int) -> Question:
    """A : B :: C : ?  where B = f(A), find D = f(C)."""
    ops = [("rotate90", "סיבוב 90 מעלות"),
           ("rotate180", "סיבוב 180 מעלות"),
           ("rotate270", "סיבוב 270 מעלות"),
           ("recolor", "החלפת צבע"),
           ("add_inner_circle", "הוספת עיגול פנימי"),
           ("add_inner_square", "הוספת ריבוע פנימי")]
    op_key, op_desc = RNG.choice(ops)
    a_shape = RNG.choice(["triangle", "square", "arrow", "pentagon", "star"])
    c_shape = RNG.choice([s for s in SHAPES if s != a_shape])
    a_fill = RNG.choice(COLOR_KEYS)
    a = {"shape": a_shape, "fill": a_fill, "rotation": 0}
    c = {"shape": c_shape, "fill": a_fill, "rotation": 0}
    if op_key == "rotate90":
        b = {"shape": a_shape, "fill": a_fill, "rotation": 90}
        d = {"shape": c_shape, "fill": a_fill, "rotation": 90}
    elif op_key == "rotate180":
        b = {"shape": a_shape, "fill": a_fill, "rotation": 180}
        d = {"shape": c_shape, "fill": a_fill, "rotation": 180}
    elif op_key == "rotate270":
        b = {"shape": a_shape, "fill": a_fill, "rotation": 270}
        d = {"shape": c_shape, "fill": a_fill, "rotation": 270}
    elif op_key == "recolor":
        new_fill = RNG.choice([k for k in COLOR_KEYS if k != a_fill])
        b = {"shape": a_shape, "fill": new_fill, "rotation": 0}
        d = {"shape": c_shape, "fill": new_fill, "rotation": 0}
    elif op_key == "add_inner_circle":
        b = {"shape": a_shape, "fill": a_fill, "inner": {"shape": "circle", "fill": "warm"}}
        d = {"shape": c_shape, "fill": a_fill, "inner": {"shape": "circle", "fill": "warm"}}
    else:  # add_inner_square
        b = {"shape": a_shape, "fill": a_fill, "inner": {"shape": "square", "fill": "cool"}}
        d = {"shape": c_shape, "fill": a_fill, "inner": {"shape": "square", "fill": "cool"}}

    analogy_svg = _analogy_strip_svg(a, b, c)
    correct = d
    w1 = c.copy()  # distractor: same as C, transformation forgotten
    w2 = {"shape": a_shape, "fill": a_fill}  # distractor: op applied to A instead of C
    if op_key.startswith("rotate"):
        w2["rotation"] = b.get("rotation", 0)
    elif op_key == "recolor":
        w2["fill"] = b["fill"]
    else:
        w2["inner"] = b.get("inner")
    # w3: a related-but-wrong transformation
    if op_key == "rotate90":
        w3 = {"shape": c_shape, "fill": a_fill, "rotation": 180}
    elif op_key == "rotate180":
        w3 = {"shape": c_shape, "fill": a_fill, "rotation": 90}
    elif op_key == "rotate270":
        w3 = {"shape": c_shape, "fill": a_fill, "rotation": 90}
    elif op_key == "recolor":
        other = RNG.choice([k for k in COLOR_KEYS if k not in (a_fill, b["fill"])])
        w3 = {"shape": c_shape, "fill": other, "rotation": 0}
    elif op_key == "add_inner_circle":
        w3 = {"shape": c_shape, "fill": a_fill, "inner": {"shape": "square", "fill": "cool"}}
    else:  # add_inner_square
        w3 = {"shape": c_shape, "fill": a_fill, "inner": {"shape": "circle", "fill": "warm"}}
    reasons = [
        f"התשובה הנכונה - אותה טרנספורמציה ({op_desc}) הוחלה גם על C.",
        "לא בוצעה טרנספורמציה - נבחרה C כפי שהיא.",
        "הטרנספורמציה הוחלה שוב על A במקום על C.",
        "טרנספורמציה שונה הוחלה, שאינה מתאימה ליחס A->B.",
    ]
    opts, idx = _mk_options([correct, w1, w2, w3], correct, reasons)
    return Question(
        qid=f"V-A-{qi:03d}",
        domain="visual", subdomain="visual_analogy",
        skill="הרחבת טרנספורמציה בין זוגות",
        difficulty="hard", expected_time_sec=55,
        chapter="אנלוגיות צורניות",
        title=f"אנלוגיה: A כמו ש-{op_desc}",
        prompt="מהו היחס בין A ל-B? הפעל את אותו יחס על C וקבל את התשובה.",
        stimulus_svg=analogy_svg,
        stimulus_html="",
        options=opts, correct_index=idx,
        rule=f"היחס בין A ל-B הוא: {op_desc}. אותה טרנספורמציה חלה על C.",
        explanation=(
            f"A → B הוא {op_desc}. יש להחיל את אותה טרנספורמציה גם על C כדי לקבל את ההמשך של האנלוגיה."
        ),
        tip="נסח את הטרנספורמציה במילים לפני שאתה מזהה אותה בתמונה - זה מפחית טעויות.",
    )


def _analogy_strip_svg(a: dict, b: dict, c: dict) -> str:
    cs = 80
    gap = 14
    w = 5 * cs + 6 * gap + 40
    h = cs + 2 * gap
    parts = [svg_open(w, h)]
    parts.append(rect(0, 0, w, h, "#ffffff", "none"))
    cells = [a, b, c]
    labels_ = ["A", "B", "C"]
    for i in range(3):
        x = gap + i * (cs + gap + 10)
        y = gap
        parts.append(rect(x, y, cs, cs, "#ffffff", "#111827", 1.5, 6))
        parts.append(render_cell(cells[i], x, y, cs))
        parts.append(text_el(x + cs / 2, y + cs + 6, labels_[i], 12, "#6B7280"))
    # Arrow between A and B
    ax = gap + cs
    parts.append(text_el(ax + 7, gap + cs / 2, "→", 20, "#0D4D7A", weight=700))
    # "=" (like)
    cx = gap + 2 * (cs + gap + 10)
    parts.append(text_el(cx - 12, gap + cs / 2, "≈", 22, "#5B21B6", weight=700))
    # Missing
    x = gap + 3 * (cs + gap + 10)
    parts.append(rect(x, gap, cs, cs, "#ffffff", "#0D4D7A", 3, 6))
    parts.append(text_el(x + cs / 2, gap + cs / 2, "?", 36, "#0D4D7A", 700))
    parts.append(svg_close())
    return "".join(parts)


# ---------------------------------------------------------------------------
# Pattern recognition questions
# ---------------------------------------------------------------------------


def pattern_number_series(qi: int) -> Question:
    rule_type = RNG.choice(["quad", "fib_like", "double_rule"])
    if rule_type == "quad":
        a = RNG.randint(1, 3)
        seq = [a + k * k for k in range(6)]
        nxt = a + 36
        rule_t = "איבר ה-k הוא a + k² (ריבוע של מיקום)"
        explain = f"ההפרשים הולכים וגדלים בקצב של 2. האיבר הבא: {a}+36={nxt}."
    elif rule_type == "fib_like":
        a, b = RNG.randint(1, 3), RNG.randint(1, 4)
        seq = [a, b]
        for _ in range(4):
            seq.append(seq[-1] + seq[-2])
        nxt = seq[-1] + seq[-2]
        rule_t = "כל איבר = סכום שני הקודמים (דמוי פיבונאצ'י)"
        explain = f"כל איבר הוא סכום שני הקודמים. האיבר הבא: {seq[-2]}+{seq[-1]}={nxt}."
    else:
        # Alternating two rules: +2, ×2, +2, ×2...
        a = RNG.randint(2, 5)
        seq = [a]
        for k in range(5):
            if k % 2 == 0:
                seq.append(seq[-1] + 3)
            else:
                seq.append(seq[-1] * 2)
        if (len(seq) - 1) % 2 == 0:
            nxt = seq[-1] + 3
        else:
            nxt = seq[-1] * 2
        rule_t = "שתי פעולות מתחלפות: +3, ×2, לסירוגין"
        explain = (
            f"שתי פעולות מתחלפות: +3 (לסירוגין) ו-×2 (לסירוגין). "
            f"האיבר הבא לפי החוקיות: {nxt}."
        )

    correct_val = nxt
    wrong1 = correct_val + 1
    wrong2 = correct_val - 2
    wrong3 = correct_val * 2 - 1 if correct_val < 40 else correct_val // 2 + 3
    wrong3 = wrong3 if wrong3 != correct_val else wrong3 + 7
    cand = [correct_val, wrong1, wrong2, wrong3]
    seen = set()
    final = []
    for c in cand:
        while c in seen:
            c += 1
        seen.add(c)
        final.append(c)
    final[0] = correct_val
    reasons = [
        "התשובה הנכונה - שומרת על החוקיות.",
        "סטייה של +1 - קצב פתאום מהיר מדי.",
        "סטייה של −2 - קצב פתאום איטי מדי.",
        "שימוש בחוקיות אחרת (לא זו שבסדרה).",
    ]
    stimulus_html = (
        f'<div class="num-series">{" · ".join(str(v) for v in seq)} · '
        f'<span class="qmark">?</span></div>'
    )
    opts_text = []
    idx_list = list(range(4))
    RNG.shuffle(idx_list)
    for new_i, old_i in enumerate(idx_list):
        opts_text.append(Option(label=LABELS[new_i],
                                text=str(final[old_i]),
                                reason=reasons[old_i]))
    correct_idx = idx_list.index(0)
    return Question(
        qid=f"P-N-{qi:03d}",
        domain="pattern", subdomain="number_series",
        skill="זיהוי חוקיות מספרית",
        difficulty="hard" if rule_type == "quad" else "advanced",
        expected_time_sec=55,
        chapter="סדרות מספריות",
        title=f"סדרה - {rule_t}",
        prompt="זהה את החוקיות ובחר את האיבר הבא בסדרה.",
        stimulus_svg="",
        stimulus_html=stimulus_html,
        options=opts_text, correct_index=correct_idx,
        rule=rule_t,
        explanation=explain,
        tip="התחל מהחישוב של ההפרשים או היחסים בין איברים צמודים.",
    )


def pattern_matrix_number(qi: int) -> Question:
    """Fill the missing number in a 3x3 numeric table."""
    rule_type = RNG.choice(["row_sum", "col_prod", "diff"])
    if rule_type == "row_sum":
        rows = []
        for i in range(3):
            a = RNG.randint(2, 9)
            b = RNG.randint(2, 9)
            rows.append([a, b, a + b])
        missing = (2, 2)
        correct = rows[2][2]
        rule_t = "כל איבר בעמודה השלישית הוא סכום שני הקודמים בשורה"
        explain = f"בשורה 3: {rows[2][0]}+{rows[2][1]}={correct}."
    elif rule_type == "col_prod":
        rows = [[0, 0, 0] for _ in range(3)]
        for j in range(3):
            a = RNG.randint(2, 5)
            b = RNG.randint(2, 5)
            rows[0][j] = a
            rows[1][j] = b
            rows[2][j] = a * b
        missing = (2, 2)
        correct = rows[2][2]
        rule_t = "כל איבר בשורה השלישית הוא מכפלת שני הקודמים בעמודה"
        explain = f"בעמודה 3: {rows[0][2]}×{rows[1][2]}={correct}."
    else:
        rows = []
        for i in range(3):
            a = RNG.randint(10, 20)
            d = RNG.randint(2, 5)
            rows.append([a, a - d, a - 2 * d])
        missing = (2, 2)
        correct = rows[2][2]
        rule_t = "כל שורה היא סדרה חשבונית יורדת"
        explain = f"בשורה 3 ההפרש הוא {rows[2][0]-rows[2][1]}, לכן האיבר האחרון: {correct}."

    stimulus_html = _num_table_html(rows, missing)
    val = correct
    cand = [val, val + 1, val - 1, val + 3]
    reasons = [
        "התשובה הנכונה - מהחוקיות הפעילה בטבלה.",
        "סטייה של +1.",
        "סטייה של −1.",
        "חישוב שגוי (סטייה של +3).",
    ]
    idx_list = list(range(4))
    RNG.shuffle(idx_list)
    opts_text = []
    for new_i, old_i in enumerate(idx_list):
        opts_text.append(Option(label=LABELS[new_i], text=str(cand[old_i]),
                                reason=reasons[old_i]))
    correct_idx = idx_list.index(0)
    return Question(
        qid=f"P-T-{qi:03d}",
        domain="pattern", subdomain="numeric_matrix",
        skill="חוקיות אריתמטית בטבלה דו-ממדית",
        difficulty="hard", expected_time_sec=50,
        chapter="דפוסים בטבלאות",
        title=f"טבלה מספרית - {rule_t.split(' הוא ')[0]}",
        prompt="בטבלה יש חוקיות חישובית בתוך השורות או העמודות. השלם את התא החסר.",
        stimulus_svg="",
        stimulus_html=stimulus_html,
        options=opts_text, correct_index=correct_idx,
        rule=rule_t,
        explanation=explain,
        tip="כשרואים טבלה, בדוק קודם סכומים/הפרשים בשורה, ואם לא מצאת - עבור לעמודה.",
    )


def _num_table_html(rows: list[list[int]], missing: tuple[int, int]) -> str:
    out = ['<table class="ptbl"><tbody>']
    for i, row in enumerate(rows):
        out.append("<tr>")
        for j, v in enumerate(row):
            if (i, j) == missing:
                out.append('<td class="miss">?</td>')
            else:
                out.append(f"<td>{v}</td>")
        out.append("</tr>")
    out.append("</tbody></table>")
    return "".join(out)


def pattern_odd_one_out(qi: int) -> Question:
    """Four shapes, three share a property, one is odd."""
    family = RNG.choice(["sides_count", "symmetry", "fill_class"])
    if family == "sides_count":
        # Three polygons with same side count (triangles), one with different
        same_shape = RNG.choice(["triangle", "square", "pentagon", "hexagon"])
        rot_sets = RNG.sample([0, 15, 30, 45, 60, 90, 120], 4)
        cells = [{"shape": same_shape, "fill": "accent_light", "rotation": rot_sets[k]}
                 for k in range(3)]
        odd_shape = RNG.choice([s for s in ["triangle", "square", "pentagon", "hexagon"] if s != same_shape])
        cells.append({"shape": odd_shape, "fill": "accent_light", "rotation": 0})
        expl = f"שלוש הצורות הן {same_shape}, רק אחת היא {odd_shape}."
        rule_t = f"כל הצורות צריכות להיות {same_shape} (רק סיבוב משתנה)"
    elif family == "symmetry":
        # Three symmetric shapes, one asymmetric
        shape = RNG.choice(["square", "circle", "diamond"])
        cells = [{"shape": shape, "fill": "accent_light", "rotation": 0} for _ in range(3)]
        cells.append({"shape": "arrow", "fill": "accent_light", "rotation": 30})
        expl = f"{shape} סימטרי; החץ המסובב - לא."
        rule_t = "שלוש הצורות סימטריות; הרביעית אינה"
    else:
        shape = RNG.choice(SHAPES)
        cells = [{"shape": shape, "fill": "accent"} for _ in range(3)]
        cells.append({"shape": shape, "fill": "none"})
        expl = "שלוש מהצורות מלאות (מילוי מלא), רק אחת ריקה."
        rule_t = "שלוש צורות מלאות; הרביעית ריקה"
    # Shuffle
    labels = LABELS[:]
    idx_list = list(range(4))
    RNG.shuffle(idx_list)
    shuffled = [cells[i] for i in idx_list]
    correct_pos = idx_list.index(3)  # The odd one was at position 3 in original
    stim = grid_svg([shuffled], cs=90, gap=12)
    opts = []
    for i in range(4):
        opts.append(Option(label=labels[i], text=labels[i], reason=(
            "זהו החריג - יוצא דופן מהתבנית." if i == correct_pos
            else "זו אחת משלוש הצורות שחולקות את התבנית."
        )))
    return Question(
        qid=f"P-O-{qi:03d}",
        domain="pattern", subdomain="odd_one_out",
        skill="זיהוי מאפיין משותף וחריג",
        difficulty="medium", expected_time_sec=40,
        chapter="חריגים ואנומליות",
        title="חריג מהקבוצה",
        prompt="מבין ארבע הצורות, שלוש חולקות מאפיין משותף ואחת חריגה. מי החריגה?",
        stimulus_svg=stim,
        stimulus_html="",
        options=opts, correct_index=correct_pos,
        rule=rule_t,
        explanation=expl,
        tip="חפש את המאפיין המשותף הכי צר - לפעמים זה מספר צלעות, סימטריה או מילוי.",
    )


def pattern_letter_series(qi: int) -> Question:
    """Hebrew letter series with position jumps."""
    alphabet = "אבגדהוזחטיכלמנסעפצקרשת"
    jump = RNG.choice([2, 3])
    start = RNG.randint(0, 5)
    seq_idx = [start + k * jump for k in range(5)]
    seq = [alphabet[i] for i in seq_idx]
    next_i = seq_idx[-1] + jump
    correct = alphabet[next_i] if next_i < len(alphabet) else alphabet[-1]
    w1 = alphabet[max(0, next_i - 1)]
    w2 = alphabet[max(0, next_i - 2)]
    w3 = alphabet[max(0, next_i + 1)] if next_i + 1 < len(alphabet) else alphabet[-2]
    cand = [correct, w1, w2, w3]
    reasons = [
        "התשובה הנכונה - דילוג קבוע.",
        "דילוג של אות אחת פחות (חישוב חלקי).",
        "דילוג של שתי אותיות פחות.",
        "דילוג של אות אחת יותר.",
    ]
    stimulus_html = (
        '<div class="letters-series">'
        + " · ".join(f'<span class="letter">{l}</span>' for l in seq)
        + ' · <span class="qmark">?</span></div>'
    )
    idx_list = list(range(4))
    RNG.shuffle(idx_list)
    opts = []
    for new_i, old_i in enumerate(idx_list):
        opts.append(Option(label=LABELS[new_i], text=cand[old_i], reason=reasons[old_i]))
    correct_idx = idx_list.index(0)
    return Question(
        qid=f"P-L-{qi:03d}",
        domain="pattern", subdomain="letter_series",
        skill="זיהוי קפיצה קבועה באלפבית",
        difficulty="hard", expected_time_sec=55,
        chapter="סדרות אותיות",
        title=f"סדרת אותיות - דילוג של {jump}",
        prompt="סדרת אותיות. זהה את חוקיות הדילוג ובחר את האות הבאה.",
        stimulus_svg="",
        stimulus_html=stimulus_html,
        options=opts, correct_index=correct_idx,
        rule=f"דילוג של {jump} אותיות בכל צעד.",
        explanation=(
            f"רישמו את מיקום כל אות באלפבית ובדקו את ההפרש: {jump}. "
            f"האות הבאה היא במיקום {next_i+1}, כלומר {correct}."
        ),
        tip="עבדו עם אינדקסים (מספרי מיקום באלפבית) במקום עם אותיות - זה מונע בלבול.",
    )


def pattern_matrix_logic(qi: int) -> Question:
    """3x3 matrix where each row's third = first XOR second (logical rule on counts)."""
    rows = []
    for i in range(3):
        a = RNG.randint(2, 7)
        b = RNG.randint(1, 4)
        c = abs(a - b) + 1
        rows.append([a, b, c])
    missing = (2, 2)
    correct = rows[2][2]
    stimulus_html = _num_table_html(rows, missing)
    cand = [correct, correct + 1, correct - 1, correct + 2]
    reasons = [
        "התשובה הנכונה - |a−b|+1 בכל שורה.",
        "סטייה של 1.",
        "סטייה של −1.",
        "חישוב שגוי לגמרי של היחס.",
    ]
    idx_list = list(range(4))
    RNG.shuffle(idx_list)
    opts = []
    for new_i, old_i in enumerate(idx_list):
        opts.append(Option(label=LABELS[new_i], text=str(cand[old_i]), reason=reasons[old_i]))
    correct_idx = idx_list.index(0)
    return Question(
        qid=f"P-ML-{qi:03d}",
        domain="pattern", subdomain="logical_matrix",
        skill="זיהוי חוקיות |a−b|+1",
        difficulty="advanced", expected_time_sec=60,
        chapter="חוקיות מספרית מורכבת",
        title="טבלה עם חוקיות ערך-מוחלט",
        prompt="בכל שורה בטבלה מתקיים יחס שאינו סכום/מכפלה פשוטים. זהה אותו והשלם.",
        stimulus_svg="",
        stimulus_html=stimulus_html,
        options=opts, correct_index=correct_idx,
        rule="בכל שורה: a, b, |a−b|+1",
        explanation=(
            "זהה בכל שורה את היחס בין שלושת האיברים: הערך השלישי הוא |ההפרש|+1. "
            f"בשורה שלישית: |{rows[2][0]}−{rows[2][1]}|+1 = {correct}."
        ),
        tip="כשסכום ומכפלה לא מתאימים, נסה הפרש, יחס ותוספת/חיסור קבועים.",
    )


# ---------------------------------------------------------------------------
# Analytical / data interpretation
# ---------------------------------------------------------------------------


def analytical_table_comparison(qi: int) -> Question:
    categories = RNG.sample(
        ["ינואר", "פברואר", "מרץ", "אפריל", "מאי", "יוני"], 4)
    brands = RNG.sample(["מותג A", "מותג B", "מותג C", "מותג D"], 3)
    data = [[RNG.randint(100, 500) for _ in brands] for _ in categories]

    # Find which brand had the largest increase between first and last month
    changes = []
    for b_i in range(len(brands)):
        changes.append(data[-1][b_i] - data[0][b_i])
    correct_b = changes.index(max(changes))
    runner_up_b = sorted(range(len(brands)), key=lambda i: -changes[i])[1]

    stimulus_html = _data_table_html(["חודש", *brands], [[cat, *row] for cat, row in zip(categories, data)])
    opts_text = brands[:]
    # ensure 4 options: add synthetic brand if needed
    while len(opts_text) < 4:
        opts_text.append("אין הבדל מהותי")
    cand = [brands[correct_b]]
    cand.append(brands[runner_up_b])
    # third: brand with highest absolute value at last month (easy mistake)
    max_last_b = max(range(len(brands)), key=lambda i: data[-1][i])
    cand.append(brands[max_last_b] if brands[max_last_b] != cand[-1] else brands[(max_last_b + 1) % len(brands)])
    cand.append("אין הבדל מהותי")
    # de-dup
    seen = set()
    uniq = []
    for c in cand:
        if c not in seen:
            seen.add(c)
            uniq.append(c)
    while len(uniq) < 4:
        # add remaining brand
        for b in brands:
            if b not in seen:
                uniq.append(b)
                seen.add(b)
                break
        else:
            uniq.append(f"אין נתון")

    reasons = [
        "התשובה הנכונה - ההפרש בין ינואר למאי הוא הגדול ביותר.",
        "הגידול הבא בגודלו - השוואה חלקית.",
        "מתייחסים לערך הסופי הגבוה ביותר, לא לגידול.",
        "אין הבדל - טעות של חוסר בדיקה.",
    ]
    idx_list = list(range(4))
    RNG.shuffle(idx_list)
    opts = []
    for new_i, old_i in enumerate(idx_list):
        opts.append(Option(label=LABELS[new_i], text=uniq[old_i], reason=reasons[old_i]))
    correct_idx = idx_list.index(0)
    return Question(
        qid=f"A-T-{qi:03d}",
        domain="analytical", subdomain="table_change",
        skill="השוואת גידול בין קטגוריות ובזמן",
        difficulty="hard", expected_time_sec=90,
        chapter="ניתוח טבלאות",
        title="זיהוי הגידול הגדול ביותר",
        prompt=f"לפניך מכירות של 3 מותגים ב-4 חודשים. איזה מותג הראה את הגידול הגדול ביותר בין {categories[0]} ל-{categories[-1]}?",
        stimulus_svg="",
        stimulus_html=stimulus_html,
        options=opts, correct_index=correct_idx,
        rule="חישוב ההפרש בין החודש האחרון לחודש הראשון בכל מותג, ובחירה בגדול ביותר.",
        explanation=(
            f"גידול {brands[correct_b]}: {data[-1][correct_b]}−{data[0][correct_b]}={changes[correct_b]}. "
            f"זהו הגידול הגדול ביותר בטבלה. גידול אחרים: "
            + ", ".join(f"{brands[i]}={changes[i]}" for i in range(len(brands)))
        ),
        tip="בטבלה עם 'שינוי', תמיד חשב את ההפרש (או היחס) ולא תסתכל רק על הערך האחרון.",
    )


def _data_table_html(header: list[str], rows: list[list]) -> str:
    out = ['<table class="dtbl"><thead><tr>']
    for h in header:
        out.append(f"<th>{html.escape(str(h))}</th>")
    out.append("</tr></thead><tbody>")
    for row in rows:
        out.append("<tr>")
        for v in row:
            out.append(f"<td>{html.escape(str(v))}</td>")
        out.append("</tr>")
    out.append("</tbody></table>")
    return "".join(out)


def analytical_bar_chart(qi: int) -> Question:
    cats = RNG.sample(["Q1", "Q2", "Q3", "Q4", "Q5"], 4)
    series1 = [RNG.randint(20, 80) for _ in cats]
    series2 = [RNG.randint(20, 80) for _ in cats]
    # Which quarter has the largest gap?
    diffs = [abs(a - b) for a, b in zip(series1, series2)]
    correct_i = diffs.index(max(diffs))

    stim = _bar_chart_svg(cats, [series1, series2], ["מוצר א", "מוצר ב"])
    cand = [cats[correct_i]]
    runner = sorted(range(len(cats)), key=lambda i: -diffs[i])[1]
    cand.append(cats[runner])
    max_series1 = series1.index(max(series1))
    cand.append(cats[max_series1] if cats[max_series1] not in cand else cats[(max_series1 + 1) % len(cats)])
    cand.append("אין הבדל מהותי")
    reasons = [
        "התשובה הנכונה - הפרש מוחלט הגדול ביותר.",
        "הפרש גדול אך לא הגדול ביותר.",
        "התמקדות בערך הגבוה ביותר של סדרה אחת, לא בהפרש.",
        "חוסר בדיקה.",
    ]
    idx_list = list(range(4))
    RNG.shuffle(idx_list)
    opts = []
    for new_i, old_i in enumerate(idx_list):
        opts.append(Option(label=LABELS[new_i], text=cand[old_i], reason=reasons[old_i]))
    correct_idx = idx_list.index(0)
    return Question(
        qid=f"A-C-{qi:03d}",
        domain="analytical", subdomain="chart_gap",
        skill="זיהוי פער בין שתי סדרות בגרף עמודות",
        difficulty="medium", expected_time_sec=55,
        chapter="ניתוח גרפים",
        title="זיהוי פער בגרף עמודות",
        prompt="בגרף מוצגות שתי סדרות של נתונים. באיזה רבעון ההפרש ביניהן הגדול ביותר?",
        stimulus_svg=stim,
        stimulus_html="",
        options=opts, correct_index=correct_idx,
        rule="חישוב |series1 − series2| לכל קטגוריה; בחירה בקטגוריה עם ההפרש הגדול.",
        explanation=(
            f"בודקים את ההפרש המוחלט לכל רבעון. הגדול ביותר הוא ב-{cats[correct_i]} "
            f"({diffs[correct_i]} יחידות)."
        ),
        tip="בגרפים השוואתיים, חשב הפרשים ולא השווה גבהים אבסולוטיים.",
    )


def _bar_chart_svg(cats: list[str], series: list[list[int]],
                   labels: list[str], w: int = 420, h: int = 220) -> str:
    parts = [svg_open(w, h)]
    parts.append(rect(0, 0, w, h, "#ffffff", "none"))
    margin_l, margin_r, margin_t, margin_b = 48, 20, 28, 40
    plot_w = w - margin_l - margin_r
    plot_h = h - margin_t - margin_b
    # Axes
    parts.append(line_el(margin_l, margin_t, margin_l, margin_t + plot_h, "#111827"))
    parts.append(line_el(margin_l, margin_t + plot_h, margin_l + plot_w, margin_t + plot_h, "#111827"))
    max_val = max(max(s) for s in series) * 1.1
    # Y gridlines
    for gy in range(0, int(max_val) + 1, max(1, int(max_val) // 4)):
        y = margin_t + plot_h - (gy / max_val) * plot_h
        parts.append(line_el(margin_l, y, margin_l + plot_w, y, "#E5E7EB", 1))
        parts.append(text_el(margin_l - 4, y, str(gy), 10, "#6B7280", anchor="end"))
    # Bars
    n_cat = len(cats)
    n_ser = len(series)
    group_w = plot_w / (n_cat + 1)
    bar_w = group_w / (n_ser + 1)
    colors = ["#0D4D7A", "#F59E0B", "#1B5E20"]
    for ci, cat in enumerate(cats):
        gx = margin_l + (ci + 0.5) * group_w + group_w / 2
        for si, ser in enumerate(series):
            x = gx + (si - (n_ser - 1) / 2) * bar_w - bar_w / 2
            val = ser[ci]
            bh = (val / max_val) * plot_h
            by = margin_t + plot_h - bh
            parts.append(rect(x, by, bar_w * 0.85, bh, colors[si], "#111827", 1))
        parts.append(text_el(gx, margin_t + plot_h + 14, cat, 11, "#111827"))
    # Legend
    for si, lab in enumerate(labels):
        lx = margin_l + 10 + si * 90
        ly = 14
        parts.append(rect(lx, ly - 7, 12, 12, colors[si], "#111827", 1))
        parts.append(text_el(lx + 18, ly - 1, lab, 11, "#111827", anchor="start"))
    parts.append(svg_close())
    return "".join(parts)


def analytical_line_trend(qi: int) -> Question:
    months = ["ינואר", "פברואר", "מרץ", "אפריל", "מאי", "יוני", "יולי", "אוגוסט"]
    n = RNG.choice([6, 7, 8])
    cats = months[:n]
    start_a = RNG.randint(30, 50)
    start_b = RNG.randint(30, 50)
    # A: steady increase; B: volatile
    series_a = [start_a + k * RNG.choice([3, 4, 5]) for k in range(n)]
    series_b = [start_b + RNG.randint(-15, 15) for _ in range(n)]
    # Which series has a consistent upward trend?
    stim = _line_chart_svg(cats, [series_a, series_b], ["סדרה A", "סדרה B"])
    cand = ["סדרה A", "סדרה B", "שתיהן", "אף אחת"]
    reasons = [
        "התשובה הנכונה - סדרה A יורדת/עולה בעקביות; סדרה B תנודתית.",
        "סדרה B תנודתית מדי כדי להיחשב כבעלת מגמה.",
        "רק אחת מהסדרות בעלת מגמה עקבית.",
        "לפחות אחת מהסדרות בעלת מגמה.",
    ]
    idx_list = list(range(4))
    RNG.shuffle(idx_list)
    opts = []
    for new_i, old_i in enumerate(idx_list):
        opts.append(Option(label=LABELS[new_i], text=cand[old_i], reason=reasons[old_i]))
    correct_idx = idx_list.index(0)
    return Question(
        qid=f"A-L-{qi:03d}",
        domain="analytical", subdomain="trend_identification",
        skill="זיהוי מגמה עקבית מול תנודתיות",
        difficulty="hard", expected_time_sec=70,
        chapter="ניתוח מגמות",
        title="זיהוי מגמה עקבית",
        prompt="איזו מהסדרות מראה מגמת עלייה עקבית, ולא רק תנודתיות?",
        stimulus_svg=stim,
        stimulus_html="",
        options=opts, correct_index=correct_idx,
        rule="מגמה עקבית = כל נקודה גדולה או שווה לקודמתה ברוב הצעדים, עם סימן אחד של השינוי.",
        explanation=(
            "בודקים את ההפרשים בין כל שתי נקודות עוקבות: בסדרה A כולם חיוביים ותואמים לאותה מגמה; "
            "בסדרה B יש צעדים חיוביים ושליליים."
        ),
        tip="אל תתבלבל מגרף ש'עולה' באופן גס - ספר כמה צעדים עלו וכמה ירדו.",
    )


def _line_chart_svg(cats: list[str], series: list[list[int]],
                    labels: list[str], w: int = 480, h: int = 240) -> str:
    parts = [svg_open(w, h)]
    parts.append(rect(0, 0, w, h, "#ffffff", "none"))
    margin_l, margin_r, margin_t, margin_b = 48, 20, 28, 40
    plot_w = w - margin_l - margin_r
    plot_h = h - margin_t - margin_b
    parts.append(line_el(margin_l, margin_t, margin_l, margin_t + plot_h, "#111827"))
    parts.append(line_el(margin_l, margin_t + plot_h, margin_l + plot_w, margin_t + plot_h, "#111827"))
    all_vals = [v for s in series for v in s]
    vmin, vmax = min(all_vals), max(all_vals)
    pad = (vmax - vmin) * 0.1 or 5
    vmin -= pad
    vmax += pad
    for g in range(5):
        v = vmin + g * (vmax - vmin) / 4
        y = margin_t + plot_h - ((v - vmin) / (vmax - vmin)) * plot_h
        parts.append(line_el(margin_l, y, margin_l + plot_w, y, "#E5E7EB", 1))
        parts.append(text_el(margin_l - 4, y, str(int(v)), 10, "#6B7280", anchor="end"))
    n = len(cats)
    step = plot_w / (n - 1) if n > 1 else 0
    colors = ["#0D4D7A", "#F59E0B", "#1B5E20"]
    for si, ser in enumerate(series):
        pts = []
        for i, v in enumerate(ser):
            x = margin_l + i * step
            y = margin_t + plot_h - ((v - vmin) / (vmax - vmin)) * plot_h
            pts.append((x, y))
        # path
        d = "M " + " L ".join(f"{x:.2f} {y:.2f}" for x, y in pts)
        parts.append(f'<path d="{d}" fill="none" stroke="{colors[si]}" stroke-width="2.5" />')
        for x, y in pts:
            parts.append(circle_el(x, y, 4, colors[si], "#111827", 1))
    for i, cat in enumerate(cats):
        x = margin_l + i * step
        parts.append(text_el(x, margin_t + plot_h + 14, cat, 10, "#111827"))
    for si, lab in enumerate(labels):
        lx = margin_l + si * 100 + 10
        ly = 14
        parts.append(rect(lx, ly - 7, 12, 12, colors[si], "#111827", 1))
        parts.append(text_el(lx + 18, ly - 1, lab, 11, "#111827", anchor="start"))
    parts.append(svg_close())
    return "".join(parts)


def analytical_ratio(qi: int) -> Question:
    a = RNG.randint(50, 300)
    b = RNG.randint(20, 100)
    pct = round((a - b) / b * 100, 1)
    stimulus_html = (
        f'<div class="data-block">בחודש הקודם המכירות עמדו על <b>{b}</b> יחידות. '
        f'החודש המכירות הן <b>{a}</b> יחידות.</div>'
    )
    # Question: by what percent did sales grow?
    correct = round((a - b) / b * 100)
    w1 = round((a - b) / a * 100)       # confusion: percentage out of new
    w2 = round(a / b * 100)             # confusion: ratio, not percentage change
    w3 = round((b - a) / b * 100)       # confusion: sign
    cand = [correct, w1, w2, w3]
    reasons = [
        "התשובה הנכונה - שינוי באחוזים יחסית לחודש הקודם.",
        "חישוב יחסית לערך החדש במקום לישן.",
        "חישוב יחס ולא שינוי באחוזים.",
        "סימן הפוך - נראה כמו ירידה במקום עלייה.",
    ]
    idx_list = list(range(4))
    RNG.shuffle(idx_list)
    opts = []
    for new_i, old_i in enumerate(idx_list):
        opts.append(Option(label=LABELS[new_i], text=f"{cand[old_i]}%", reason=reasons[old_i]))
    correct_idx = idx_list.index(0)
    return Question(
        qid=f"A-R-{qi:03d}",
        domain="analytical", subdomain="percent_change",
        skill="חישוב שינוי באחוזים",
        difficulty="medium", expected_time_sec=45,
        chapter="חישובים אנליטיים",
        title="חישוב שינוי באחוזים",
        prompt="בכמה אחוזים גדלו המכירות לעומת החודש הקודם?",
        stimulus_svg="",
        stimulus_html=stimulus_html,
        options=opts, correct_index=correct_idx,
        rule="שינוי באחוזים = (חדש − ישן) / ישן × 100.",
        explanation=(
            f"({a} − {b}) / {b} × 100 = {pct}% ≈ {correct}%."
        ),
        tip="שינוי באחוזים תמיד יחסית לערך המקורי, לא לערך החדש.",
    )


def analytical_correlation(qi: int) -> Question:
    scenarios = [
        {
            "text": "מחקר מראה שבערים עם יותר כבאיות יש יותר שרפות בשנה.",
            "options": [
                "הכבאיות גורמות לשרפות.",
                "שרפות גורמות לכבאיות להוסיף יחידות.",
                "גודל העיר הוא משתנה מתווך - ערים גדולות יותר גם מחזיקות יותר כבאיות וגם חוות יותר שרפות.",
                "אין קשר אמיתי בין השניים.",
            ],
            "correct": 2,
            "expl": "משתנה מתווך (גודל עיר) יוצר מתאם בין כבאיות לשרפות, בלי שיש קשר סיבתי ישיר ביניהם.",
            "reasons": [
                "היפוך מתאם לסיבתיות ישירה.",
                "הצגת כיוון סיבתי שאינו נתמך.",
                "הזיהוי הנכון של משתנה מתווך.",
                "הכחשת המתאם - המתאם קיים, השאלה היא לגבי הסיבתיות.",
            ],
        },
        {
            "text": "נמצא מתאם חיובי בין צריכת גלידה למספר טביעות בחודש.",
            "options": [
                "צריכת גלידה גורמת לטביעה.",
                "טביעות גורמות לאנשים לאכול יותר גלידה.",
                "חום הקיץ - אנשים גם רוחצים יותר וגם אוכלים יותר גלידה.",
                "אין קשר כלשהו.",
            ],
            "correct": 2,
            "expl": "משתנה שלישי (עונה) מסביר את שני הערכים גם יחד. זו דוגמה קלאסית לקונפאונדר.",
            "reasons": [
                "סיבתיות הפוכה לא הגיונית.",
                "סיבתיות הפוכה לא הגיונית.",
                "הזיהוי הנכון של משתנה מתווך.",
                "המתאם קיים; המסקנה שאינו מעיד על סיבתיות ישירה.",
            ],
        },
        {
            "text": "חברת תוכנה מצאה שבצוותים גדולים יותר יש יותר באגים.",
            "options": [
                "צוותים גדולים גורמים לבאגים.",
                "ההיקף של הפרויקט מתווך את הקשר - פרויקטים גדולים דורשים יותר אנשים וגם מייצרים יותר באגים.",
                "באגים גורמים לגיוס עובדים נוספים.",
                "אין קשר כלל.",
            ],
            "correct": 1,
            "expl": "משתנה מתווך (היקף) מסביר את שני הערכים: יותר קוד = יותר אנשים ויותר באגים.",
            "reasons": [
                "דילוג על משתנה מתווך.",
                "הזיהוי הנכון.",
                "סיבתיות הפוכה לא נתמכת.",
                "הכחשת המתאם.",
            ],
        },
        {
            "text": "ניסוי אקראי מבוקר הראה שחשיפה כבדה לעישון סיגריות מגדילה את הסיכון לסרטן ריאות אצל חולדות ב-40 אחוז יותר מאשר קבוצת הביקורת.",
            "options": [
                "המחקר אינו מספיק - צריך לחפש משתנה מתווך.",
                "בהינתן ניסוי מבוקר אקראית, המסקנה הסיבתית נתמכת.",
                "סרטן הריאות הוא שגרם לחולדות לעשן.",
                "הקשר הוא בהחלט מתאם, אך לא ניתן להסיק סיבתיות.",
            ],
            "correct": 1,
            "expl": "ניסוי מבוקר עם קבוצת ביקורת ואקראיות אכן מאפשר להסיק סיבתיות. זו דוגמה שבה המתאם כן מתורגם לסיבתיות, כי העיצוב המחקרי שולל מתווכים.",
            "reasons": [
                "הטלת ספק לא מוצדקת בעיצוב מבוקר.",
                "הזיהוי הנכון: ניסוי מבוקר מאפשר סיבתיות.",
                "סיבתיות הפוכה לא הגיונית במבנה הזה.",
                "התעלמות מתכונת הניסוי המבוקר.",
            ],
        },
        {
            "text": "מחקר מצא שתלמידים שישנו פחות מ-6 שעות בלילה מקבלים ציונים נמוכים יותר במבחנים למחרת.",
            "options": [
                "הציון הנמוך גרם להם לישון פחות.",
                "זהו צירוף מקרים ללא משמעות.",
                "מחסור בשינה פוגע בקוגניציה; מתאם זה נתמך על ידי מנגנונים עצביים ידועים, אך כאן זהו ראיות תצפיתיות ודרושה בדיקה נוספת לסיבתיות.",
                "אין מתאם בכלל.",
            ],
            "correct": 2,
            "expl": "המתאם קיים ומנגנון סיבתי סביר, אך ממחקר תצפיתי לבד לא ניתן לשלול לחלוטין משתנים מתווכים (למשל: חרדת מבחן גורמת גם לנדודי שינה וגם לציון נמוך). הניסוח המאוזן נכון.",
            "reasons": [
                "סיבתיות הפוכה (עתידי משפיע על עבר) - לא הגיוני.",
                "הכחשה לא מוצדקת של ממצא עם מנגנון תאורטי.",
                "הזיהוי הנכון של המגבלה - מתאם עם מנגנון סביר אך דרושה ראיה ניסויית.",
                "הכחשת מתאם קיים.",
            ],
        },
        {
            "text": "בבתי ספר שבהם יש יותר משתתפים בקבוצות ספורט חוץ-לימודיות נצפים ציוני בגרות גבוהים יותר.",
            "options": [
                "פעילות ספורטיבית מעלה את הציונים ישירות.",
                "מתאם שנובע מהטיית בחירה - תלמידים שמתקבלים לקבוצות ספורט לרוב מוטיבציוניים יותר, ומוטיבציה מסבירה גם הישגים אקדמיים.",
                "ציונים גבוהים גורמים לתלמידים להירשם לספורט.",
                "אין קשר אמיתי כלל.",
            ],
            "correct": 1,
            "expl": "הטיית בחירה (selection bias) היא סוג של בלבול ספציפי - האוכלוסייה שנחשפת לטיפול שונה באופן שיטתי מזו שאינה נחשפת, והבדל זה (כאן: מוטיבציה) הוא שגורם לתוצאה.",
            "reasons": [
                "פשטנות: קפיצה מסיבתיות ישירה בלי לשלול בחירה.",
                "הזיהוי הנכון של הטיית בחירה.",
                "סיבתיות הפוכה אפשרית אך פחות מסבירה לרוב הנתונים.",
                "הכחשת מתאם קיים.",
            ],
        },
        {
            "text": "בשוק המניות נמצא מתאם בין אורך שם החברה למחיר המניה הממוצע.",
            "options": [
                "אורך השם משפיע על מחיר המניה.",
                "משקיעים מעדיפים שמות ארוכים.",
                "זהו ככל הנראה מתאם מקרי - אין מנגנון סיבתי סביר, וריבוי בדיקות סטטיסטיות על נתוני שוק יוצר ממצאים כאלה בסיכוי גבוה.",
                "מחיר המניה קובע את השם.",
            ],
            "correct": 2,
            "expl": "בנוכחות הרבה משתנים אפשריים ובהעדר מנגנון הגיוני, צפוי למצוא מתאם במקרה כתוצאה מריבוי השערות (p-hacking). ההנחה הסבירה היא מקריות.",
            "reasons": [
                "הצבעה על סיבתיות ללא מנגנון סביר.",
                "סיבתיות ללא ביסוס.",
                "הזיהוי הנכון של מתאם מקרי.",
                "סיבתיות הפוכה שרירותית.",
            ],
        },
        {
            "text": "חוקרים צפו שבמדינות עם צריכת שוקולד גבוהה יש יותר זוכי פרס נובל לנפש.",
            "options": [
                "צריכת שוקולד משפרת יכולת קוגניטיבית ברמת האוכלוסייה.",
                "זוכי נובל אוכלים יותר שוקולד.",
                "משתנה מתווך מרכזי: רמת פיתוח כלכלי של המדינה. מדינות עשירות יותר גם צורכות יותר שוקולד וגם מזרימות משאבים למחקר שמוליד זוכי נובל.",
                "ייתכן שיש קשר, אך גודל המדגם קטן מדי כדי להסיק.",
            ],
            "correct": 2,
            "expl": "זו דוגמה ידועה (Messerli 2012) של מתאם אקולוגי שמתפוגג כאשר מתקנים לפיתוח כלכלי של המדינה. המתווך (עושר) מסביר את שני הערכים.",
            "reasons": [
                "דילוג על מתווך כלכלי ברור.",
                "סיבתיות הפוכה לא סבירה.",
                "הזיהוי הנכון של מתווך כלכלי.",
                "ערפול - הבעיה אינה גודל המדגם אלא הבלבול הסיבתי.",
            ],
        },
    ]
    # Deterministic pick, biased toward the harder/trickier scenarios
    # (controlled experiment trap, sleep inference, selection bias, p-hacking)
    sc = scenarios[(qi - 1 + 3) % len(scenarios)]
    cand = sc["options"][:]
    correct_val = cand[sc["correct"]]
    reasons = sc["reasons"]
    idx_list = list(range(4))
    RNG.shuffle(idx_list)
    opts = []
    for new_i, old_i in enumerate(idx_list):
        opts.append(Option(label=LABELS[new_i], text=cand[old_i], reason=reasons[old_i]))
    correct_idx = idx_list.index(sc["correct"])
    return Question(
        qid=f"A-CR-{qi:03d}",
        domain="analytical", subdomain="correlation_causation",
        skill="הבחנה בין מתאם לסיבתיות",
        difficulty="advanced", expected_time_sec=60,
        chapter="חשיבה אנליטית",
        title="מתאם ולא סיבתיות",
        prompt=f"בהינתן הנתון: {sc['text']} איזו מסקנה היא הנכונה ביותר?",
        stimulus_svg="",
        stimulus_html=f'<div class="scenario">{html.escape(sc["text"])}</div>',
        options=opts, correct_index=correct_idx,
        rule="מתאם לא בהכרח מעיד על סיבתיות ישירה; יש לבדוק משתנים מתווכים.",
        explanation=sc["expl"],
        tip="שאל: מה יכול להסביר את שני הערכים גם יחד? אם יש משתנה שלישי סביר - זהו confounding.",
    )


def analytical_anomaly(qi: int) -> Question:
    """Identify an anomalous month. Four modes, 2 and 3 are the hardest:
       0: single absolute jump (classic outlier)
       1: trend break (steady growth, one point drops back)
       2: direction reversal (monotone series, one point reverses)
       3: variance shift (stable low variance, one point large deviation)
    Only modes 2 and 3 are used in the production bank.
    """
    cats = ["ינואר", "פברואר", "מרץ", "אפריל", "מאי"]
    mode = [2, 3][(qi - 1) % 2]
    anom_idx = RNG.randint(1, 3)
    if mode == 0:
        normal = RNG.randint(80, 120)
        vals = [normal + RNG.randint(-8, 8) for _ in range(5)]
        vals[anom_idx] = normal + RNG.choice([100, 150, -80])
        rule_t = "חריג מסוג סטייה אבסולוטית: ערך רחוק מאד מהערך הטיפוסי של הסדרה."
        expl_core = f"הערך הטיפוסי סביב {normal}. בחודש {cats[anom_idx]} הערך {vals[anom_idx]} - סטייה חריפה מהממוצע."
        tip = "חשב ממוצע מקורב ובדוק איזה ערך סוטה ממנו ביותר מ-30 עד 50 אחוז."
    elif mode == 1:
        start = RNG.randint(50, 80)
        step = RNG.randint(8, 15)
        vals = [start + i * step for i in range(5)]
        # anomaly: return to an earlier level
        vals[anom_idx] = start + (anom_idx - 2) * step
        rule_t = "שבירת מגמה: הסדרה עולה בצעדים קבועים, פרט לנקודה אחת שאינה ממשיכה את המגמה."
        expl_core = (
            f"המגמה היא עלייה בצעד של {step} בחודש. אם המגמה הייתה ממשיכה, חודש {cats[anom_idx]} היה אמור לעמוד "
            f"על {start + anom_idx * step}; בפועל הערך הוא {vals[anom_idx]} - שבירת מגמה ברורה."
        )
        tip = "חשב את ההפרש בין חודשים עוקבים. אם הפרש בודד שונה משמעותית מהשאר - זו שבירת מגמה."
    elif mode == 2:
        start = RNG.randint(70, 100)
        step = RNG.randint(5, 12)
        vals = [start + i * step for i in range(5)]
        # anomaly: direction reverses between two consecutive
        vals[anom_idx] = vals[anom_idx - 1] - RNG.randint(10, 20)
        rule_t = "היפוך כיוון: הסדרה עולה בעקביות, חוץ מחודש אחד שבו הערך יורד לעומת הקודם."
        expl_core = (
            f"כל חודש עולה לעומת הקודם, מלבד {cats[anom_idx]} שבו הערך יורד מ-{vals[anom_idx-1]} ל-{vals[anom_idx]}. "
            "היפוך כיוון יחיד הוא חריג בסדרה מונוטונית."
        )
        tip = "סמן את סימן ההפרש בין כל זוג חודשים עוקב. אם כולם חיוביים פרט לאחד שלילי - זה החריג."
    else:
        normal = RNG.randint(90, 110)
        vals = [normal + RNG.choice([-2, -1, 0, 1, 2]) for _ in range(5)]
        vals[anom_idx] = normal + RNG.choice([40, -40])
        rule_t = "קפיצת שונות: הסדרה יציבה עם תנודות קטנות (סטייה של 1 עד 2), וחודש אחד חורג משמעותית."
        expl_core = (
            f"הערך הטיפוסי סביב {normal} עם תנודות עד 2. בחודש {cats[anom_idx]} הערך הוא {vals[anom_idx]} - "
            f"סטייה שגדולה מסדר גודל מהתנודה הטיפוסית."
        )
        tip = "השוואה של טווח התנודה הטיפוסי לתנודה של כל נקודה: אם נקודה חורגת פי 10 ויותר - זה החריג."
    rows = [[c, v] for c, v in zip(cats, vals)]
    stimulus_html = _data_table_html(["חודש", "ערך"], rows)

    cand = [cats[anom_idx]]
    avg = sum(vals) / len(vals)
    runner = min(range(5), key=lambda i: abs(vals[i] - avg) if i != anom_idx else float("inf"))
    cand.append(cats[runner])
    second_candidates = sorted([i for i in range(5) if i != anom_idx],
                               key=lambda i: -abs(vals[i] - avg))
    cand.append(cats[second_candidates[0]])
    cand.append("אין חריג")
    reasons = [
        "התשובה הנכונה - חריגה מהחוקיות של שאר הסדרה.",
        "חודש זה עקבי עם החוקיות של הסדרה.",
        "סטייה קטנה מהממוצע, אך לא חריג אמיתי.",
        "קיים חריג ברור בטבלה.",
    ]
    idx_list = list(range(4))
    RNG.shuffle(idx_list)
    opts = []
    for new_i, old_i in enumerate(idx_list):
        opts.append(Option(label=LABELS[new_i], text=cand[old_i], reason=reasons[old_i]))
    correct_idx = idx_list.index(0)
    return Question(
        qid=f"A-AN-{qi:03d}",
        domain="analytical", subdomain="anomaly_detection",
        skill="זיהוי חריג בטבלה - מספר סוגים",
        difficulty="hard", expected_time_sec=55,
        chapter="חריגים בנתונים",
        title="מציאת חודש חריג",
        prompt="בטבלה שלפניך ערכים חודשיים. באיזה חודש קיים חריג משמעותי לחוקיות של הסדרה?",
        stimulus_svg="",
        stimulus_html=stimulus_html,
        options=opts, correct_index=correct_idx,
        rule=rule_t,
        explanation=expl_core,
        tip=tip,
    )


# ---------------------------------------------------------------------------
# Combined / complex
# ---------------------------------------------------------------------------


def combined_table_pattern(qi: int) -> Question:
    """Data table with a hidden pattern (e.g. every other row doubles)."""
    years = [2022, 2023, 2024, 2025, 2026]
    cats = ["מוצר א", "מוצר ב", "מוצר ג"]
    base_a = RNG.randint(100, 200)
    base_b = RNG.randint(80, 150)
    base_c = RNG.randint(50, 100)
    rows = []
    for i, y in enumerate(years):
        a = base_a + i * 20
        b = base_b * (2 ** (i // 2))  # doubles every 2 years
        c = base_c + i * i * 5
        rows.append([y, a, b, c])
    stimulus_html = _data_table_html(["שנה", *cats], rows)

    cand = [
        "מוצר ב - גידול אקספוננציאלי (הכפלה כל שנתיים)",
        "מוצר א - גידול חשבוני קבוע",
        "מוצר ג - גידול ריבועי",
        "כל השלושה גדלים בקצב דומה",
    ]
    reasons = [
        "התשובה הנכונה - רק מוצר ב מראה גידול אקספוננציאלי.",
        "זיהוי חלקי - מוצר א אכן גדל חשבונית אבל השאלה מבקשת את המהיר/מפתיע ביותר.",
        "מוצר ג גדל אבל לא הכי מהר.",
        "שגוי - הקצבים מאוד שונים.",
    ]
    idx_list = list(range(4))
    RNG.shuffle(idx_list)
    opts = []
    for new_i, old_i in enumerate(idx_list):
        opts.append(Option(label=LABELS[new_i], text=cand[old_i], reason=reasons[old_i]))
    correct_idx = idx_list.index(0)
    return Question(
        qid=f"C-TP-{qi:03d}",
        domain="combined", subdomain="table_hidden_pattern",
        skill="זיהוי קצב גידול חבוי בטבלה",
        difficulty="advanced", expected_time_sec=85,
        chapter="חיבור טבלה וחוקיות",
        title="זיהוי קצב גידול",
        prompt="איזה מוצר בטבלה מראה גידול אקספוננציאלי?",
        stimulus_svg="",
        stimulus_html=stimulus_html,
        options=opts, correct_index=correct_idx,
        rule="חישוב קצב הגידול בכל מוצר. אקספוננציאלי = יחס קבוע בין שנים.",
        explanation=(
            "חישוב היחסים בין שנים צמודות מגלה שבמוצר ב היחס קבוע ושווה ל-2 (הכפלה)."
        ),
        tip="בסדרה - תבדוק הפרש (חשבוני) ויחס (הנדסי). אם היחס קבוע - אקספוננציאלי.",
    )


def combined_multi_step(qi: int) -> Question:
    """Compound percentage: price goes up X% then down Y%; what's the net change?"""
    up = RNG.choice([10, 20, 25, 30])
    down = RNG.choice([10, 15, 20, 25])
    net = round((1 + up / 100) * (1 - down / 100) * 100 - 100, 1)
    cand = [net, up - down, up + down - 100, up * down / 100]
    cand = [round(v, 1) for v in cand]
    reasons = [
        "התשובה הנכונה - חישוב קומפאונדי אמיתי של שינוי אחוזים.",
        "הנחה שגויה שאפשר לחבר/לחסר אחוזים ישירות.",
        "סכום לא הגיוני.",
        "מכפלה במקום קומפאונד.",
    ]
    stimulus_html = (
        f'<div class="scenario">מחיר מוצר עלה ב-{up}% ואז ירד ב-{down}%. '
        f'מה השינוי הסופי במחיר (באחוזים) יחסית למחיר המקורי?</div>'
    )
    idx_list = list(range(4))
    RNG.shuffle(idx_list)
    opts = []
    for new_i, old_i in enumerate(idx_list):
        suffix = "%" if new_i != 0 else "%"
        opts.append(Option(label=LABELS[new_i], text=f"{cand[old_i]}%",
                           reason=reasons[old_i]))
    correct_idx = idx_list.index(0)
    return Question(
        qid=f"C-MS-{qi:03d}",
        domain="combined", subdomain="compound_percent",
        skill="חישוב קומפאונדי של אחוזים",
        difficulty="hard", expected_time_sec=70,
        chapter="שינויים מורכבים",
        title="שינוי מחיר קומפאונדי",
        prompt="פתור את השאלה.",
        stimulus_svg="",
        stimulus_html=stimulus_html,
        options=opts, correct_index=correct_idx,
        rule="שינוי קומפאונדי: (1+X/100)(1−Y/100) ‒ 1, בכפוף ל-100%.",
        explanation=(
            f"פעמיים בשינוי אחוזים לא ניתן פשוט לחבר/לחסר. "
            f"החישוב: (1 + {up/100})·(1 − {down/100}) = {round((1+up/100)*(1-down/100),3)}. "
            f"שינוי סופי: {net}%."
        ),
        tip="שינוי אחוזים כפול - תכפיל את הגורמים, אל תחבר אותם.",
    )


def combined_matrix_series(qi: int) -> Question:
    """Matrix where each row's third = rule(first, second) and need to infer next row's missing."""
    # Row: a, b, a+b (sum)
    # Full 3x3, missing bottom-right
    rows = []
    for i in range(3):
        a = RNG.randint(2, 9)
        b = RNG.randint(2, 9)
        rows.append([a, b, a + b])
    missing = (2, 2)
    correct = rows[2][2]
    stimulus_html = _num_table_html(rows, missing)
    cand = [correct, correct - 2, correct + 3, rows[2][0] * rows[2][1]]
    reasons = [
        "התשובה הנכונה - סכום של a+b.",
        "סטייה של −2.",
        "סטייה של +3.",
        "הנחה שגויה של מכפלה במקום סכום.",
    ]
    idx_list = list(range(4))
    RNG.shuffle(idx_list)
    opts = []
    for new_i, old_i in enumerate(idx_list):
        opts.append(Option(label=LABELS[new_i], text=str(cand[old_i]), reason=reasons[old_i]))
    correct_idx = idx_list.index(0)
    return Question(
        qid=f"C-MX-{qi:03d}",
        domain="combined", subdomain="matrix_row_rule",
        skill="זיהוי חוקיות שורה בטבלה מספרית",
        difficulty="medium", expected_time_sec=45,
        chapter="חוקיות שורה בטבלה",
        title="חוקיות: סכום השורה",
        prompt="בכל שורה מתקיים יחס קבוע בין שלושת האיברים. השלם את התא החסר.",
        stimulus_svg="",
        stimulus_html=stimulus_html,
        options=opts, correct_index=correct_idx,
        rule="בכל שורה: a, b, a+b.",
        explanation=f"בשורה 3: {rows[2][0]} + {rows[2][1]} = {correct}.",
        tip="כשרואים שלושה מספרים בשורה, בדוק קודם סכום ומכפלה.",
    )


# ---------------------------------------------------------------------------
# Verbal reasoning questions
# ---------------------------------------------------------------------------


VERBAL_READING_BANK = [
    {
        "passage": "מחקר שפורסם בשנה האחרונה מצא כי צריכת מזון מעובד כבד קשורה לעלייה בסיכון להתפתחות דלקות כרוניות במעיים, גם לאחר נטרול גיל, מין וצריכה קלורית כוללת. עם זאת, החוקרים מציינים כי המחקר הוא תצפיתי בלבד ולכן לא ניתן לקבוע באופן חד-משמעי שהמזון המעובד הוא הגורם הישיר להתפתחות הדלקות.",
        "question": "מהי המסקנה המדויקת ביותר מהקטע?",
        "options": [
            "קיים קשר סטטיסטי בין צריכת מזון מעובד לדלקות במעיים, אך לא הוכחה סיבתיות ישירה.",
            "מזון מעובד הוכח כגורם ישיר לדלקות כרוניות במעיים.",
            "אין קשר בין צריכת מזון מעובד לדלקות במעיים.",
            "דלקות במעיים גורמות לצריכה גבוהה יותר של מזון מעובד.",
        ],
        "correct": 0,
        "reasons": [
            "הזיהוי הנכון של ההבדל בין קשר סטטיסטי לסיבתיות, שהוא עיקר הקטע.",
            "סתירה לקטע שאומר שלא ניתן לקבוע סיבתיות ישירה.",
            "סתירה לקטע שאומר שקיים קשר.",
            "הקטע אינו מציע כיוון הפוך זה.",
        ],
        "explanation": "הקטע מציין קיום של קשר סטטיסטי (עלייה בסיכון) ובמפורש מסייג שלא ניתן לקבוע סיבתיות ישירה. זו הגדרה קלאסית של מחקר תצפיתי.",
    },
    {
        "passage": "השוק הישראלי נסגר אתמול בעלייה של 1.3 אחוז לאחר שבנק ישראל הותיר את הריבית ללא שינוי. אנליסטים ציינו כי ההחלטה הייתה צפויה בעיקר בגלל רמות האינפלציה היציבות ברבעון האחרון. חברות הבנקים הוליכו את העליות עם זינוק של 2.1 אחוז, בעוד שחברות הנדלן ירדו ב-0.4 אחוז.",
        "question": "איזה סקטור הציג את הביצועים החלשים ביותר באותו יום מסחר?",
        "options": [
            "חברות הנדלן.",
            "חברות הבנקים.",
            "השוק כולו ירד.",
            "חברות הטכנולוגיה.",
        ],
        "correct": 0,
        "reasons": [
            "זה הסקטור היחיד שצוין עם ירידה (0.4 אחוז).",
            "חברות הבנקים זינקו ב-2.1 אחוז - הסקטור החזק ביותר.",
            "השוק עלה ב-1.3 אחוז כולל.",
            "לא צוין בקטע.",
        ],
        "explanation": "הקטע מציין במפורש שהבנקים זינקו 2.1 אחוז והנדל\"ן ירד 0.4 אחוז. זו היחידה עם ירידה.",
    },
    {
        "passage": "המהפכה התעשייתית בבריטניה במאה ה-18 שינתה את מבנה החברה באופן יסודי. לפניה רוב התושבים חיו בכפרים ועסקו בחקלאות; לאחריה החלה הגירה מאסיבית לערים שבהן קמו מפעלים. התהליך לא היה מידי - הוא התפרש על פני כמה דורות ולווה בתנאי עבודה קשים, זיהום אוויר חריף, ועלייה דרמטית בתוחלת החיים הודות לקידמה הרפואית שבאה לצידו.",
        "question": "איזו טענה היא היחידה שכן עולה מהקטע?",
        "options": [
            "המהפכה התעשייתית הייתה מורכבת - שילבה תנאי עבודה קשים עם עלייה בתוחלת החיים.",
            "המהפכה התעשייתית הורידה את תוחלת החיים.",
            "המהפכה התעשייתית הייתה אירוע חד-פעמי שהתרחש בתוך שנה.",
            "לפני המהפכה רוב התושבים גרו בערים.",
        ],
        "correct": 0,
        "reasons": [
            "הקטע מתאר במפורש גם תנאי קשים וגם עלייה בתוחלת החיים - זו המורכבות המוזכרת.",
            "ההפך מהקטע - תוחלת החיים עלתה.",
            "הקטע מציין במפורש שהתפרש על פני כמה דורות.",
            "ההפך מהקטע - רוב חיו בכפרים לפני המהפכה.",
        ],
        "explanation": "התשובה הנכונה חייבת להישען על מה שנאמר בקטע עצמו: גם תנאי קשים וגם עלייה בתוחלת החיים. יש להימנע מהחלפה בעובדות חיצוניות.",
    },
    {
        "passage": "המערכת החיסונית מורכבת משתי זרועות עיקריות: החסינות המולדת, שפועלת מידית נגד כל גורם זר ולא שומרת זיכרון, והחסינות הנרכשת, שמתפתחת בהדרגה, מזהה פתוגנים ספציפיים ושומרת זיכרון חיסוני ארוך-טווח. חיסונים מנצלים דווקא את החסינות הנרכשת: הם חושפים את הגוף לגרסה מוחלשת של פתוגן כדי שהמערכת תפתח נוגדנים וזיכרון, מבלי שיסבול את המחלה עצמה.",
        "question": "על איזו מהתכונות הבאות מתבססת הפעולה של חיסונים, לפי הקטע?",
        "options": [
            "יכולת המערכת הנרכשת לשמור זיכרון חיסוני.",
            "פעולה מידית של המערכת המולדת.",
            "הפרשת נוגדנים אוטומטית ללא כל חשיפה לפתוגן.",
            "סילוק החסינות המולדת והחלפתה.",
        ],
        "correct": 0,
        "reasons": [
            "הזיהוי הנכון לפי הקטע - חיסון מנצל את הזיכרון של החסינות הנרכשת.",
            "החסינות המולדת לא שומרת זיכרון, כך שאינה בסיס לחיסון.",
            "סותר את הקטע - החיסון דורש חשיפה לגרסה מוחלשת.",
            "אין בקטע טענה שחיסון מחליף או מסלק את החסינות המולדת.",
        ],
        "explanation": "הקטע קושר בפירוש בין חיסון לבין החסינות הנרכשת והזיכרון שלה. התשובות האחרות הן עיוות או סתירה של הנאמר.",
    },
    {
        "passage": "בחוק הישראלי, זכות השביתה אינה זכות מוחלטת: היא מעוגנת בפסיקה כזכות יסוד, אך מוגבלת במקרים של שירות חיוני כגון חשמל, מים וחירום רפואי. במקרה של סכסוך עבודה בשירות חיוני, בית הדין לעבודה רשאי להורות על חזרה לעבודה תוך ניהול משא ומתן מקביל. הפרת צו כזה חושפת את הארגון והעובדים לקנסות וסנקציות משפטיות.",
        "question": "על פי הקטע, מה קורה כאשר בית הדין מורה על חזרה לעבודה בשירות חיוני ועובדים מפרים את הצו?",
        "options": [
            "הם חשופים לקנסות וסנקציות משפטיות.",
            "השביתה נחשבת חוקית לחלוטין.",
            "הדיון מועבר אוטומטית לבית המשפט העליון.",
            "הארגון מקבל פיצוי מהמדינה.",
        ],
        "correct": 0,
        "reasons": [
            "זוהי התוצאה המוזכרת במפורש בסוף הקטע.",
            "סותר את הקטע - הפרת צו אינה חוקית.",
            "הקטע לא מציין מעבר לבית המשפט העליון.",
            "הקטע לא מזכיר פיצוי כזה.",
        ],
        "explanation": "השורה האחרונה בקטע מציינת במפורש \"קנסות וסנקציות משפטיות\". תשובות אחרות הן הוספה או היפוך של מה שנאמר.",
    },
    {
        "passage": "משבר האקלים מואץ על ידי שני לחצים מרכזיים: עלייה בריכוז גזי חממה באטמוספרה, בעיקר פחמן דו-חמצני ומתאן, והרס מערכות אקולוגיות שסופגות באופן טבעי חלק מהפחמן, כגון יערות הגשם ואזורי בִּיצה. הפתרונות המוצעים נחלקים למיתון (הקטנת פליטות ומעבר לאנרגיות מתחדשות) ולהסתגלות (הכנת ערים ותשתיות לעמידה בהשפעות האקלים שמתרחשות בכל מקרה).",
        "question": "איזה זיווג מייצג בצורה הכי מדויקת את שני סוגי הפתרונות שהקטע מציג?",
        "options": [
            "מיתון (צמצום פליטות) והסתגלות (הכנה להשפעות).",
            "פיתוח טכנולוגיות חדשות וחיסול מקיף של התעשייה.",
            "שתיקת העולם הפוליטי ופעולה כלכלית בלבד.",
            "חיסון אקלימי ואסיפה מדעית בינלאומית.",
        ],
        "correct": 0,
        "reasons": [
            "הזיווג הנכון בדיוק כפי שהקטע מגדיר אותו.",
            "אינו מוזכר בקטע.",
            "אינו מוזכר בקטע.",
            "אינו מוזכר בקטע.",
        ],
        "explanation": "הקטע מחלק במפורש לשני סוגי פתרונות - מיתון והסתגלות - ומגדיר כל אחד מהם. התשובות האחרות הן המצאות.",
    },
    {
        "passage": "תיאוריית הקיבולת הקוגניטיבית טוענת שלזיכרון העבודה של האדם יש מגבלה מוגדרת (לרוב 4 עד 7 פריטי מידע בו-זמנית) ושהמוח מפצה על המגבלה על ידי קיבוץ מידע ליחידות בעלות משמעות (chunking). לכן, זכירת מספר טלפון בן 10 ספרות קשה כשמוצגת כסדרת ספרות מנותקות, אך הופכת לקלה בהרבה אם מוצגת כשלוש-ארבע קבוצות ספרות עם משמעות לוקאלית.",
        "question": "איזה עיקרון מתאר הקטע?",
        "options": [
            "קיבוץ מידע ליחידות משמעותיות (chunking) מגדיל את יכולת הזכירה בפועל.",
            "זיכרון העבודה הוא בלתי מוגבל אם מתאמנים מספיק.",
            "זכירת מספרי טלפון אפשרית רק באמצעות מכשירים חיצוניים.",
            "קיבוץ מידע מקשה על הזכירה.",
        ],
        "correct": 0,
        "reasons": [
            "זה בדיוק מה שהקטע מתאר כפיצוי של המוח על המגבלה.",
            "סתירה לקטע שאומר שיש מגבלה מוגדרת.",
            "אינו טענת הקטע.",
            "ההפך מהקטע - קיבוץ דווקא מקל.",
        ],
        "explanation": "הקטע מציין במפורש שהמוח מפצה על המגבלה באמצעות קיבוץ, והדוגמה של מספר הטלפון מדגימה שקיבוץ מקל.",
    },
    {
        "passage": "כוכב לכת שנמצא מחוץ למערכת השמש שלנו נקרא אקסופלנטה. עד תחילת שנות התשעים לא היה אישור ישיר לקיומם, ומאז התגלו אלפים. רוב הגילויים מתבצעים בשיטת המעבר: מודדים את הירידה בבהירות של כוכב כאשר הפלנטה עוברת בינו לבין הצופה. השיטה דורשת זווית התבוננות מדויקת, לכן היא מגלה רק חלק קטן מהאקסופלנטות שבאמת קיימות.",
        "question": "מהי המגבלה העיקרית של שיטת המעבר, לפי הקטע?",
        "options": [
            "היא דורשת זווית התבוננות מדויקת ולכן מגלה רק חלק מהאקסופלנטות.",
            "היא עובדת רק עבור אקסופלנטות גדולות במיוחד.",
            "היא דורשת ציוד ייחודי שנמצא רק בבסיסים צבאיים.",
            "אין לה שום מגבלה - היא מגלה את כל האקסופלנטות שקיימות.",
        ],
        "correct": 0,
        "reasons": [
            "זה בדיוק מה שהמשפט האחרון בקטע אומר.",
            "הקטע אינו מציין את גודל הפלנטה כמגבלה של השיטה.",
            "אינו מוזכר בקטע.",
            "סותר את הקטע ישירות.",
        ],
        "explanation": "הקטע מציין במפורש שהשיטה דורשת זווית מדויקת, ולכן מגלה רק חלק מהאקסופלנטות. הדיוק של תשובה בשאלת הבנת הנקרא מחייב להישען על טקסט בלבד.",
    },
    {
        "passage": "הסופר יוסף ברנר נחשב לאחד מאבות הספרות העברית המודרנית. הוא כתב פרוזה, מסות ותרגם לעברית מספר יצירות מהספרות הרוסית. יצירתו מתייחדת בחוסר הפשרנות שלה, בהעדר רומנטיזציה של החיים בארץ ישראל של תחילת המאה ה-20, ובדמות של גיבור חלש, מהוסס ולעיתים כושל. ברנר נרצח ב-1921 בפרעות יפו.",
        "question": "מה מאפיין את גיבוריו של ברנר ביצירתו, לפי הקטע?",
        "options": [
            "דמות חלשה, מהוססת ולעיתים כושלת.",
            "דמות גיבורית ללא רבב.",
            "דמות של ממציא גאון.",
            "דמות של מצביא צבאי.",
        ],
        "correct": 0,
        "reasons": [
            "זה בדיוק התיאור בקטע.",
            "ההפך מהקטע - אין רומנטיזציה.",
            "אינו מוזכר בקטע.",
            "אינו מוזכר בקטע.",
        ],
        "explanation": "המשפט במרכז הקטע מגדיר את הגיבור של ברנר: \"חלש, מהוסס ולעיתים כושל\".",
    },
    {
        "passage": "בחברות עירוניות מודרניות ההון החברתי - הקשרים, האמון והנורמות המשותפות בין אנשים - נמצא בירידה, לפי מחקרים סוציולוגיים משנות ה-90 ואילך. הירידה מתבטאת בפחות הצטרפות למועדונים, בפחות התנדבות, ובפחות מפגשים לא פורמליים עם שכנים. בין הגורמים המוצעים: עבודה ממושכת, פרבור, תקשורת דיגיטלית שמחליפה אינטראקציה פיזית, וקושי הולך וגובר במימון פנאי קהילתי.",
        "question": "איזה מהגורמים הבאים אינו צוין בקטע כאחד הגורמים לירידה בהון החברתי?",
        "options": [
            "ירידה בלידות.",
            "עבודה ממושכת.",
            "פרבור (הגירה לפרברים).",
            "תקשורת דיגיטלית שמחליפה אינטראקציה פיזית.",
        ],
        "correct": 0,
        "reasons": [
            "זהו הגורם היחיד שלא מופיע ברשימת הגורמים בקטע.",
            "מופיע ברשימה בקטע.",
            "מופיע ברשימה בקטע.",
            "מופיע ברשימה בקטע.",
        ],
        "explanation": "הקטע מונה ארבעה גורמים: עבודה ממושכת, פרבור, תקשורת דיגיטלית, וקושי במימון פנאי. ירידה בלידות אינה ברשימה - זו הכניסה המיותרת.",
    },
]


VERBAL_ANALOGY_BANK = [
    {"pair": ("מים", "צמא"), "target": "מזון", "answer": "רעב",
     "distract": ["אכילה", "תזונה", "קיבה"],
     "relation": "פעולה הגורמת להעלמת התחושה: מים מרווים צמא, מזון משביע רעב."},
    {"pair": ("ספר", "סופר"), "target": "סימפוניה", "answer": "מלחין",
     "distract": ["נגן", "מנצח", "מבצע"],
     "relation": "יצירה ליוצר שלה: ספר נכתב על ידי סופר, סימפוניה נכתבת על ידי מלחין."},
    {"pair": ("גזע", "עץ"), "target": "שלד", "answer": "אדם",
     "distract": ["גולגולת", "ריאה", "בטן"],
     "relation": "מבנה תומך לישות שלמה: הגזע תומך בעץ, השלד תומך באדם."},
    {"pair": ("רופא", "בית חולים"), "target": "שופט", "answer": "בית משפט",
     "distract": ["משרד עורכי דין", "משטרה", "ועדת חקירה"],
     "relation": "בעל מקצוע למוסד שבו הוא עובד: רופא בבית חולים, שופט בבית משפט."},
    {"pair": ("פחד", "אומץ"), "target": "עצב", "answer": "שמחה",
     "distract": ["דיכאון", "בכי", "אבל"],
     "relation": "זוג רגשות מנוגדים: פחד מול אומץ, עצב מול שמחה."},
    {"pair": ("עט", "כתיבה"), "target": "מברשת", "answer": "ציור",
     "distract": ["ציירת", "קנבס", "צבע"],
     "relation": "כלי לפעולה שהוא מיועד לה: עט לכתיבה, מברשת לציור."},
    {"pair": ("דקה", "שעה"), "target": "מילימטר", "answer": "מטר",
     "distract": ["ס\"מ", "ק\"מ", "אורך"],
     "relation": "יחידת מידה קטנה ליחידה שמכילה פי כמה שלה (60 או 1000): דקה בתוך שעה, מילימטר בתוך מטר (אלף מילימטרים במטר אחד)."},
    {"pair": ("גוזל", "ציפור"), "target": "עגל", "answer": "פרה",
     "distract": ["שור", "חלב", "רפת"],
     "relation": "צאצא לבעל חיים בוגר מאותו המין: גוזל ציפור צעירה, עגל פרה צעירה."},
    {"pair": ("גלד", "פצע"), "target": "צלקת", "answer": "חתך",
     "distract": ["אבק", "פלסטר", "דם"],
     "relation": "תוצאה המגינה או מסמנת פגיעה קודמת: גלד מתפתח מעל פצע פתוח, צלקת נותרת לאחר חתך שהחלים."},
    {"pair": ("ספינה", "ים"), "target": "מטוס", "answer": "אוויר",
     "distract": ["ענן", "שמיים", "נמל תעופה"],
     "relation": "כלי תחבורה למדיום שבו הוא נע: ספינה נעה בים, מטוס נע באוויר."},
]


VERBAL_REASONING_BANK = [
    {
        "premises": "כל חתולים אוהבים דגים. מיצי היא חתולה.",
        "question": "איזו מסקנה נובעת מההנחות?",
        "answer": "מיצי אוהבת דגים.",
        "distractors": [
            "מיצי אינה אוהבת דגים.",
            "חלק מהחתולים אינם אוהבים דגים.",
            "כל האוהבים דגים הם חתולים.",
        ],
        "reasons": [
            "זה סילוגיזם תקף (modus ponens על אוכלוסייה): כל חבר באוכלוסייה נהנה מהתכונה, מיצי חברה, לכן נהנית.",
            "סותר את ההנחה.",
            "סותר את ההנחה.",
            "הפיכת כיוון הסילוגיזם (אישור של הניבא) - לא נובע מההנחות.",
        ],
        "rule": "כל חברי קבוצה בעלי תכונה, חבר שייך לקבוצה => לחבר יש התכונה."
    },
    {
        "premises": "אם יורד גשם, הדרך רטובה. הדרך אינה רטובה.",
        "question": "איזו מסקנה נובעת לוגית מההנחות?",
        "answer": "אין גשם כעת.",
        "distractors": [
            "יורד גשם.",
            "הדרך תהיה רטובה בעתיד.",
            "אין קשר בין גשם לרטיבות הדרך.",
        ],
        "reasons": [
            "זה modus tollens תקף: אם P אז Q, לא Q, לכן לא P.",
            "סותר את ההנחות (אם היה גשם הדרך הייתה רטובה).",
            "מעבר לנתונים - אין הסקה אפשרית על העתיד.",
            "סותר את ההנחה הראשונה.",
        ],
        "rule": "Modus tollens: אם P => Q, ו-Q לא מתקיים, אז P לא מתקיים."
    },
    {
        "premises": "חלק מהתלמידים הם ספורטאים. כל הספורטאים הם בעלי כושר.",
        "question": "איזו מסקנה חייבת להיות נכונה?",
        "answer": "חלק מהתלמידים הם בעלי כושר.",
        "distractors": [
            "כל התלמידים הם בעלי כושר.",
            "כל בעלי הכושר הם תלמידים.",
            "אין תלמידים בעלי כושר.",
        ],
        "reasons": [
            "המעבר הלוגי: תת-קבוצה (הספורטאים שהם גם תלמידים) בעלת תכונה כושר - לכן חלק מהתלמידים בעלי כושר.",
            "מחייב שכל הספורטאים = כל התלמידים, וזה לא נובע.",
            "הפיכה לא מוצדקת של הכיוון.",
            "סותר את מה שנובע לוגית.",
        ],
        "rule": "אם חלק מ-A שייכים ל-B וכל B בעלי תכונה X, אז חלק מ-A בעלי X."
    },
    {
        "premises": "אם לומדים, מצליחים במבחן. דני הצליח במבחן.",
        "question": "איזו מסקנה אפשר להסיק באופן הגיוני תקף?",
        "answer": "לא ניתן להסיק שדני למד - ייתכנו סיבות אחרות להצלחתו.",
        "distractors": [
            "דני למד.",
            "דני לא למד.",
            "דני יצליח שוב במבחן הבא.",
        ],
        "reasons": [
            "הזיהוי של הטעיית 'אישור הניבא' - P => Q ו-Q אינם מחייבים P.",
            "זוהי בדיוק הטעייה הלוגית של אישור הניבא.",
            "סותר את ההנחות אם היה לומד היה מצליח.",
            "מעבר לנתונים - אין הסקה על עתיד.",
        ],
        "rule": "P => Q + Q אינם מחייבים P. זוהי טעיית 'אישור הניבא' (affirming the consequent)."
    },
    {
        "premises": "כל נחשים הם זוחלים. אף זוחל אינו יונק.",
        "question": "איזו מסקנה חייבת להיות נכונה?",
        "answer": "אף נחש אינו יונק.",
        "distractors": [
            "חלק מהנחשים הם יונקים.",
            "כל היונקים הם נחשים.",
            "חלק מהזוחלים הם יונקים.",
        ],
        "reasons": [
            "שרשרת לוגית: נחשים ⊂ זוחלים, זוחלים ∩ יונקים = ∅, לכן נחשים ∩ יונקים = ∅.",
            "סותר את השרשרת הלוגית.",
            "הפיכה לא מוצדקת.",
            "סותר את ההנחה 'אף זוחל אינו יונק'.",
        ],
        "rule": "אם A ⊂ B ו-B לא חותך C, אז A לא חותך C."
    },
    {
        "premises": "בחדר יש בדיוק 5 אנשים. כל אחד לחץ יד עם כל אחד אחר פעם אחת.",
        "question": "כמה לחיצות ידיים התבצעו בסך הכל?",
        "answer": "10 לחיצות ידיים.",
        "distractors": [
            "5 לחיצות ידיים.",
            "25 לחיצות ידיים.",
            "20 לחיצות ידיים.",
        ],
        "reasons": [
            "נוסחת זוגות: n*(n-1)/2 = 5*4/2 = 10 לחיצות.",
            "ספירת לחיצות כאילו כל אדם לחץ רק אחת, בלי להתחשב בזוגות.",
            "סופרים לחיצת כל אדם עם 5 כולל עצמו (שגוי) ובלי חלוקה בשתיים.",
            "סופרים לחיצת כל אדם עם 4 אחרים בלי חלוקה בשתיים - כל לחיצה נספרת פעמיים.",
        ],
        "rule": "מספר לחיצות ייחודיות בין n אנשים: C(n,2) = n(n-1)/2."
    },
    {
        "premises": "דנה גבוהה מרוני. רוני גבוהה ממאיה. עינת גבוהה מדנה.",
        "question": "מי הגבוהה ביותר מבין הארבע?",
        "answer": "עינת.",
        "distractors": [
            "דנה.",
            "רוני.",
            "לא ניתן לדעת.",
        ],
        "reasons": [
            "שרשרת גבהים תקפה: עינת > דנה > רוני > מאיה. עינת גבוהה מכולן.",
            "דנה גבוהה מרוני ומאיה אך עינת גבוהה ממנה.",
            "רוני פחות גבוהה מדנה ומעינת.",
            "הנתונים מספיקים לקביעה חד-משמעית.",
        ],
        "rule": "בשרשרת יחסים טרנזיטיביים (גבוה מ-), האיבר שגבוה מהראש של השרשרת הוא הגבוה ביותר."
    },
    {
        "premises": "אם זה סוף שבוע, המשרד סגור. אם המשרד סגור, הטלפון לא נענה.",
        "question": "מה נובע לוגית אם זה סוף שבוע?",
        "answer": "הטלפון לא נענה.",
        "distractors": [
            "הטלפון נענה.",
            "זה לא סוף שבוע.",
            "המשרד פתוח.",
        ],
        "reasons": [
            "שרשרת קונדיציונלית תקפה (hypothetical syllogism): אם P => Q ו-Q => R, אז P => R.",
            "סותר את השרשרת.",
            "סותר את ההנחה המקורית.",
            "סותר את ההנחה הראשונה.",
        ],
        "rule": "Hypothetical syllogism: אם P => Q וגם Q => R, אז P => R."
    },
    {
        "premises": "בקבוצת מחקר יש 20 חוקרים. 12 דוברים אנגלית, 10 דוברים ספרדית, ו-5 דוברים את שתי השפות.",
        "question": "כמה חוקרים אינם דוברים אף אחת משתי השפות?",
        "answer": "3 חוקרים.",
        "distractors": [
            "0 חוקרים.",
            "5 חוקרים.",
            "7 חוקרים.",
        ],
        "reasons": [
            "לפי כלל ההכלה והאיחוד: דוברי לפחות שפה אחת = 12 + 10 - 5 = 17. לא דוברים אף אחת = 20 - 17 = 3.",
            "התעלמות מכך שחלק אינם דוברים אף שפה.",
            "שגיאה בחשבון - סיכום אנגלית וספרדית בלבד.",
            "חסרה החסרה של דוברי השתיים כאשר מחשבים את המספר של לא דוברי אף אחת.",
        ],
        "rule": "כלל האיחוד: |A ∪ B| = |A| + |B| - |A ∩ B|. דוברי אף שפה = סך - דוברי לפחות אחת."
    },
    {
        "premises": "כל הדלתות הפתוחות מובילות למסדרון. חדר 7 מוביל למסדרון.",
        "question": "האם בהכרח דלת חדר 7 פתוחה?",
        "answer": "לא בהכרח - ייתכן מסלול אחר שמוביל למסדרון שלא דרך דלת פתוחה.",
        "distractors": [
            "כן, הדלת חייבת להיות פתוחה.",
            "כן, זה נובע ישירות מההנחה הראשונה.",
            "לא, הדלת בוודאות סגורה.",
        ],
        "reasons": [
            "ההנחה אומרת שדלתות פתוחות מובילות למסדרון, לא שכל דרך למסדרון היא דרך דלת פתוחה. זוהי טעיית 'אישור הניבא'.",
            "הטעייה - מהעובדה שדלתות פתוחות מובילות למסדרון, לא נובע שכל מי שמוביל שם היא דלת פתוחה.",
            "זוהי בדיוק הטעייה הלוגית - 'אישור הניבא'.",
            "קיצוני לכיוון השני - אי אפשר לקבוע סגירה גם כן.",
        ],
        "rule": "P => Q ו-Q אינם מחייבים P. אולי יש P' נוסף שגם מוביל ל-Q."
    },
]


# ---------------------------------------------------------------------------
# Hand-authored graduate-level reasoning items
# ---------------------------------------------------------------------------


HARD_REASONING_BANK = [
    {
        "subdomain": "bayesian_inference",
        "title": "בדיקה רפואית - הסתברות אפוסטריורית",
        "skill": "חישוב הסתברות מותנית (Bayes) עם שיעור בסיס נמוך",
        "chapter": "חשיבה בייסיאנית",
        "prompt": "אדם קיבל תוצאה חיובית. מהי ההסתברות (לכל 100 תוצאות חיוביות) שהוא אכן חולה?",
        "stimulus_html": (
            '<div style="padding:14px 18px;background:#F9FAFB;border-right:3px solid #0D4D7A;font-size:14px;line-height:1.75;">'
            'באוכלוסייה נתונה <b>1 מתוך 1000</b> אנשים חולים במחלה X.<br>'
            'בדיקה למחלה מזהה 99% מהחולים (רגישות = 0.99) ונותנת 5% תוצאות חיוביות שגויות אצל בריאים (false positive = 0.05).'
            '</div>'
        ),
        "options": ["כ-2%", "99%", "95%", "50%"],
        "correct_idx": 0,
        "reasons": [
            "מתוך 100000 בדיקות: 100 חולים ⇒ 99 חיוביים אמיתיים; 99900 בריאים ⇒ 4995 חיוביים שגויים. סה\"כ חיוביים ≈ 5094, מהם רק 99 באמת חולים. 99/5094 ≈ 1.94%.",
            "זו הרגישות - ההסתברות לתוצאה חיובית אם חולה. לא רלוונטית כאן.",
            "זה 100% פחות שיעור ה-false positive, לא הסתברות מותנית.",
            "ניחוש ללא תלות בשיעור הבסיס. שיעור הבסיס הוא דומיננטי כשהוא קטן מאוד.",
        ],
        "rule": "Bayes: P(חולה|חיובי) = P(חיובי|חולה)*P(חולה) / P(חיובי). כאשר P(חולה) נמוך, הערך המותנה נשאר נמוך גם עם רגישות גבוהה.",
        "explanation": "לפי Bayes: המכנה (סך החיוביים) נשלט על ידי בריאים שחיוביים בטעות, לא על ידי חולים אמיתיים. התוצאה ~2%.",
        "tip": "כאשר שיעור הבסיס נמוך (<<1%), הסתכל קודם על מספר ה-false positives הצפוי. אם הוא גבוה בהרבה ממספר החולים האמיתיים, ההסתברות האפוסטריורית תהיה נמוכה.",
        "difficulty": "advanced", "time_sec": 150,
    },
    {
        "subdomain": "conjunction_fallacy",
        "title": "לינדה - שגיאת הצירוף",
        "skill": "זיהוי של conjunction fallacy (Tversky & Kahneman)",
        "chapter": "חשיבה הסתברותית",
        "prompt": "איזו טענה היא ההסתברות הגבוהה ביותר?",
        "stimulus_html": (
            '<div style="padding:14px 18px;background:#F9FAFB;border-right:3px solid #0D4D7A;font-size:14px;line-height:1.75;">'
            'לינדה בת 31, רווקה, אסרטיבית, ומאוד חכמה. היא סיימה תואר ראשון בפילוסופיה. '
            'כסטודנטית, היא התעניינה עמוקות בנושאי אפליה וצדק חברתי, והשתתפה גם בהפגנות נגד אנרגיה גרעינית.'
            '</div>'
        ),
        "options": [
            "לינדה היא פקידת בנק.",
            "לינדה היא פקידת בנק ופעילה בתנועה פמיניסטית.",
            "לינדה פעילה בתנועה פמיניסטית.",
            "לינדה היא פקידת בנק שהפסיקה פעילות פמיניסטית.",
        ],
        "correct_idx": 0,
        "reasons": [
            "P(A) >= P(A ∩ B) תמיד. כל צירוף של שתי טענות הוא תת-קבוצה של כל אחת מהן, ולכן הסתברותו קטנה או שווה.",
            "זהו המלכוד הקלאסי: אנשים בוחרים בזה כי התיאור מתאים, אך P(A ∩ B) <= P(A). לא ניתן ש-A ∩ B יהיה גדול מ-A.",
            "טענה סבירה אינטואיטיבית, אך איננה שולטת על א' - בוחרים את אחת משתי שנוגדות את פקידה.",
            "זה תת-קבוצה של א' עם הגבלה נוספת, ולכן קטן.",
        ],
        "rule": "חוק הצירוף של ההסתברות: P(A ∩ B) <= min(P(A), P(B)). ניסוח של טענה פרטית יותר מוריד את הסתברותה.",
        "explanation": "זו שגיאת הצירוף (Tversky & Kahneman, 1983). התיאור מרגיש 'מתאים' לצירוף, אך הסתברותית האפשרות הרחבה ביותר (פקידת בנק בלבד) היא הגבוהה ביותר.",
        "tip": "בכל פעם שאתה רואה 'X וגם Y', ההסתברות שלה קטנה או שווה להסתברות של 'X' לבדה.",
    },
    {
        "subdomain": "base_rate_neglect",
        "title": "שגיאת בסיס - בעיית המוניות",
        "skill": "שילוב נכון של שיעור בסיס עם עדות",
        "chapter": "חשיבה בייסיאנית",
        "prompt": "מהי ההסתברות שהמונית הייתה כחולה באמת?",
        "stimulus_html": (
            '<div style="padding:14px 18px;background:#F9FAFB;border-right:3px solid #0D4D7A;font-size:14px;line-height:1.75;">'
            'בעיר יש שתי חברות מוניות: <b>85% ירוקות, 15% כחולות</b>. בלילה התרחשה תאונת פגע וברח של מונית. '
            'עד זיהה את המונית כ-<b>כחולה</b>. בבדיקה מבוקרת, העד מזהה נכון צבעים בלילה ב-<b>80% מהמקרים</b>.'
            '</div>'
        ),
        "options": ["כ-41%", "80%", "15%", "68%"],
        "correct_idx": 0,
        "reasons": [
            "Bayes: P(כחולה|ראה כחולה) = (0.15 × 0.80) / (0.15 × 0.80 + 0.85 × 0.20) = 0.12 / 0.29 ≈ 41%.",
            "רק אמינות העד, מתעלם לחלוטין משיעור הבסיס. זו בדיוק שגיאת הבסיס.",
            "רק שיעור הבסיס, מתעלם מהעדות.",
            "ניחוש שלא נובע מחישוב.",
        ],
        "rule": "כאשר שיעור הבסיס נמוך, אפילו עד אמין יחסית נותן הסתברות אפוסטריורית נמוכה.",
        "explanation": "התשובה הנכונה היא ~41%, הרבה פחות מ-80% האינטואיטיביים. בעיה קלאסית של Tversky & Kahneman שמדגימה את שגיאת הבסיס.",
        "tip": "כש-'עדות אמינה' נראית מכריעה, בדוק תמיד את שיעור הבסיס של האירוע. אם הוא נמוך, ההסתברות האפוסטריורית נותרת נמוכה.",
        "difficulty": "advanced", "time_sec": 120,
    },
    {
        "subdomain": "simpsons_paradox",
        "title": "פרדוקס Simpson - התקבלות ללימודים",
        "skill": "זיהוי של פרדוקס Simpson - היפוך מגמה באיחוד תת-קבוצות",
        "chapter": "חשיבה סטטיסטית מתקדמת",
        "prompt": "מה המסקנה הנכונה ביותר?",
        "stimulus_html": (
            '<div style="padding:14px 18px;background:#F9FAFB;border-right:3px solid #0D4D7A;font-size:14px;line-height:1.75;">'
            'אוניברסיטה בוחנת בעיית הטיית מגדר בקבלה לתואר שני.<br><br>'
            '<table style="border-collapse:collapse;margin-top:6px;"><tr style="background:#E5E7EB"><th style="padding:4px 10px;border:1px solid #9CA3AF">מחלקה</th><th style="padding:4px 10px;border:1px solid #9CA3AF">נשים נרשמו</th><th style="padding:4px 10px;border:1px solid #9CA3AF">נשים התקבלו (%)</th><th style="padding:4px 10px;border:1px solid #9CA3AF">גברים נרשמו</th><th style="padding:4px 10px;border:1px solid #9CA3AF">גברים התקבלו (%)</th></tr>'
            '<tr><td style="padding:4px 10px;border:1px solid #9CA3AF">הנדסה (קשה)</td><td style="padding:4px 10px;border:1px solid #9CA3AF">100</td><td style="padding:4px 10px;border:1px solid #9CA3AF">30%</td><td style="padding:4px 10px;border:1px solid #9CA3AF">900</td><td style="padding:4px 10px;border:1px solid #9CA3AF">25%</td></tr>'
            '<tr><td style="padding:4px 10px;border:1px solid #9CA3AF">חינוך (קל)</td><td style="padding:4px 10px;border:1px solid #9CA3AF">900</td><td style="padding:4px 10px;border:1px solid #9CA3AF">80%</td><td style="padding:4px 10px;border:1px solid #9CA3AF">100</td><td style="padding:4px 10px;border:1px solid #9CA3AF">75%</td></tr>'
            '<tr style="background:#F3F4F6"><td style="padding:4px 10px;border:1px solid #9CA3AF">סה"כ</td><td style="padding:4px 10px;border:1px solid #9CA3AF">1000</td><td style="padding:4px 10px;border:1px solid #9CA3AF">75%</td><td style="padding:4px 10px;border:1px solid #9CA3AF">1000</td><td style="padding:4px 10px;border:1px solid #9CA3AF">30%</td></tr>'
            '</table>'
            '</div>'
        ),
        "options": [
            "בכל מחלקה בנפרד נשים מתקבלות בשיעור גבוה מגברים; ההבדל המצטבר נובע מכך שנשים נרשמו בעיקר למחלקה שקל יותר להתקבל אליה.",
            "האוניברסיטה מפלה גברים בצורה שיטתית ברמת המחלקה.",
            "קיימת הטיה כלפי נשים בכל רמה של ניתוח.",
            "הנתונים לא עקביים; הטבלה חייבת להכיל טעות חישובית.",
        ],
        "correct_idx": 0,
        "reasons": [
            "זהו פרדוקס Simpson: בכל מחלקה נשים מתקבלות יותר (30>25, 80>75) אך סה\"כ נשים מתקבלות יותר (75% לעומת 30%) כי הן בחרו ברובן במחלקה שקל להתקבל אליה.",
            "ההפך הוא הנכון - בכל מחלקה נשים מתקבלות יותר. המסקנה המצטברת מטעה.",
            "זה מתאר את הסכום בלבד, לא את תמונת התת-קבוצות שהיא ההיפך.",
            "הנתונים עקביים: סכום משוקלל של 30% מתוך 100 ו-80% מתוך 900 אכן נותן 75%.",
        ],
        "rule": "פרדוקס Simpson: מגמה שמופיעה בכל תת-קבוצה יכולה להתהפך כשמאגדים אותן, אם יש משתנה מתווך (כאן: קושי מחלקה) שמתפלג לא אחיד.",
        "explanation": "זו גרסה של בעיית ברקלי 1973. בכל מחלקה הנשים מתקבלות יותר - אך הן נרשמו למחלקה הקלה (חינוך) ב-900 מול 100 גברים, בעוד הגברים נרשמו להנדסה. כש-X של נשים התקבלו למחלקה הקלה והנדסה היא קשה, הממוצע המשוקלל מטעה.",
        "tip": "כשרואים טבלה מסוכמת + פילוח - תמיד בדוק אם הפילוח מספר סיפור הפוך. פרדוקס Simpson שכיח במחקרים רפואיים וחברתיים.",
        "difficulty": "advanced", "time_sec": 180,
    },
    {
        "subdomain": "weighted_average_trap",
        "title": "ממוצע משוקלל - הטיית המשקל",
        "skill": "הימנעות מממוצע פשוט של ממוצעים (לא משוקלל)",
        "chapter": "חישובים סטטיסטיים",
        "prompt": "מהו הציון הממוצע של כלל הכיתה המאוחדת?",
        "stimulus_html": (
            '<div style="padding:14px 18px;background:#F9FAFB;border-right:3px solid #0D4D7A;font-size:14px;line-height:1.75;">'
            'שתי קבוצות התאחדו לכיתה אחת:<br>'
            '• קבוצה A: ממוצע 60, מספר סטודנטים 40.<br>'
            '• קבוצה B: ממוצע 90, מספר סטודנטים 10.<br>'
            'מה הציון הממוצע של כלל הכיתה המאוחדת (50 סטודנטים)?'
            '</div>'
        ),
        "options": ["66", "75", "78", "65"],
        "correct_idx": 0,
        "reasons": [
            "ממוצע משוקלל: (60×40 + 90×10) / 50 = (2400 + 900) / 50 = 3300/50 = 66.",
            "טעות קלאסית: ממוצע של ממוצעים (60+90)/2 = 75. שגוי כי הקבוצות אינן שוות גודל.",
            "ניחוש לא מבוסס.",
            "קרוב לתשובה הנכונה אך לא מדויק.",
        ],
        "rule": "ממוצע של ממוצעים שווה לממוצע המשוקלל רק אם המשקלים (גדלי הקבוצות) זהים.",
        "explanation": "התשובה הנכונה היא 66, לא 75. הקבוצה הגדולה (A עם 40 סטודנטים) משפיעה פי 4 יותר מהקטנה. ממוצע משוקלל הוא הדרך היחידה הנכונה.",
        "tip": "כשמאחדים ממוצעים - תמיד שקלל לפי גודל הקבוצות. אם לא נתונים גדלים, ערך הממוצע המצטבר אינו מוגדר.",
        "difficulty": "hard", "time_sec": 90,
    },
    {
        "subdomain": "quantifier_negation",
        "title": "שלילה לוגית של קוונטיפיקטור אוניברסלי",
        "skill": "שלילה נכונה של 'לכל... קיים' ולהיפך",
        "chapter": "לוגיקה פורמלית",
        "prompt": "מהי השלילה הלוגית הנכונה של הטענה: 'כל ההנהגים הוותיקים נהגו בזהירות'?",
        "stimulus_html": (
            '<div style="padding:14px 18px;background:#F9FAFB;border-right:3px solid #0D4D7A;font-size:14px;line-height:1.75;">'
            'שלילה לוגית של טענה S היא טענה T כך ש-T נכונה בדיוק אם S שגויה. '
            'יש להבחין בין שלילה לוגית פורמלית לבין "ההפך" הדיבורי.'
            '</div>'
        ),
        "options": [
            "קיים לפחות נהג ותיק אחד שלא נהג בזהירות.",
            "אף נהג ותיק לא נהג בזהירות.",
            "כל הנהגים הוותיקים לא נהגו בזהירות.",
            "כל ההנהגים שלא נהגו בזהירות אינם ותיקים.",
        ],
        "correct_idx": 0,
        "reasons": [
            "שלילה של '∀x P(x)' היא '∃x ¬P(x)'. 'כל x הוא P' נשלל ע\"י 'קיים x לפחות אחד שאינו P'.",
            "זו טענה חזקה בהרבה - שלילה אוניברסלית במקום קיום. היא מרמזת שאין אף דוגמה, אך לשלילת האוריג' מספיק אפילו דוגמה אחת.",
            "זו שלילת הנושא ללא שלילת הקוונטיפיקטור - שגוי לוגית.",
            "זו היפוך (אם P אז Q => אם לא Q אז לא P) המאשר את הטענה המקורית, לא שלילתה.",
        ],
        "rule": "¬(∀x P(x)) ≡ ∃x ¬P(x). שלילת 'לכל' היא 'קיים לפחות אחד שלא'.",
        "explanation": "כדי שהטענה 'כל x הוא P' תהיה שגויה, מספיק שימצא דוגמה אחת של x שאינו P. לא צריך שכל ה-x לא יהיו P. זו הבחנה חשובה בלוגיקה פורמלית.",
        "tip": "להמיר כל טענה למבנה פורמלי (∀/∃) לפני שמחשבים שלילה. זה מונע הגזמות של 'כל ההפך'.",
        "difficulty": "advanced", "time_sec": 90,
    },
    {
        "subdomain": "conditional_probability_chain",
        "title": "שרשרת הסתברויות מותנות",
        "skill": "כפל הסתברויות מותנות בשרשרת עצמאית חסרת",
        "chapter": "הסתברות מותנית",
        "prompt": "מהי ההסתברות שהפרויקט יצליח במלואו (כל שלושת השלבים)?",
        "stimulus_html": (
            '<div style="padding:14px 18px;background:#F9FAFB;border-right:3px solid #0D4D7A;font-size:14px;line-height:1.75;">'
            'הצלחת פרויקט תלויה בשלושה שלבים עצמאיים מותנים:<br>'
            '• שלב 1 - הצגה: הסתברות הצלחה 70%.<br>'
            '• שלב 2 - תלוי בהצלחת 1: בהנחה שהוצג בהצלחה, הסתברות לאישור תקציב = 60%.<br>'
            '• שלב 3 - תלוי בהצלחת 2: בהנחה שהתקציב אושר, הסתברות קבלה בשוק = 50%.'
            '</div>'
        ),
        "options": ["21%", "60%", "50%", "180%"],
        "correct_idx": 0,
        "reasons": [
            "הצלחה כוללת = P(1) × P(2|1) × P(3|2) = 0.70 × 0.60 × 0.50 = 0.21 = 21%.",
            "זו רק ההסתברות של שלב 2 בהנחה ששלב 1 הצליח - לא מכלילה את שלב 1 ו-3.",
            "זו רק ההסתברות של שלב 3 בהנחה ששלב 2 הצליח.",
            "סכום שגוי של אחוזים. אסור לסכום אחוזים בשרשרת עצמאית - צריך לכפול.",
        ],
        "rule": "P(A ∩ B ∩ C) = P(A) × P(B|A) × P(C|B∩A) בשרשרת של אירועים מותנים.",
        "explanation": "0.70 × 0.60 × 0.50 = 0.21. סכום של אחוזים בשרשרת עצמאית הוא טעות נפוצה - בפועל הם מתכפלים ולכן ירדים מהר. פרויקט שדורש הצלחה של 3 שלבים נפרדים עם סיכוי 50-70% כל אחד, סיכויי הצלחתו הכוללת נמוכים.",
        "tip": "אירועים עצמאיים: לכפול. אירועים שאחד מהם בלבד צריך להתרחש: לסכום (או משלים: 1 - מכפלת כשלונות).",
        "difficulty": "hard", "time_sec": 60,
    },
    {
        "subdomain": "argument_hidden_assumption",
        "title": "זיהוי הנחה סמויה בטיעון",
        "skill": "ניתוח טיעון: איתור הנחה שהחסרונה הורסת את הטיעון",
        "chapter": "ניתוח טיעונים",
        "prompt": "מהי ההנחה הסמויה שחייבת להיות נכונה כדי שהמסקנה תעמוד?",
        "stimulus_html": (
            '<div style="padding:14px 18px;background:#F9FAFB;border-right:3px solid #0D4D7A;font-size:14px;line-height:1.75;">'
            '<div style="font-weight:600;margin-bottom:6px;">טיעון:</div>'
            'חברת סטארטאפ X הכפילה את הרווחיות שלה אחרי שהעבירה את כל העובדים לעבודה מהבית. '
            'לכן, חברות שרוצות לשפר רווחיות צריכות גם הן לעבור לעבודה מהבית.'
            '</div>'
        ),
        "options": [
            "המנגנונים שהובילו לעלייה ברווחיות ב-X יעבדו באופן דומה גם בחברות אחרות (אין משתנים ייחודיים ל-X).",
            "חברה X הייתה הראשונה שעברה למודל זה.",
            "עובדים מעדיפים לעבוד מהבית.",
            "הוצאות המשרד של חברות אחרות גבוהות משל X.",
        ],
        "correct_idx": 0,
        "reasons": [
            "זוהי ההנחה הקריטית: ההמלצה מניחה שמה שעבד ב-X יעבוד גם במקום אחר. אם X ייחודית (למשל: כל העובדים מהנדסי תוכנה בכירים), העצה לא מכוונת.",
            "לא רלוונטית לתוקף הטיעון - האם X הייתה ראשונה או לא, לא משנה אם המנגנון כללי.",
            "הנחה פסיכולוגית שאינה חלק מהטיעון העסקי על רווחיות.",
            "לא נדרשת להצדיק את ההמלצה - גם אם הוצאות דומות, אולי X הצליחה מסיבה אחרת לגמרי.",
        ],
        "rule": "הנחה סמויה = ההנחה שבלעדיה הטיעון קורס. בטיעוני הכללה (X הצליח, לכן גם Y יצליח), ההנחה הקריטית היא שהמנגנון ניתן להכללה.",
        "explanation": "הטיעון קופץ מ-'עבד בחברה אחת' ל-'יעבוד בכל חברה'. ההנחה הנדרשת היא שהמנגנון אינו תלוי בנסיבות ייחודיות של X. ללא הנחה זו, אין הצדקה להמלצה הכללית.",
        "tip": "בטיעון הכללה או סיבתיות: שאל 'מה חייב להיות נכון כדי שהמסקנה תתקיים?' זו ההנחה. הסרתה הופכת את הטיעון לחסר תוקף.",
        "difficulty": "advanced", "time_sec": 90,
    },
    {
        "subdomain": "logical_equivalence",
        "title": "שקילות לוגית ושלילת קונדיציונל",
        "skill": "זיהוי של contrapositive לעומת converse/inverse",
        "chapter": "לוגיקה פורמלית",
        "prompt": "איזו טענה שקולה לוגית ל: 'אם ירד גשם, המטרייה שלי נפתחת'?",
        "stimulus_html": (
            '<div style="padding:14px 18px;background:#F9FAFB;border-right:3px solid #0D4D7A;font-size:14px;line-height:1.75;">'
            'שקילות לוגית: שתי טענות שקולות אם הן נכונות בדיוק באותם מקרים.<br>'
            'טענה קונדיציונלית P → Q יש לה ארבע גרסאות קשורות: קונברס, אינברס, קונטרפוזיטיב ושלילה מלאה.'
            '</div>'
        ),
        "options": [
            "אם המטרייה שלי לא נפתחה, לא ירד גשם.",
            "אם המטרייה שלי נפתחת, ירד גשם.",
            "אם לא ירד גשם, המטרייה שלי לא נפתחת.",
            "לא ייתכן שהמטרייה שלי נפתחת בלי שירד גשם.",
        ],
        "correct_idx": 0,
        "reasons": [
            "זה הקונטרפוזיטיב (contrapositive): P → Q שקול ל-¬Q → ¬P. הוא תמיד שקול למקור.",
            "זה הקונברס (converse): Q → P. לא שקול למקור! אולי המטרייה נפתחת גם במזג אוויר אחר.",
            "זה האינברס (inverse): ¬P → ¬Q. לא שקול למקור.",
            "זו שלילה של הקונברס, לא שלילה של המקור.",
        ],
        "rule": "P → Q שקול לקונטרפוזיטיב ¬Q → ¬P. הקונברס Q → P והאינברס ¬P → ¬Q אינם שקולים למקור.",
        "explanation": "רק הקונטרפוזיטיב שקול לוגית לקונדיציונל המקורי. זו טכניקה חשובה בהוכחות (reductio) ובזיהוי של היסקים שגויים.",
        "tip": "כשרואים 'אם P אז Q', נסח את הקונטרפוזיטיב (אם לא Q אז לא P) - זה תמיד נכון אם המקור נכון. הקונברס לרוב שגוי.",
        "difficulty": "advanced", "time_sec": 90,
    },
    {
        "subdomain": "argument_flaw",
        "title": "זיהוי פגם בטיעון סיבתי",
        "skill": "זיהוי של קפיצה מקורלציה לסיבתיות בטיעון",
        "chapter": "ניתוח טיעונים",
        "prompt": "מהו הפגם המרכזי בטיעון?",
        "stimulus_html": (
            '<div style="padding:14px 18px;background:#F9FAFB;border-right:3px solid #0D4D7A;font-size:14px;line-height:1.75;">'
            '<div style="font-weight:600;margin-bottom:6px;">טיעון:</div>'
            'במחקר תצפיתי נמצא שאנשים הקוראים לפני השינה ישנים טוב יותר מאנשים שגוללים ברשתות חברתיות. '
            'לכן, רופאי שינה ממליצים לקרוא לפני השינה כדי לטפל באינסומניה.'
            '</div>'
        ),
        "options": [
            "המחקר תצפיתי - לא ניתן לשלול משתנים מתווכים (למשל: אנשים חרדתיים נוטים לגלילה וגם לנדודי שינה).",
            "המחקר קטן מדי.",
            "לא ציינו את גיל הנבדקים.",
            "לא כל הקוראים ישנים טוב.",
        ],
        "correct_idx": 0,
        "reasons": [
            "זיהוי נכון של קפיצה אסורה: מקורלציה (תצפיתית) להמלצה טיפולית מצריכה הנחה סיבתית שהמחקר לא מוכיח. ייתכן משתנה מתווך.",
            "ניחוש לא מבוסס - המחקר לא צוין גודל.",
            "לא פגם לוגי - גיל ניתן להיות קווריאט אבל אינו הפגם המרכזי.",
            "לא פגם - הטענה היא על ממוצע, לא על כל קורא.",
        ],
        "rule": "מחקר תצפיתי מראה קשר, לא סיבתיות. המלצה טיפולית דורשת בדרך כלל ניסוי אקראי מבוקר (RCT).",
        "explanation": "הטיעון קופץ מ-'קוראים ישנים טוב' (תצפית) ל-'קריאה גורמת לשינה טובה' (סיבתיות) ואז ל-'קריאה תטפל באינסומניה' (התערבות). שתי הקפיצות שגויות ללא RCT. ייתכן שחרדה גורמת גם לגלילה וגם לנדודי שינה.",
        "tip": "בכל טיעון מסוג 'במחקר נמצא... לכן יש לעשות...' - בדוק האם המחקר תומך בסיבתיות (ניסוי מבוקר) או רק בקשר (תצפיתי).",
        "difficulty": "advanced", "time_sec": 90,
    },
]


def hard_reasoning(qi: int) -> Question:
    item = HARD_REASONING_BANK[(qi - 1) % len(HARD_REASONING_BANK)]
    cand = item["options"][:]
    reasons = item["reasons"][:]
    idx_list = list(range(4))
    RNG.shuffle(idx_list)
    opts = []
    for new_i, old_i in enumerate(idx_list):
        opts.append(Option(label=LABELS[new_i], text=cand[old_i], reason=reasons[old_i]))
    correct_idx = idx_list.index(item["correct_idx"])
    return Question(
        qid=f"H-{qi:03d}",
        domain="reasoning", subdomain=item["subdomain"],
        skill=item["skill"],
        difficulty=item.get("difficulty", "advanced"),
        expected_time_sec=item.get("time_sec", 90),
        chapter=item["chapter"],
        title=item["title"],
        prompt=item["prompt"],
        stimulus_svg="",
        stimulus_html=item["stimulus_html"],
        options=opts, correct_index=correct_idx,
        rule=item["rule"],
        explanation=item["explanation"],
        tip=item["tip"],
    )


def verbal_reading(qi: int) -> Question:
    item = VERBAL_READING_BANK[(qi - 1) % len(VERBAL_READING_BANK)]
    cand = item["options"][:]
    reasons = item["reasons"][:]
    idx_list = list(range(4))
    RNG.shuffle(idx_list)
    opts = []
    for new_i, old_i in enumerate(idx_list):
        opts.append(Option(label=LABELS[new_i], text=cand[old_i], reason=reasons[old_i]))
    correct_idx = idx_list.index(item["correct"])
    return Question(
        qid=f"W-RC-{qi:03d}",
        domain="verbal", subdomain="reading_comprehension",
        skill="הבנת הנקרא מקטע קצר",
        difficulty="hard", expected_time_sec=90,
        chapter="הבנת הנקרא",
        title=f"קטע קריאה {qi}",
        prompt=item["question"],
        stimulus_svg="",
        stimulus_html=f'<div class="passage" style="padding:12px 16px;background:#F9FAFB;border-right:3px solid #7C2D12;font-size:14px;line-height:1.7;">{html.escape(item["passage"])}</div>',
        options=opts, correct_index=correct_idx,
        rule="התשובה נמצאת במפורש או עולה בהסקה מהקטע; אין להוסיף ידע חיצוני.",
        explanation=item["explanation"],
        tip="סמן בראשך את המילים המרכזיות בשאלה, חזור לקטע ומצא את המשפט שעונה. התשובה הנכונה היא זו שלא מוסיפה ולא גורעת.",
    )


def verbal_analogy(qi: int) -> Question:
    item = VERBAL_ANALOGY_BANK[(qi - 1) % len(VERBAL_ANALOGY_BANK)]
    a, b = item["pair"]
    c = item["target"]
    correct_word = item["answer"]
    cand = [correct_word] + item["distract"][:3]
    reasons = [
        f"היחס בין {a} ל-{b} שווה ליחס בין {c} ל-{correct_word}.",
        f"מילה מעולם שונה - אינה שומרת את היחס.",
        f"מילה מעולם שונה - אינה שומרת את היחס.",
        f"מילה מעולם שונה - אינה שומרת את היחס.",
    ]
    idx_list = list(range(4))
    RNG.shuffle(idx_list)
    opts = []
    for new_i, old_i in enumerate(idx_list):
        opts.append(Option(label=LABELS[new_i], text=cand[old_i], reason=reasons[old_i]))
    correct_idx = idx_list.index(0)
    stim = (f'<div class="analogy-strip" style="font-size:22px;font-weight:700;text-align:center;'
            f'padding:16px;background:#F9FAFB;border-radius:8px;">'
            f'<span>{html.escape(a)}</span> : <span>{html.escape(b)}</span> '
            f':: <span>{html.escape(c)}</span> : <span style="color:#7C2D12">?</span>'
            f'</div>')
    return Question(
        qid=f"W-AN-{qi:03d}",
        domain="verbal", subdomain="verbal_analogy",
        skill="זיהוי יחס לשוני-מושגי בין זוגות מילים",
        difficulty="hard", expected_time_sec=55,
        chapter="אנלוגיות לשוניות",
        title=f"אנלוגיה לשונית {qi}",
        prompt="זהה את היחס בין המילה הראשונה לשנייה, והחל את אותו יחס על המילה השלישית.",
        stimulus_svg="",
        stimulus_html=stim,
        options=opts, correct_index=correct_idx,
        rule=item["relation"],
        explanation=f"היחס: {item['relation']} לכן {c} : {correct_word}.",
        tip="נסח את היחס במילים לפני שאתה בוחר תשובה. אם קשה לנסח - סימן שאולי בחרת שתי מילים לא קשורות באמת.",
    )


def verbal_reasoning(qi: int) -> Question:
    item = VERBAL_REASONING_BANK[(qi - 1) % len(VERBAL_REASONING_BANK)]
    cand = [item["answer"]] + item["distractors"][:3]
    reasons = item["reasons"]
    idx_list = list(range(4))
    RNG.shuffle(idx_list)
    opts = []
    for new_i, old_i in enumerate(idx_list):
        opts.append(Option(label=LABELS[new_i], text=cand[old_i], reason=reasons[old_i]))
    correct_idx = idx_list.index(0)
    stim = (f'<div class="premises" style="padding:12px 16px;background:#FFF7ED;'
            f'border-right:3px solid #7C2D12;font-size:15px;line-height:1.7;">'
            f'<div style="font-weight:600;margin-bottom:6px;">הנחות:</div>'
            f'{html.escape(item["premises"])}</div>')
    return Question(
        qid=f"W-RS-{qi:03d}",
        domain="verbal", subdomain="verbal_reasoning",
        skill="הסקה לוגית מהנחות מילוליות",
        difficulty="hard", expected_time_sec=75,
        chapter="היסק מילולי",
        title=f"היסק לוגי {qi}",
        prompt=item["question"],
        stimulus_svg="",
        stimulus_html=stim,
        options=opts, correct_index=correct_idx,
        rule=item["rule"],
        explanation=item["reasons"][0],
        tip="פרק את ההנחות לפסוקיות פשוטות (P, Q, R). בדוק איזה חוק לוגי חל (modus ponens, tollens, סילוגיזם). ודא שהמסקנה לא מוסיפה מידע שלא נובע מההנחות.",
    )


# ---------------------------------------------------------------------------
# Build full bank
# ---------------------------------------------------------------------------


GENERATORS = {
    "pattern": [
        (pattern_number_series, 3),
        (pattern_letter_series, 3),
        (pattern_matrix_number, 2),
        (pattern_matrix_logic, 2),
    ],
    "analytical": [
        (analytical_table_comparison, 2),
        (analytical_line_trend, 2),
        (analytical_correlation, 4),
        (analytical_anomaly, 2),
    ],
    "combined": [
        (combined_table_pattern, 2),
        (combined_multi_step, 2),
    ],
    "verbal": [
        (verbal_reading, 5),
        (verbal_analogy, 4),
        (verbal_reasoning, 5),
    ],
}


def build_bank() -> list[Question]:
    bank = []
    counters = {}
    for domain, gens in GENERATORS.items():
        for gen, count in gens:
            key = gen.__name__
            counters.setdefault(key, 0)
            for _ in range(count):
                counters[key] += 1
                try:
                    q = gen(counters[key])
                    if any(o.text for o in q.options):
                        _ensure_unique_text_options(q.options)
                    bank.append(q)
                except Exception as e:
                    print(f"[generator {key}] failed: {e}", file=sys.stderr)
    return bank


def validate(bank: list[Question]) -> list[str]:
    errs = []
    seen_ids = set()
    for q in bank:
        if q.qid in seen_ids:
            errs.append(f"duplicate id {q.qid}")
        seen_ids.add(q.qid)
        if len(q.options) != 4:
            errs.append(f"{q.qid}: option count != 4 ({len(q.options)})")
        if not (0 <= q.correct_index < 4):
            errs.append(f"{q.qid}: correct_index out of range")
        # options uniqueness: text or svg
        keys = [(o.text, o.svg) for o in q.options]
        if len(set(keys)) != 4:
            errs.append(f"{q.qid}: options not unique")
        if not q.explanation or not q.rule:
            errs.append(f"{q.qid}: missing rule/explanation")
    return errs


def auto_fix_ids(bank: list[Question]) -> None:
    """Give each question a globally unique qid based on domain+index."""
    counters: dict[str, int] = {}
    for q in bank:
        prefix = f"{q.domain[:1].upper()}{q.subdomain[:3].upper().replace('_', '')}"
        counters.setdefault(prefix, 0)
        counters[prefix] += 1
        q.qid = f"{prefix}-{counters[prefix]:03d}"


# ---------------------------------------------------------------------------
# HTML rendering
# ---------------------------------------------------------------------------


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html dir="rtl" lang="he">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<meta name="theme-color" content="#0D4D7A" />
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="מבחן אנליסט">
<link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png">
<link rel="icon" type="image/png" sizes="192x192" href="favicon-192.png">
<link rel="icon" type="image/png" sizes="512x512" href="favicon.png">
<link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png">
<title>מבחן הכנה לאנליסט · פסיכוטכני צורני-אנליטי · DS23</title>
<style>
__CSS__
</style>
</head>
<body>
<header class="topbar">
  <button class="menu-btn" id="drawerBtn" aria-label="פתיחת תפריט">☰</button>
  <div class="title" id="topTitle">מבחן הכנה לאנליסט - פסיכוטכני</div>
  <div class="score" id="score" aria-live="polite" title="נענו נכון מתוך מה שנענה"></div>
  <div class="timer" id="timer" aria-live="polite">00:00</div>
  <div class="counter" id="counter"></div>
</header>

<div class="drawer-backdrop" id="drawerBackdrop"></div>
<aside class="drawer" id="drawer">
  <div class="drawer-head">
    <h2>תפריט המבחן</h2>
    <button class="close-btn" id="drawerClose" aria-label="סגור">✕</button>
  </div>
  <div class="drawer-body">
    <div class="mode-switch">
      <label><input type="radio" name="mode" value="practice" checked> מצב תרגול (עם הסבר)</label>
      <label><input type="radio" name="mode" value="sim"> מצב סימולציה (עם טיימר)</label>
    </div>
    <div class="section-progress" id="sectionProgress"></div>
    <nav id="drawerToc"></nav>
    <div class="drawer-actions">
      <button id="finishBtn" class="danger">סיום וקבלת ציון</button>
      <button id="resetBtn">איפוס מלא</button>
    </div>
  </div>
</aside>

<main class="slides-area" id="slidesArea">
__SLIDES__
<section class="slide slide-results" data-idx="__N__" data-layer="results">
  <div class="layer-context"><span class="layer-name">תוצאות</span></div>
  <div class="entry-head"><h2>סיכום ביצועים</h2></div>
  <div id="resultsBody"></div>
</section>
</main>

<footer class="bottomnav">
  <button class="nav-arrow" id="prevBtn" aria-label="שאלה קודמת">
    <svg viewBox="0 0 24 24" width="14" height="14"><path d="M15 18l-6-6 6-6" stroke="currentColor" stroke-width="2.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>
    הקודמת
  </button>
  <div class="dots" id="dots"></div>
  <button class="nav-arrow" id="nextBtn" aria-label="שאלה הבאה">
    הבאה
    <svg viewBox="0 0 24 24" width="14" height="14"><path d="M9 18l6-6-6-6" stroke="currentColor" stroke-width="2.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>
  </button>
</footer>

<script>
__JS__
</script>
</body>
</html>
"""

CSS = r"""
:root {
  --bg: #FAFAFA; --fg: #111827; --muted: #6B7280;
  --accent: #0D4D7A; --accent-light: #DBEAFE; --green: #1B5E20;
  --purple: #5B21B6; --warm: #F59E0B;
  --brief-bg: #F5F5F5; --correct-bg: #DCFCE7; --wrong-bg: #FECACA;
  --mark-bg: #FEF3C7;
  --border: #E5E7EB;
}
* { box-sizing: border-box; }
html, body {
  margin: 0; padding: 0; height: 100vh;
  font-family: "Segoe UI", "Arial Hebrew", Arial, sans-serif;
  background: var(--bg); color: var(--fg);
  direction: rtl; line-height: 1.55;
  overflow: hidden;
}
header.topbar {
  position: fixed; top: 0; right: 0; left: 0; height: 56px;
  background: linear-gradient(to left, var(--accent), #1565C0);
  color: white; display: flex; align-items: center; padding: 0 18px;
  z-index: 10; box-shadow: 0 1px 4px rgba(0,0,0,0.1); gap: 10px;
}
.topbar .menu-btn {
  background: rgba(255,255,255,0.15); color: white; border: none;
  font-size: 22px; padding: 6px 14px; border-radius: 6px; cursor: pointer;
}
.topbar .menu-btn:hover { background: rgba(255,255,255,0.3); }
.topbar .title { font-size: 16px; font-weight: 700; flex: 1; }
.topbar .timer { font-family: Consolas, monospace; font-size: 15px; opacity: 0.95; }
.topbar .counter { font-size: 13px; opacity: 0.9; direction: ltr; }
.topbar .score {
  font-size: 13px; opacity: 0.95; padding: 4px 10px; border-radius: 12px;
  background: rgba(255,255,255,0.18); font-weight: 600; direction: ltr;
  min-width: 70px; text-align: center;
}
.topbar .score.hidden { display: none; }
.topbar .score.good { background: rgba(22,163,74,0.55); }
.topbar .score.mid  { background: rgba(217,119,6,0.55); }
.topbar .score.low  { background: rgba(185,28,28,0.55); }

.drawer-backdrop {
  position: fixed; inset: 0; background: rgba(0,0,0,0.4); z-index: 20; display: none;
}
.drawer-backdrop.open { display: block; }
aside.drawer {
  position: fixed; top: 0; right: -420px; width: 400px; height: 100vh;
  background: white; box-shadow: -2px 0 10px rgba(0,0,0,0.15);
  z-index: 30; transition: right .25s ease;
  display: flex; flex-direction: column;
}
aside.drawer.open { right: 0; }
aside.drawer .drawer-head {
  padding: 14px 18px; background: var(--accent); color: white;
  display: flex; align-items: center; justify-content: space-between;
}
aside.drawer .drawer-head h2 { font-size: 16px; margin: 0; }
aside.drawer .close-btn {
  background: none; color: white; border: none; font-size: 22px; cursor: pointer;
}
aside.drawer .drawer-body { flex: 1; overflow-y: auto; padding: 12px 16px; }
.mode-switch { margin-bottom: 14px; }
.mode-switch label { display: block; padding: 6px 4px; font-size: 14px; cursor: pointer; }
.section-progress { margin: 10px 0; font-size: 13px; color: var(--muted); }
aside.drawer details { margin-bottom: 6px; }
aside.drawer summary {
  cursor: pointer; padding: 6px 4px; font-weight: 600; color: var(--accent);
  font-size: 14px; border-radius: 4px;
}
aside.drawer ul { list-style: none; padding: 0; margin: 0; }
aside.drawer a {
  display: block; padding: 5px 8px; font-size: 13px; color: var(--fg);
  text-decoration: none; border-radius: 4px;
}
aside.drawer a:hover { background: var(--accent-light); color: var(--accent); }
aside.drawer a.active { background: var(--accent-light); color: var(--accent); font-weight: 600; }
aside.drawer a.answered::before { content: "✓ "; color: var(--green); font-weight: 700; }
aside.drawer a.marked::after { content: " ⚑"; color: var(--warm); }
.drawer-actions { margin-top: 16px; display: flex; flex-direction: column; gap: 8px; }
.drawer-actions button {
  padding: 8px 14px; border-radius: 6px; border: 1px solid var(--border);
  background: white; color: var(--fg); cursor: pointer; font-size: 14px;
  font-family: inherit;
}
.drawer-actions .danger { background: var(--accent); color: white; border: none; font-weight: 700; }
.drawer-actions .danger:hover { background: #0a3a5e; }

.slides-area {
  position: fixed; top: 56px; bottom: 76px; right: 0; left: 0;
  overflow-y: auto; padding: 24px 32px; background: var(--bg);
}
@media (max-width: 720px) { .slides-area { padding: 14px 10px; } }
.slide { display: none; max-width: 980px; margin: 0 auto; }
.slide.active { display: block; animation: fadeIn .2s ease; }
@keyframes fadeIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }

.slide .layer-context {
  font-size: 13px; color: var(--muted); margin-bottom: 8px; text-align: center;
}
.slide .layer-context .layer-name { color: var(--accent); font-weight: 600; }

.entry-head { display: flex; align-items: baseline; gap: 10px; margin-bottom: 10px; flex-wrap: wrap; }
.entry-head h2 { font-size: 22px; color: var(--accent); margin: 0; }
.entry-head .qid { font-size: 13px; color: var(--muted); direction: ltr; }

.meta-row {
  display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px; font-size: 12px;
}
.meta-row .chip {
  padding: 3px 10px; border-radius: 12px; background: var(--accent-light); color: var(--accent);
  font-weight: 600;
}
.meta-row .chip.diff-medium { background: #FEF9C3; color: #854D0E; }
.meta-row .chip.diff-hard { background: #FED7AA; color: #9A3412; }
.meta-row .chip.diff-advanced { background: #FECACA; color: #991B1B; }
.meta-row .chip.time { background: #E5E7EB; color: #374151; }

.question-prompt {
  background: white; padding: 12px 16px; border-right: 4px solid var(--accent);
  border-radius: 6px; margin-bottom: 14px; font-size: 15px;
}
.stimulus { background: white; padding: 14px; border: 1px solid var(--border);
  border-radius: 8px; margin-bottom: 14px; text-align: center; overflow-x: auto;
}
.stimulus svg { max-width: 100%; height: auto; }
.stimulus svg text {
  font-family: "Segoe UI", "Arial Hebrew", Arial, sans-serif;
  font-weight: 600; paint-order: stroke fill;
  stroke: #ffffff; stroke-width: 3px; stroke-linejoin: round;
}
.stimulus .ptbl, .stimulus .dtbl {
  border-collapse: collapse; margin: 0 auto; font-size: 15px;
}
.stimulus .ptbl td, .stimulus .dtbl td, .stimulus .dtbl th {
  border: 1px solid #111827; padding: 6px 12px; text-align: center; min-width: 46px;
}
.stimulus .dtbl th { background: var(--accent); color: white; font-weight: 700; }
.stimulus .ptbl .miss {
  background: var(--accent-light); color: var(--accent); font-weight: 700; font-size: 20px;
}
.stimulus .num-series, .stimulus .letters-series {
  font-family: Consolas, monospace; font-size: 22px; letter-spacing: 1px;
  background: #F8FAFC; padding: 14px; border-radius: 6px;
}
.stimulus .num-series .qmark, .stimulus .letters-series .qmark {
  color: var(--accent); font-weight: 700; font-size: 26px;
}
.stimulus .letter { font-family: "Segoe UI", "Arial Hebrew", Arial, sans-serif; font-size: 22px; }
.stimulus .scenario, .stimulus .data-block {
  background: #F8FAFC; padding: 12px 16px; border-radius: 6px; text-align: right;
  font-size: 15px; line-height: 1.7;
}

.options-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; margin: 14px 0; }
@media (min-width: 720px) { .options-grid.cols4 { grid-template-columns: repeat(4, minmax(0, 1fr)); } }
.option {
  padding: 10px; border: 2px solid var(--border); border-radius: 8px;
  cursor: pointer; background: white; display: flex; flex-wrap: wrap; align-items: center;
  gap: 10px; min-height: 44px; transition: background .15s, border-color .15s;
}
.option:hover { border-color: var(--accent); }
.option .opt-label {
  font-size: 15px; font-weight: 700; color: var(--accent); min-width: 22px;
  background: var(--accent-light); border-radius: 50%;
  width: 28px; height: 28px; display: inline-flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}
.option .opt-content { flex: 1 1 0; min-width: 0; text-align: center; }
.option .opt-content svg { max-width: 100%; height: auto; display: block; margin: 0 auto; }
.option.selected { border-color: var(--accent); background: var(--accent-light); }
.option.selected .opt-label { background: var(--accent); color: white; }
.option.correct { border-color: var(--green); background: var(--correct-bg); }
.option.wrong { border-color: #B91C1C; background: var(--wrong-bg); }
.option .reason {
  font-size: 12px; color: var(--muted); margin-top: 6px; text-align: right; line-height: 1.4;
  flex-basis: 100%;
  padding-top: 8px;
  border-top: 1px dashed var(--border);
}
.option.show-reason .reason { display: block; }
.option .reason { display: none; }

.q-actions { display: flex; gap: 10px; margin-top: 14px; flex-wrap: wrap; }
.q-actions button {
  padding: 8px 14px; border-radius: 6px; border: 1px solid var(--border);
  background: white; color: var(--fg); cursor: pointer; font-size: 13px; font-family: inherit;
}
.q-actions .mark-btn.active { background: var(--mark-bg); border-color: var(--warm); color: #92400E; }

.solution { margin-top: 14px; }
.solution summary {
  cursor: pointer; padding: 8px 14px; background: var(--accent-light); color: var(--accent);
  border-radius: 6px; font-size: 13px; font-weight: 700; display: inline-block; list-style: none;
}
.solution summary::-webkit-details-marker { display: none; }
.solution[open] summary { background: var(--accent); color: white; }
.solution .sol-body {
  margin-top: 10px; padding: 12px 16px; background: white;
  border-right: 3px solid var(--accent); font-size: 14px;
}
.solution .sol-rule { font-weight: 700; color: var(--accent); margin-bottom: 6px; }
.solution .sol-tip { font-style: italic; color: var(--muted); margin-top: 8px; font-size: 13px; }

footer.bottomnav {
  position: fixed; bottom: 0; right: 0; left: 0; height: 76px;
  background: white; border-top: 1px solid var(--border);
  display: flex; align-items: center; padding: 0 18px;
  box-shadow: 0 -2px 6px rgba(0,0,0,0.04); z-index: 10; gap: 14px;
}
.nav-arrow {
  background: var(--accent); color: white; border: none;
  padding: 9px 18px; border-radius: 6px; cursor: pointer;
  font-size: 14px; font-weight: 600; display: inline-flex; align-items: center; gap: 6px;
}
.nav-arrow:disabled { background: var(--border); color: var(--muted); cursor: default; }
.dots {
  flex: 1; display: flex; gap: 6px; justify-content: center; align-items: center;
  flex-wrap: wrap; max-height: 60px; overflow-y: auto;
}
.dot {
  background: var(--border); color: var(--muted); border: none;
  min-width: 26px; height: 24px; padding: 0 6px; border-radius: 12px;
  cursor: pointer; font-size: 10px; font-weight: 600;
}
.dot.active { background: var(--accent); color: white; }
.dot.answered { background: var(--green); color: white; }
.dot.marked { background: var(--warm); color: white; }
.dot.correct { background: var(--green); color: white; }
.dot.wrong { background: #B91C1C; color: white; }

@media (max-width: 720px) {
  .topbar .title { font-size: 13px; }
  .topbar .counter { font-size: 12px; padding: 2px 8px; background: rgba(255,255,255,0.18); border-radius: 10px; }
  .topbar .score { font-size: 11px; padding: 3px 7px; min-width: 56px; }
  .entry-head h2 { font-size: 18px; }
  .question-prompt { font-size: 14px; }
  .dots {
    flex-wrap: nowrap;
    max-height: none;
    overflow-x: auto;
    overflow-y: hidden;
    justify-content: flex-start;
    scroll-snap-type: x mandatory;
    -webkit-overflow-scrolling: touch;
    scrollbar-width: none;
    padding: 4px 4px;
  }
  .dots::-webkit-scrollbar { display: none; }
  .dot {
    min-width: 30px; height: 30px; padding: 0 8px;
    flex-shrink: 0; scroll-snap-align: center;
    font-size: 11px; line-height: 30px;
  }
}

/* Results page */
.results-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin: 16px 0; }
.result-card {
  padding: 14px 16px; background: white; border: 1px solid var(--border); border-radius: 8px;
}
.result-card .big { font-size: 28px; font-weight: 700; color: var(--accent); }
.result-card .label { font-size: 13px; color: var(--muted); }
.result-breakdown { margin-top: 16px; }
.result-breakdown h3 { font-size: 16px; color: var(--accent); margin: 10px 0 4px; }
.result-breakdown .row { display: flex; justify-content: space-between; padding: 4px 0;
  font-size: 14px; border-bottom: 1px dashed var(--border); }

/* Print-friendly */
@media print {
  header.topbar, footer.bottomnav, aside.drawer, .drawer-backdrop,
  .q-actions, .solution > summary { display: none !important; }
  .slides-area { position: static; height: auto; overflow: visible; padding: 20px 10px; }
  .slide { display: block !important; page-break-after: always; }
  .solution[open] .sol-body { display: block; }
  .solution { page-break-inside: avoid; }
}

/* NO-JS fallback: show all slides stacked */
html, body { overflow: auto; height: auto; min-height: 100vh; }
.slides-area { position: static; inset: auto; height: auto; overflow: visible; padding: 20px; }
.slide { display: block; padding-bottom: 24px; border-bottom: 1px dashed var(--border); margin-bottom: 24px; }
header.topbar, footer.bottomnav { display: none; }
html.js-enabled, html.js-enabled body { overflow: hidden; height: 100vh; }
html.js-enabled .slides-area { position: fixed; inset: 56px 0 76px; height: auto; overflow-y: auto; overflow-x: hidden; padding: 24px 32px; }
html.js-enabled .slide { display: none; padding-bottom: 0; border-bottom: none; margin-bottom: 0; }
html.js-enabled .slide.active { display: block; }
html.js-enabled header.topbar, html.js-enabled footer.bottomnav { display: flex; }
"""


def slide_html(q: Question, idx: int) -> str:
    diff_class = f"diff-{q.difficulty}"
    opts_cls = "cols4" if q.options and q.options[0].svg else ""
    opts_html = []
    for i, o in enumerate(q.options):
        content = o.svg if o.svg else f'<span class="opt-text">{html.escape(o.text)}</span>'
        opts_html.append(
            f'<div class="option" data-idx="{i}" role="button" tabindex="0">'
            f'<span class="opt-label">{o.label}</span>'
            f'<div class="opt-content">{content}</div>'
            f'<div class="reason">{html.escape(o.reason)}</div>'
            f'</div>'
        )
    stim = q.stimulus_svg or q.stimulus_html
    return (
        f'<section class="slide" data-idx="{idx}" data-layer="{q.domain}" '
        f'data-correct="{q.correct_index}" data-qid="{html.escape(q.qid)}" '
        f'data-difficulty="{q.difficulty}">'
        f'<div class="layer-context"><span class="layer-name">{html.escape(DOMAIN_LABEL[q.domain])}</span> · {html.escape(q.chapter)}</div>'
        f'<div class="entry-head"><h2>{html.escape(q.title)}</h2><span class="qid">{html.escape(q.qid)}</span></div>'
        f'<div class="meta-row">'
        f'<span class="chip">{html.escape(DOMAIN_LABEL[q.domain])}</span>'
        f'<span class="chip {diff_class}">רמה: {html.escape(DIFFICULTY_LABEL[q.difficulty])}</span>'
        f'<span class="chip time">זמן מוצע: {q.expected_time_sec}ש׳</span>'
        f'<span class="chip">מיומנות: {html.escape(q.skill)}</span>'
        f'</div>'
        f'<div class="question-prompt">{html.escape(q.prompt)}</div>'
        f'<div class="stimulus">{stim}</div>'
        f'<div class="options-grid {opts_cls}">{"".join(opts_html)}</div>'
        f'<div class="q-actions">'
        f'<button class="mark-btn" data-action="mark">⚑ סמן לחזרה</button>'
        f'<button data-action="clear">נקה בחירה</button>'
        f'</div>'
        f'<details class="solution"><summary>הצג פתרון מלא</summary>'
        f'<div class="sol-body">'
        f'<div class="sol-rule">חוקיות: {html.escape(q.rule)}</div>'
        f'<div>{html.escape(q.explanation)}</div>'
        f'<div class="sol-tip">טיפ: {html.escape(q.tip)}</div>'
        f'</div></details>'
        f'</section>'
    )


JS = r"""
(function() {
  'use strict';
  document.documentElement.classList.add('js-enabled');

  var slides = Array.prototype.slice.call(document.querySelectorAll('.slide'));
  var totalQ = slides.filter(function(s) { return s.dataset.layer !== 'results'; }).length;
  var state = {
    current: 0,
    answers: new Array(totalQ).fill(null),
    marked: new Array(totalQ).fill(false),
    mode: 'practice',
    timerStart: Date.now(),
    finished: false
  };

  function qs(sel, root) { return (root || document).querySelector(sel); }
  function qsa(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }

  function saveState() {
    try {
      localStorage.setItem('ds23-analyst-progress', JSON.stringify({
        answers: state.answers, marked: state.marked, mode: state.mode,
        timerStart: state.timerStart, finished: state.finished
      }));
    } catch (e) {}
  }
  function loadState() {
    try {
      var raw = localStorage.getItem('ds23-analyst-progress');
      if (!raw) return;
      var s = JSON.parse(raw);
      if (s.answers && s.answers.length === totalQ) {
        state.answers = s.answers;
        state.marked = s.marked || state.marked;
        state.mode = s.mode || 'practice';
        state.timerStart = s.timerStart || Date.now();
        state.finished = !!s.finished;
      }
    } catch (e) {}
  }
  loadState();

  function go(i) {
    if (i < 0 || i >= slides.length) return;
    state.current = i;
    slides.forEach(function(s, k) { s.classList.toggle('active', k === i); });
    renderDots();
    renderTopbar();
    renderDrawerToc();
    document.getElementById('slidesArea').scrollTop = 0;
    qs('#prevBtn').disabled = (i === 0);
    qs('#nextBtn').disabled = (i >= slides.length - 1);
    if (i === slides.length - 1 && slides[i].dataset.layer === 'results') {
      renderResults();
    }
  }

  function renderTopbar() {
    var cur = state.current;
    if (slides[cur].dataset.layer === 'results') {
      qs('#counter').textContent = 'תוצאות';
    } else {
      qs('#counter').textContent = (cur + 1) + ' / ' + totalQ;
    }
    updateScore();
  }

  function updateScore() {
    var el = qs('#score');
    if (!el) return;
    var answered = 0, correct = 0;
    for (var i = 0; i < totalQ; i++) {
      if (state.answers[i] === null) continue;
      answered++;
      var right = parseInt(slides[i].dataset.correct, 10);
      if (state.answers[i] === right) correct++;
    }
    if (answered === 0) {
      el.classList.add('hidden');
      el.textContent = '';
      return;
    }
    el.classList.remove('hidden');
    var pct = Math.round(correct / answered * 100);
    el.textContent = correct + '/' + answered + ' (' + pct + '%)';
    el.classList.remove('good', 'mid', 'low');
    if (pct >= 70) el.classList.add('good');
    else if (pct >= 40) el.classList.add('mid');
    else el.classList.add('low');
  }

  function renderDots() {
    var dots = qs('#dots');
    dots.innerHTML = '';
    var activeDot = null;
    for (var i = 0; i < slides.length; i++) {
      var d = document.createElement('button');
      d.className = 'dot';
      d.textContent = (slides[i].dataset.layer === 'results') ? 'ת' : (i + 1);
      if (i === state.current) { d.classList.add('active'); activeDot = d; }
      if (i < totalQ) {
        if (state.marked[i]) d.classList.add('marked');
        if (state.answers[i] !== null) {
          if (state.finished || state.mode === 'practice') {
            var correct = parseInt(slides[i].dataset.correct, 10);
            if (state.answers[i] === correct) d.classList.add('correct');
            else d.classList.add('wrong');
          } else {
            d.classList.add('answered');
          }
        }
      }
      (function(k) { d.addEventListener('click', function() { go(k); }); })(i);
      dots.appendChild(d);
    }
    if (activeDot && activeDot.scrollIntoView) {
      try { activeDot.scrollIntoView({block: 'nearest', inline: 'center', behavior: 'instant'}); }
      catch(e) { activeDot.scrollIntoView(); }
    }
  }

  function renderDrawerToc() {
    var toc = qs('#drawerToc');
    toc.innerHTML = '';
    var groups = {};
    slides.forEach(function(s, idx) {
      if (s.dataset.layer === 'results') return;
      var layer = s.dataset.layer || 'other';
      if (!groups[layer]) groups[layer] = [];
      groups[layer].push({ idx: idx, title: s.querySelector('h2').textContent, qid: s.dataset.qid });
    });
    var names = {
      'visual': 'חשיבה צורנית וחזותית',
      'pattern': 'זיהוי דפוסים וחוקיות',
      'analytical': 'חשיבה אנליטית ונתונים',
      'combined': 'חשיבה משולבת ומורכבת',
      'verbal': 'חשיבה מילולית',
      'reasoning': 'חשיבה כמותית ולוגית מתקדמת'
    };
    Object.keys(groups).forEach(function(k) {
      var det = document.createElement('details');
      det.open = (groups[k][0].idx <= state.current && state.current <= groups[k][groups[k].length-1].idx);
      var sum = document.createElement('summary');
      sum.textContent = (names[k] || k) + ' (' + groups[k].length + ')';
      det.appendChild(sum);
      var ul = document.createElement('ul');
      groups[k].forEach(function(item) {
        var li = document.createElement('li');
        var a = document.createElement('a');
        a.textContent = (item.idx + 1) + '. ' + item.qid;
        a.href = '#';
        a.title = item.title;
        if (state.answers[item.idx] !== null) a.classList.add('answered');
        if (state.marked[item.idx]) a.classList.add('marked');
        if (item.idx === state.current) a.classList.add('active');
        a.addEventListener('click', function(e) {
          e.preventDefault(); closeDrawer(); go(item.idx);
        });
        li.appendChild(a);
        ul.appendChild(li);
      });
      det.appendChild(ul);
      toc.appendChild(det);
    });

    // Section progress summary
    var sp = qs('#sectionProgress');
    var answered = state.answers.filter(function(a) { return a !== null; }).length;
    sp.textContent = 'ענית על ' + answered + ' מתוך ' + totalQ + ' שאלות';
  }

  // Timer
  function formatTime(ms) {
    var total = Math.floor(ms / 1000);
    var h = Math.floor(total / 3600);
    var m = Math.floor((total % 3600) / 60);
    var s = total % 60;
    var pad = function(n) { return (n < 10 ? '0' : '') + n; };
    if (h > 0) return pad(h) + ':' + pad(m) + ':' + pad(s);
    return pad(m) + ':' + pad(s);
  }
  setInterval(function() {
    if (state.finished) return;
    var elapsed = Date.now() - state.timerStart;
    qs('#timer').textContent = formatTime(elapsed);
  }, 500);

  // Option selection
  slides.forEach(function(slide, idx) {
    if (slide.dataset.layer === 'results') return;
    qsa('.option', slide).forEach(function(opt, oi) {
      function select() {
        var old = state.answers[idx];
        state.answers[idx] = oi;
        updateSlideFeedback(slide, idx);
        saveState();
        renderDots();
        renderDrawerToc();
        updateScore();
      }
      opt.addEventListener('click', select);
      opt.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); select(); }
      });
    });
    qsa('[data-action="mark"]', slide).forEach(function(b) {
      b.addEventListener('click', function() {
        state.marked[idx] = !state.marked[idx];
        b.classList.toggle('active', state.marked[idx]);
        saveState();
        renderDots();
        renderDrawerToc();
      });
    });
    qsa('[data-action="clear"]', slide).forEach(function(b) {
      b.addEventListener('click', function() {
        state.answers[idx] = null;
        updateSlideFeedback(slide, idx);
        saveState();
        renderDots();
        renderDrawerToc();
        updateScore();
      });
    });
  });

  function updateSlideFeedback(slide, idx) {
    var sel = state.answers[idx];
    var correct = parseInt(slide.dataset.correct, 10);
    var showFeedback = state.finished || state.mode === 'practice';
    qsa('.option', slide).forEach(function(opt, oi) {
      opt.classList.remove('selected', 'correct', 'wrong', 'show-reason');
      if (oi === sel) opt.classList.add('selected');
      if (showFeedback && sel !== null) {
        if (oi === correct) opt.classList.add('correct');
        if (oi === sel && sel !== correct) opt.classList.add('wrong');
        if (oi === sel || oi === correct) opt.classList.add('show-reason');
      }
    });
    var mb = qs('[data-action="mark"]', slide);
    if (mb) mb.classList.toggle('active', state.marked[idx]);
  }

  slides.forEach(function(slide, idx) {
    if (slide.dataset.layer === 'results') return;
    updateSlideFeedback(slide, idx);
  });

  // Nav buttons
  qs('#prevBtn').addEventListener('click', function() { go(state.current - 1); });
  qs('#nextBtn').addEventListener('click', function() { go(state.current + 1); });

  document.addEventListener('keydown', function(e) {
    if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;
    if (e.key === 'ArrowLeft') go(state.current + 1); // RTL: left = next
    else if (e.key === 'ArrowRight') go(state.current - 1);
    else if (e.key === 'Escape') closeDrawer();
    else if (['1','2','3','4'].indexOf(e.key) >= 0) {
      var opts = qsa('.option', slides[state.current]);
      var oi = parseInt(e.key, 10) - 1;
      if (opts[oi]) opts[oi].click();
    }
  });

  // Drawer
  function openDrawer() {
    qs('#drawer').classList.add('open');
    qs('#drawerBackdrop').classList.add('open');
    renderDrawerToc();
  }
  function closeDrawer() {
    qs('#drawer').classList.remove('open');
    qs('#drawerBackdrop').classList.remove('open');
  }
  qs('#drawerBtn').addEventListener('click', openDrawer);
  qs('#drawerClose').addEventListener('click', closeDrawer);
  qs('#drawerBackdrop').addEventListener('click', closeDrawer);

  // Mode switch
  qsa('input[name="mode"]').forEach(function(r) {
    r.checked = (r.value === state.mode);
    r.addEventListener('change', function() {
      state.mode = r.value;
      saveState();
      slides.forEach(function(s, i) {
        if (s.dataset.layer === 'results') return;
        updateSlideFeedback(s, i);
      });
      renderDots();
    });
  });

  // Finish
  qs('#finishBtn').addEventListener('click', function() {
    state.finished = true;
    saveState();
    slides.forEach(function(s, i) {
      if (s.dataset.layer === 'results') return;
      updateSlideFeedback(s, i);
    });
    go(slides.length - 1);
  });

  // Reset
  qs('#resetBtn').addEventListener('click', function() {
    if (!confirm('לאפס את כל הבחירות וההתקדמות?')) return;
    state.answers = new Array(totalQ).fill(null);
    state.marked = new Array(totalQ).fill(false);
    state.finished = false;
    state.timerStart = Date.now();
    saveState();
    slides.forEach(function(s, i) {
      if (s.dataset.layer === 'results') return;
      updateSlideFeedback(s, i);
    });
    renderDots();
    renderDrawerToc();
    closeDrawer();
    go(0);
  });

  function renderResults() {
    var body = qs('#resultsBody');
    var total = totalQ;
    var answered = 0, correct = 0;
    var byDomain = {};
    var byDiff = {};
    slides.forEach(function(s, i) {
      if (s.dataset.layer === 'results') return;
      var ans = state.answers[i];
      var right = parseInt(s.dataset.correct, 10);
      var domain = s.dataset.layer;
      var diff = s.dataset.difficulty;
      byDomain[domain] = byDomain[domain] || { total: 0, correct: 0 };
      byDiff[diff] = byDiff[diff] || { total: 0, correct: 0 };
      byDomain[domain].total++;
      byDiff[diff].total++;
      if (ans !== null) {
        answered++;
        if (ans === right) {
          correct++;
          byDomain[domain].correct++;
          byDiff[diff].correct++;
        }
      }
    });
    var scorePct = Math.round(correct / total * 100);
    var answeredPct = Math.round(answered / total * 100);
    var elapsed = Date.now() - state.timerStart;
    var domainNames = {
      'visual': 'חשיבה צורנית וחזותית',
      'pattern': 'זיהוי דפוסים וחוקיות',
      'analytical': 'חשיבה אנליטית ונתונים',
      'combined': 'חשיבה משולבת ומורכבת',
      'verbal': 'חשיבה מילולית',
      'reasoning': 'חשיבה כמותית ולוגית מתקדמת'
    };
    var diffNames = { 'medium': 'בינוני', 'hard': 'קשה', 'advanced': 'מתקדם' };
    var html = '';
    html += '<div class="results-grid">';
    html += '<div class="result-card"><div class="big">' + correct + ' / ' + total + '</div><div class="label">תשובות נכונות</div></div>';
    html += '<div class="result-card"><div class="big">' + scorePct + '%</div><div class="label">ציון כללי</div></div>';
    html += '<div class="result-card"><div class="big">' + answered + ' / ' + total + '</div><div class="label">נענו (' + answeredPct + '%)</div></div>';
    html += '<div class="result-card"><div class="big">' + formatTime(elapsed) + '</div><div class="label">זמן כולל</div></div>';
    html += '</div>';
    html += '<div class="result-breakdown"><h3>פילוח לפי תחום</h3>';
    Object.keys(byDomain).forEach(function(k) {
      var d = byDomain[k];
      html += '<div class="row"><span>' + (domainNames[k] || k) + '</span><span>' + d.correct + ' / ' + d.total + ' (' + Math.round(d.correct / d.total * 100) + '%)</span></div>';
    });
    html += '</div>';
    html += '<div class="result-breakdown"><h3>פילוח לפי רמת קושי</h3>';
    ['medium','hard','advanced'].forEach(function(k) {
      var d = byDiff[k];
      if (!d) return;
      html += '<div class="row"><span>' + (diffNames[k] || k) + '</span><span>' + d.correct + ' / ' + d.total + ' (' + Math.round(d.correct / d.total * 100) + '%)</span></div>';
    });
    html += '</div>';
    html += '<p style="margin-top:16px;color:var(--muted);font-size:13px">הערה: מבחן זה נבנה למטרות תרגול בלבד ואינו תחליף לאבחון מקצועי. השתמש במסקנות ככלי לזיהוי תחומים לחיזוק.</p>';
    body.innerHTML = html;
  }

  // Initial
  go(0);
  renderDots();
  renderDrawerToc();
  renderTopbar();
})();
"""


def build_html(bank: list[Question]) -> str:
    slides = [slide_html(q, i) for i, q in enumerate(bank)]
    content = HTML_TEMPLATE
    content = content.replace("__CSS__", CSS)
    content = content.replace("__SLIDES__", "\n".join(slides))
    content = content.replace("__JS__", JS)
    content = content.replace("__N__", str(len(bank)))
    return content


def main() -> int:
    bank = build_bank()
    bank = [q for q in bank if q.difficulty != "medium"]
    auto_fix_ids(bank)
    errs = validate(bank)
    if errs:
        for e in errs:
            print("ERR:", e, file=sys.stderr)
        return 1
    html_content = build_html(bank)
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html_content, encoding="utf-8")
    print(f"Built {OUT_HTML} with {len(bank)} questions.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
