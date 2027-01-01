#!/usr/bin/env python3
"""Render the CV Interview Gold Deck HTML from cv_interview_data.py.

Matches the exact format of the psychometric guide: timer in topbar,
results page with per-chapter / per-difficulty breakdown, finish/reset
buttons, practice vs simulation modes.

Output: docs/cv interview guide DS23.html
"""
from __future__ import annotations

import html
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from cv_interview_data import BANK, CHAPTERS, Q

OUT = ROOT / "docs" / "cv interview guide DS23.html"

DIFF_LABEL = {
    "בסיסי": "בסיסי",
    "בינוני": "בינוני",
    "מתקדם": "מתקדם",
}
DIFF_CLASS = {"בסיסי": "basic", "בינוני": "medium", "מתקדם": "advanced"}
LABELS = ["א", "ב", "ג", "ד"]


def esc(s: str) -> str:
    return html.escape(s or "")


def fmt_multiline(s: str) -> str:
    if not s:
        return ""
    parts = []
    in_code = False
    code_lines = []
    for line in s.split("\n"):
        if line.startswith("```"):
            if in_code:
                parts.append(
                    '<pre class="code">' + esc("\n".join(code_lines)) + "</pre>"
                )
                code_lines = []
                in_code = False
            else:
                in_code = True
            continue
        if in_code:
            code_lines.append(line)
            continue
        if line.strip().startswith("- "):
            parts.append("<li>" + bold_fmt(line.strip()[2:]) + "</li>")
            continue
        if line.strip():
            parts.append("<p>" + bold_fmt(line) + "</p>")
        else:
            parts.append("<br>")
    if in_code and code_lines:
        parts.append('<pre class="code">' + esc("\n".join(code_lines)) + "</pre>")
    joined = []
    in_list = False
    for p in parts:
        if p.startswith("<li>"):
            if not in_list:
                joined.append("<ul>")
                in_list = True
            joined.append(p)
        else:
            if in_list:
                joined.append("</ul>")
                in_list = False
            joined.append(p)
    if in_list:
        joined.append("</ul>")
    return "".join(joined)


def bold_fmt(s: str) -> str:
    out = esc(s)
    while "**" in out:
        i = out.find("**")
        j = out.find("**", i + 2)
        if j == -1:
            break
        out = out[:i] + "<strong>" + out[i + 2:j] + "</strong>" + out[j + 2:]
    while "`" in out:
        i = out.find("`")
        j = out.find("`", i + 1)
        if j == -1:
            break
        out = out[:i] + "<code>" + out[i + 1:j] + "</code>" + out[j + 1:]
    return out


def slide_html(q: Q, idx: int) -> str:
    diff_class = DIFF_CLASS[q.difficulty]
    project_chip = (
        f'<span class="chip project">פרויקט: {esc(q.project)}</span>'
        if q.project else ""
    )
    opts_html = []
    for i, opt_text in enumerate(q.options):
        opts_html.append(
            f'<div class="option" data-idx="{i}" role="button" tabindex="0">'
            f'<span class="opt-label">{LABELS[i]}</span>'
            f'<div class="opt-content">{bold_fmt(opt_text)}</div>'
            f'</div>'
        )
    # Stimulus SVG (for visual questions)
    stimulus_html = ""
    if hasattr(q, 'stimulus_svg') and q.stimulus_svg:
        stimulus_html = f'<div class="stimulus">{q.stimulus_svg}</div>'
    # Solution content
    sol_parts = [f'<div class="sol-answer">{fmt_multiline(q.answer)}</div>']
    if q.code:
        sol_parts.append(f'<pre class="code">{esc(q.code)}</pre>')
    if q.gotchas:
        sol_parts.append(
            f'<div class="sol-gotchas"><strong>⚠️ Gotchas:</strong> {bold_fmt(q.gotchas)}</div>'
        )
    if q.followups:
        sol_parts.append(
            f'<div class="sol-followups"><strong>🎯 Follow-ups:</strong> {bold_fmt(q.followups)}</div>'
        )
    solution = "".join(sol_parts)

    # Page number = idx // 10 + 1 (10 questions per page)
    page_num = idx // 10 + 1
    return (
        f'<section class="slide" data-idx="{idx}" data-page="{page_num}" '
        f'data-correct="{q.correct}" data-qid="{esc(q.qid)}" '
        f'data-difficulty="{q.difficulty}">'
        f'<div class="layer-context">שאלה {idx + 1}</div>'
        f'<div class="entry-head"><h2>{esc(q.title)}</h2><span class="qid">{esc(q.qid)}</span></div>'
        f'<div class="meta-row">'
        f'<span class="chip {diff_class}">רמה: {esc(DIFF_LABEL[q.difficulty])}</span>'
        f'{project_chip}'
        f'</div>'
        f'<div class="question-prompt">{bold_fmt(q.prompt)}</div>'
        f'{stimulus_html}'
        f'<div class="options-grid">{"".join(opts_html)}</div>'
        f'<div class="q-actions">'
        f'<button class="mark-btn" data-action="mark">⚑ סמן לחזרה</button>'
        f'<button data-action="clear">נקה בחירה</button>'
        f'</div>'
        f'<details class="solution"><summary>הצג פתרון מלא</summary>'
        f'<div class="sol-body">{solution}</div>'
        f'</details>'
        f'</section>'
    )


# CSS and JS mirror the psychometric guide exactly, with additions for
# solution panels, code blocks, project chips.

CSS = r"""
:root {
  /* Minimal palette: one accent + grayscale + two state colors only */
  --bg: #FFFFFF;
  --surface: #FAFAFA;
  --fg: #111827;
  --muted: #6B7280;
  --border: #E5E7EB;
  --border-strong: #9CA3AF;
  --accent: #111827;       /* Single accent = near-black */
  --accent-soft: #F3F4F6;
  --ok: #16A34A;            /* Green — only for correct answer border */
  --bad: #DC2626;           /* Red — only for wrong answer border */
  --code-bg: #1F2937;
  --code-fg: #F3F4F6;
}
* { box-sizing: border-box; }
html, body {
  margin: 0; padding: 0; height: 100vh;
  font-family: "Segoe UI", "Arial Hebrew", Arial, sans-serif;
  background: var(--bg); color: var(--fg);
  direction: rtl; line-height: 1.55;
  overflow: hidden;
}

/* Topbar — solid, no gradient */
header.topbar {
  position: fixed; top: 0; right: 0; left: 0; height: 56px;
  background: var(--accent); color: white;
  display: flex; align-items: center; padding: 0 18px;
  z-index: 10; border-bottom: 1px solid var(--accent);
  gap: 10px;
}
.topbar .menu-btn { background: transparent; color: white; border: 1px solid rgba(255,255,255,0.3);
  font-size: 20px; padding: 4px 12px; border-radius: 4px; cursor: pointer; }
.topbar .menu-btn:hover { background: rgba(255,255,255,0.1); }
.topbar .title { font-size: 15px; font-weight: 600; flex: 1; }
.topbar .timer { font-family: Consolas, monospace; font-size: 14px; opacity: 0.85; }
.topbar .score {
  font-size: 13px; padding: 3px 10px;
  border: 1px solid rgba(255,255,255,0.3); border-radius: 4px;
  white-space: nowrap;
}
.topbar .counter { font-size: 13px; opacity: 0.85; direction: ltr; padding: 3px 10px;
  border: 1px solid rgba(255,255,255,0.3); border-radius: 4px; }

.drawer-backdrop { position: fixed; inset: 0; background: rgba(0,0,0,0.3); z-index: 20; display: none; }
.drawer-backdrop.open { display: block; }
aside.drawer {
  position: fixed; top: 0; right: -420px; width: 400px; height: 100vh;
  background: var(--bg); border-right: 1px solid var(--border);
  z-index: 30; transition: right .25s ease;
  display: flex; flex-direction: column;
}
aside.drawer.open { right: 0; }
aside.drawer .drawer-head {
  padding: 14px 18px; background: var(--accent); color: white;
  display: flex; align-items: center; justify-content: space-between;
}
aside.drawer .drawer-head h2 { font-size: 15px; margin: 0; font-weight: 600; }
aside.drawer .close-btn { background: none; color: white; border: none; font-size: 20px; cursor: pointer; }
aside.drawer .drawer-body { flex: 1; overflow-y: auto; padding: 12px 16px; }
.mode-switch { margin-bottom: 14px; }
.mode-switch label { display: block; padding: 5px 2px; font-size: 14px; cursor: pointer; }
.section-progress { margin: 10px 0; font-size: 13px; color: var(--muted); }
aside.drawer details { margin-bottom: 4px; }
aside.drawer summary { cursor: pointer; padding: 6px 4px; font-weight: 600; font-size: 13px; }
aside.drawer ul { list-style: none; padding: 0; margin: 0; }
aside.drawer a {
  display: block; padding: 4px 8px; font-size: 13px; color: var(--fg);
  text-decoration: none; border-radius: 3px;
}
aside.drawer a:hover { background: var(--accent-soft); }
aside.drawer a.active { background: var(--accent-soft); font-weight: 600; }
aside.drawer a.answered::before { content: "✓ "; color: var(--muted); }
aside.drawer a.marked::after { content: " ⚑"; color: var(--muted); }
.drawer-actions { margin-top: 16px; display: flex; flex-direction: column; gap: 8px; }
.drawer-actions button {
  padding: 8px 14px; border-radius: 4px; border: 1px solid var(--border);
  background: var(--bg); color: var(--fg); cursor: pointer; font-size: 14px; font-family: inherit;
}
.drawer-actions .danger { background: var(--accent); color: white; border-color: var(--accent); font-weight: 600; }
.drawer-actions .danger:hover { background: #000; }

.slides-area {
  position: fixed; top: 56px; bottom: 76px; right: 0; left: 0;
  overflow-y: auto; padding: 24px 32px; background: var(--surface);
}
@media (max-width: 720px) { .slides-area { padding: 14px 10px; } }
.slide { display: none; max-width: 980px; margin: 0 auto; }
.slide.active { display: block; animation: fadeIn .15s ease; }
@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }

.slide .layer-context { font-size: 13px; color: var(--muted); margin-bottom: 8px; text-align: center; }
.slide .layer-context .layer-name { font-weight: 600; color: var(--fg); }

.entry-head { display: flex; align-items: baseline; gap: 10px; margin-bottom: 10px; flex-wrap: wrap; }
.entry-head h2 { font-size: 22px; color: var(--fg); margin: 0; }
.entry-head .qid { font-size: 12px; color: var(--muted); direction: ltr; font-family: Consolas, monospace; }

/* Meta row — all chips neutral gray. No color coding. */
.meta-row { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px; font-size: 12px; }
.meta-row .chip {
  padding: 3px 10px; border-radius: 3px;
  background: var(--accent-soft); color: var(--muted);
  font-weight: 500;
}

.question-prompt {
  background: var(--bg); padding: 14px 18px;
  border: 1px solid var(--border); border-right: 3px solid var(--accent);
  border-radius: 4px; margin-bottom: 14px; font-size: 16px; line-height: 1.7;
}
.stimulus {
  background: var(--bg); padding: 16px;
  border: 1px solid var(--border); border-radius: 4px;
  margin: 0 0 14px 0; text-align: center;
  overflow-x: auto;
}
.stimulus svg { max-width: 100%; height: auto; display: inline-block; }
.intro-body { max-width: 900px; margin: 0 auto; }
.intro-section {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 4px; padding: 16px 18px; margin-bottom: 14px;
}
.intro-section h3 {
  margin: 0 0 12px 0; font-size: 17px; font-weight: 700;
  color: var(--fg); border-bottom: 1px solid var(--border); padding-bottom: 8px;
}
.intro-section p { margin: 6px 0; line-height: 1.7; }
.intro-section ol, .intro-section ul { margin: 8px 0; padding-right: 24px; line-height: 1.8; }
.intro-section li { margin-bottom: 4px; }
.intro-section em { background: var(--accent-soft); padding: 0 4px; border-radius: 3px; font-style: normal; }
.intro-note {
  background: var(--accent-soft); border-right: 3px solid var(--accent);
  padding: 8px 12px; margin: 10px 0 0 0 !important; font-size: 14px;
}
.intro-start {
  text-align: center; font-size: 15px; margin-top: 12px !important;
  padding: 10px; background: var(--accent); color: white; border-radius: 4px;
}
.intro-table {
  width: 100%; border-collapse: collapse; margin: 8px 0;
  font-size: 13px; background: var(--bg);
}
.intro-table th, .intro-table td {
  padding: 6px 10px; text-align: right; border: 1px solid var(--border);
  vertical-align: top;
}
.intro-table th { background: var(--accent-soft); font-weight: 700; }
.intro-table tbody tr:nth-child(even) { background: var(--surface); }
.intro-table code { font-family: Consolas, monospace; font-size: 12px;
  background: var(--accent-soft); padding: 1px 4px; border-radius: 3px; direction: ltr; unicode-bidi: isolate; }
.intro-pitfalls li { margin-bottom: 8px; }
@media (max-width: 600px) {
  .intro-table { font-size: 11px; }
  .intro-table th, .intro-table td { padding: 5px 6px; }
  .intro-section { padding: 12px 10px; }
  .intro-section h3 { font-size: 15px; }
}
.question-prompt code { background: var(--accent-soft); padding: 1px 6px; border-radius: 3px;
  direction: ltr; unicode-bidi: isolate; font-family: Consolas, monospace; font-size: 14px; }
.question-prompt strong { font-weight: 700; }

.options-grid { display: flex; flex-direction: column; gap: 8px; margin: 14px 0; }
.option {
  padding: 12px 14px; border: 1px solid var(--border); border-radius: 4px;
  cursor: pointer; background: var(--bg); display: flex; align-items: flex-start;
  gap: 10px; min-height: 44px; transition: border-color .12s;
}
.option:hover { border-color: var(--border-strong); }
.option .opt-label { font-size: 14px; font-weight: 700; color: var(--fg);
  min-width: 22px;
  border: 1px solid var(--border);
  border-radius: 50%;
  width: 26px; height: 26px; display: inline-flex; align-items: center; justify-content: center;
  flex-shrink: 0; }
.option .opt-content { flex: 1; text-align: right; font-size: 15px; line-height: 1.6; }
.option .opt-content code { background: var(--accent-soft); padding: 1px 6px; border-radius: 3px;
  direction: ltr; unicode-bidi: isolate; font-family: Consolas, monospace; font-size: 13px; }
.option .opt-content strong { font-weight: 700; }
.option.selected { border-color: var(--accent); border-width: 2px; padding: 11px 13px; }
.option.selected .opt-label { background: var(--accent); color: white; border-color: var(--accent); }
.option.correct { border: 2px solid var(--ok); padding: 11px 13px; }
.option.wrong   { border: 2px solid var(--bad); padding: 11px 13px; }

.q-actions { display: flex; gap: 8px; margin-top: 14px; flex-wrap: wrap; }
.q-actions button {
  padding: 7px 12px; border-radius: 4px; border: 1px solid var(--border);
  background: var(--bg); color: var(--fg); cursor: pointer; font-size: 13px; font-family: inherit;
}
.q-actions button:hover { border-color: var(--border-strong); }
.q-actions .mark-btn.active { background: var(--accent-soft); border-color: var(--border-strong); }

.solution { margin-top: 14px; }
.solution summary {
  cursor: pointer; padding: 8px 14px;
  background: var(--accent-soft); border: 1px solid var(--border);
  border-radius: 4px; font-size: 14px; font-weight: 600;
  display: inline-block; list-style: none;
}
.solution summary::-webkit-details-marker { display: none; }
.solution[open] summary { background: var(--accent); color: white; border-color: var(--accent); }
.solution .sol-body {
  margin-top: 10px; padding: 14px 18px;
  background: var(--bg); border: 1px solid var(--border);
  border-radius: 4px; font-size: 14px; line-height: 1.7;
}
.solution .sol-body p { margin: 0 0 8px 0; }
.solution .sol-body ul { margin: 6px 0; padding-inline-start: 20px; }
.solution .sol-body li { margin: 4px 0; }
.solution .sol-body code { background: var(--accent-soft); padding: 1px 6px; border-radius: 3px;
  direction: ltr; unicode-bidi: isolate; font-family: Consolas, monospace; font-size: 13px; }
.solution .sol-body strong { font-weight: 700; }
.solution .sol-gotchas,
.solution .sol-followups {
  margin-top: 12px; padding: 10px 14px;
  background: var(--accent-soft); border-radius: 4px;
  font-size: 13px;
}
.solution .sol-gotchas strong,
.solution .sol-followups strong { font-weight: 700; }

pre.code { background: var(--code-bg); color: var(--code-fg); padding: 12px 16px; border-radius: 4px;
  overflow-x: auto; direction: ltr; text-align: left;
  font-family: Consolas, "Cascadia Code", monospace;
  font-size: 13px; line-height: 1.5; margin: 8px 0; white-space: pre; }

/* Bottom nav */
footer.bottomnav {
  position: fixed; bottom: 0; right: 0; left: 0; height: 76px;
  background: var(--bg); border-top: 1px solid var(--border);
  display: flex; align-items: center; padding: 0 18px;
  z-index: 10; gap: 14px;
}
.nav-arrow {
  background: var(--accent); color: white; border: none;
  padding: 9px 18px; border-radius: 4px; cursor: pointer;
  font-size: 14px; font-weight: 600; display: inline-flex; align-items: center; gap: 6px;
}
.nav-arrow:hover { background: #000; }
.nav-arrow:disabled { background: var(--border); color: var(--muted); cursor: default; }

/* Dots — minimal, only active has emphasis */
.dots {
  flex: 1; display: flex; gap: 4px; justify-content: center; align-items: center;
  flex-wrap: wrap; max-height: 60px; overflow-y: auto;
}
.dot {
  background: transparent; color: var(--muted); border: 1px solid var(--border);
  min-width: 26px; height: 24px; padding: 0 6px; border-radius: 3px;
  cursor: pointer; font-size: 10px; font-weight: 500;
}
.dot.active { background: var(--accent); color: white; border-color: var(--accent); }
.dot.answered { border-color: var(--border-strong); }
.dot.marked { border-style: dashed; }
.dot.correct { border-color: var(--ok); color: var(--ok); }
.dot.wrong   { border-color: var(--bad); color: var(--bad); }
.dot.active.correct { background: var(--ok); color: white; }
.dot.active.wrong   { background: var(--bad); color: white; }

@media (max-width: 720px) {
  .topbar .title { font-size: 13px; }
  .topbar .counter { font-size: 12px; padding: 2px 8px; }
  .entry-head h2 { font-size: 18px; }
  .question-prompt { font-size: 14px; }
  .dots {
    flex-wrap: nowrap; max-height: none;
    overflow-x: auto; overflow-y: hidden;
    justify-content: flex-start;
    scroll-snap-type: x mandatory;
    -webkit-overflow-scrolling: touch;
    scrollbar-width: none; padding: 4px 4px;
  }
  .dots::-webkit-scrollbar { display: none; }
  .dot {
    min-width: 30px; height: 30px; padding: 0 8px;
    flex-shrink: 0; scroll-snap-align: center;
    font-size: 11px; line-height: 28px;
  }
}

/* Results page */
.results-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin: 16px 0; }
.result-card {
  padding: 14px 16px; background: var(--bg); border: 1px solid var(--border); border-radius: 4px;
}
.result-card .big { font-size: 28px; font-weight: 700; color: var(--fg); }
.result-card .label { font-size: 13px; color: var(--muted); }
.result-breakdown { margin-top: 16px; }
.result-breakdown h3 { font-size: 15px; color: var(--fg); margin: 12px 0 6px; font-weight: 600; }
.result-breakdown .row { display: flex; justify-content: space-between; padding: 4px 0;
  font-size: 14px; border-bottom: 1px solid var(--border); }

@media print {
  header.topbar, footer.bottomnav, aside.drawer, .drawer-backdrop,
  .q-actions, .solution > summary { display: none !important; }
  .slides-area { position: static; height: auto; overflow: visible; padding: 20px 10px; }
  .slide { display: block !important; page-break-after: always; }
  .solution[open] .sol-body { display: block; }
  .solution { page-break-inside: avoid; }
}

/* No-JS fallback */
html, body { overflow: auto; height: auto; min-height: 100vh; }
.slides-area { position: static; height: auto; overflow: visible; padding: 20px; }
.slide { display: block; padding-bottom: 24px; border-bottom: 1px dashed var(--border); margin-bottom: 24px; }
header.topbar, footer.bottomnav { display: none; }
html.js-enabled, html.js-enabled body { overflow: hidden; height: 100vh; }
html.js-enabled .slides-area { position: fixed; inset: 56px 0 76px; height: auto; overflow-y: auto; padding: 24px 32px; }
html.js-enabled .slide { display: none; padding-bottom: 0; border-bottom: none; margin-bottom: 0; }
html.js-enabled .slide.active { display: block; }
html.js-enabled header.topbar, html.js-enabled footer.bottomnav { display: flex; }
"""


JS = r"""
(function() {
  'use strict';
  document.documentElement.classList.add('js-enabled');

  var slides = Array.prototype.slice.call(document.querySelectorAll('.slide'));
  function isQuestion(s) { return s.dataset.page !== 'intro' && s.dataset.page !== 'results'; }
  function isSpecial(s) { return !isQuestion(s); }
  var totalQ = slides.filter(isQuestion).length;
  // First slide might be intro — question N is at slide (N + introOffset).
  var introOffset = (slides.length > 0 && slides[0].dataset.page === 'intro') ? 1 : 0;
  function questionNumber(slideIdx) { return slideIdx - introOffset + 1; }  // 1-indexed
  var PAGE_SIZE = 10;
  var state = {
    current: 0,
    answers: new Array(slides.length).fill(null),
    marked: new Array(slides.length).fill(false),
    mode: 'practice',
    timerStart: Date.now(),
    finished: false
  };

  function qs(sel, root) { return (root || document).querySelector(sel); }
  function qsa(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }

  function saveState() {
    try {
      localStorage.setItem('ds23-cv-interview', JSON.stringify({
        answers: state.answers, marked: state.marked, mode: state.mode,
        timerStart: state.timerStart, finished: state.finished
      }));
    } catch (e) {}
  }
  function loadState() {
    try {
      var raw = localStorage.getItem('ds23-cv-interview');
      if (!raw) return;
      var s = JSON.parse(raw);
      if (s.answers && s.answers.length === slides.length) {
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
    if (i === slides.length - 1 && slides[i].dataset.page === 'results') {
      renderResults();
    }
  }

  function renderTopbar() {
    var cur = state.current;
    var s = slides[cur];
    if (s.dataset.page === 'results') {
      qs('#counter').textContent = 'תוצאות';
    } else if (s.dataset.page === 'intro') {
      qs('#counter').textContent = 'הקדמה';
    } else {
      var qn = questionNumber(cur);
      var pg = s.dataset.page;
      qs('#counter').textContent = qn + ' / ' + totalQ + ' · עמוד ' + pg;
    }
    var answered = 0, correct = 0;
    for (var i = 0; i < slides.length; i++) {
      if (!isQuestion(slides[i])) continue;
      if (state.answers[i] !== null) {
        answered++;
        var c = parseInt(slides[i].dataset.correct, 10);
        if (state.answers[i] === c) correct++;
      }
    }
    var scoreEl = qs('#score');
    if (scoreEl) {
      if (answered === 0) {
        scoreEl.textContent = 'ציון: 0/0';
      } else {
        var pct = Math.round(correct / answered * 100);
        scoreEl.textContent = 'ציון: ' + correct + '/' + answered + ' (' + pct + '%)';
      }
    }
  }

  function renderDots() {
    var dots = qs('#dots');
    dots.innerHTML = '';
    var activeDot = null;
    for (var i = 0; i < slides.length; i++) {
      var s = slides[i];
      var d = document.createElement('button');
      d.className = 'dot';
      if (s.dataset.page === 'intro') d.textContent = 'ה';
      else if (s.dataset.page === 'results') d.textContent = 'ת';
      else d.textContent = questionNumber(i);
      if (i === state.current) { d.classList.add('active'); activeDot = d; }
      if (isQuestion(s)) {
        if (state.marked[i]) d.classList.add('marked');
        if (state.answers[i] !== null) {
          if (state.finished || state.mode === 'practice') {
            var correct = parseInt(s.dataset.correct, 10);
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
      if (!isQuestion(s)) return;
      var pg = s.dataset.page;
      if (!groups[pg]) groups[pg] = [];
      groups[pg].push({ idx: idx, title: s.querySelector('h2').textContent, qid: s.dataset.qid });
    });
    // Intro link (always at top if present)
    if (introOffset > 0) {
      var introLi = document.createElement('div');
      introLi.className = 'drawer-intro-link';
      var aIntro = document.createElement('a');
      aIntro.href = '#';
      aIntro.textContent = 'מדריך ההכנה';
      if (state.current === 0) aIntro.classList.add('active');
      aIntro.addEventListener('click', function(e) { e.preventDefault(); closeDrawer(); go(0); });
      introLi.appendChild(aIntro);
      toc.appendChild(introLi);
    }
    Object.keys(groups).sort(function(a,b){return +a - +b;}).forEach(function(k) {
      var det = document.createElement('details');
      det.open = (groups[k][0].idx <= state.current && state.current <= groups[k][groups[k].length-1].idx);
      var sum = document.createElement('summary');
      var first = questionNumber(groups[k][0].idx);
      var last = questionNumber(groups[k][groups[k].length - 1].idx);
      sum.textContent = 'עמוד ' + k + ' (שאלות ' + first + '-' + last + ')';
      det.appendChild(sum);
      var ul = document.createElement('ul');
      groups[k].forEach(function(item) {
        var li = document.createElement('li');
        var a = document.createElement('a');
        a.textContent = questionNumber(item.idx) + '. ' + item.title;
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
    var sp = qs('#sectionProgress');
    var answered = 0;
    for (var ai = 0; ai < slides.length; ai++) {
      if (isQuestion(slides[ai]) && state.answers[ai] !== null) answered++;
    }
    sp.textContent = 'ענית על ' + answered + ' מתוך ' + totalQ + ' שאלות';
  }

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

  slides.forEach(function(slide, idx) {
    if (!isQuestion(slide)) return;
    qsa('.option', slide).forEach(function(opt, oi) {
      function select() {
        state.answers[idx] = oi;
        updateSlideFeedback(slide, idx);
        saveState();
        renderDots();
        renderDrawerToc();
        renderTopbar();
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
        renderTopbar();
      });
    });
  });

  function updateSlideFeedback(slide, idx) {
    var sel = state.answers[idx];
    var correct = parseInt(slide.dataset.correct, 10);
    var showFeedback = state.finished || state.mode === 'practice';
    qsa('.option', slide).forEach(function(opt, oi) {
      opt.classList.remove('selected', 'correct', 'wrong');
      if (oi === sel) opt.classList.add('selected');
      if (showFeedback && sel !== null) {
        if (oi === correct) opt.classList.add('correct');
        if (oi === sel && sel !== correct) opt.classList.add('wrong');
      }
    });
    var mb = qs('[data-action="mark"]', slide);
    if (mb) mb.classList.toggle('active', state.marked[idx]);
  }

  slides.forEach(function(slide, idx) {
    if (!isQuestion(slide)) return;
    updateSlideFeedback(slide, idx);
  });

  qs('#prevBtn').addEventListener('click', function() { go(state.current - 1); });
  qs('#nextBtn').addEventListener('click', function() { go(state.current + 1); });

  document.addEventListener('keydown', function(e) {
    if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;
    if (e.key === 'ArrowLeft') go(state.current + 1);
    else if (e.key === 'ArrowRight') go(state.current - 1);
    else if (e.key === 'Escape') closeDrawer();
    else if (['1','2','3','4'].indexOf(e.key) >= 0) {
      var opts = qsa('.option', slides[state.current]);
      var oi = parseInt(e.key, 10) - 1;
      if (opts[oi]) opts[oi].click();
    }
  });

  function openDrawer() { qs('#drawer').classList.add('open'); qs('#drawerBackdrop').classList.add('open'); renderDrawerToc(); }
  function closeDrawer() { qs('#drawer').classList.remove('open'); qs('#drawerBackdrop').classList.remove('open'); }
  qs('#drawerBtn').addEventListener('click', openDrawer);
  qs('#drawerClose').addEventListener('click', closeDrawer);
  qs('#drawerBackdrop').addEventListener('click', closeDrawer);

  qsa('input[name="mode"]').forEach(function(r) {
    r.checked = (r.value === state.mode);
    r.addEventListener('change', function() {
      state.mode = r.value;
      saveState();
      slides.forEach(function(s, i) {
        if (!isQuestion(s)) return;
        updateSlideFeedback(s, i);
      });
      renderDots();
    });
  });

  qs('#finishBtn').addEventListener('click', function() {
    state.finished = true;
    saveState();
    slides.forEach(function(s, i) {
      if (!isQuestion(s)) return;
      updateSlideFeedback(s, i);
    });
    go(slides.length - 1);
  });

  qs('#resetBtn').addEventListener('click', function() {
    if (!confirm('לאפס את כל הבחירות וההתקדמות?')) return;
    state.answers = new Array(slides.length).fill(null);
    state.marked = new Array(slides.length).fill(false);
    state.finished = false;
    state.timerStart = Date.now();
    saveState();
    slides.forEach(function(s, i) {
      if (!isQuestion(s)) return;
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
    var byPage = {};
    var byDiff = {};
    slides.forEach(function(s, i) {
      if (!isQuestion(s)) return;
      var ans = state.answers[i];
      var right = parseInt(s.dataset.correct, 10);
      var pg = s.dataset.page;
      var diff = s.dataset.difficulty;
      byPage[pg] = byPage[pg] || { total: 0, correct: 0 };
      byDiff[diff] = byDiff[diff] || { total: 0, correct: 0 };
      byPage[pg].total++;
      byDiff[diff].total++;
      if (ans !== null) {
        answered++;
        if (ans === right) {
          correct++;
          byPage[pg].correct++;
          byDiff[diff].correct++;
        }
      }
    });
    var scorePct = Math.round(correct / total * 100);
    var answeredPct = Math.round(answered / total * 100);
    var elapsed = Date.now() - state.timerStart;
    var html = '';
    html += '<div class="results-grid">';
    html += '<div class="result-card"><div class="big">' + correct + ' / ' + total + '</div><div class="label">תשובות נכונות</div></div>';
    html += '<div class="result-card"><div class="big">' + scorePct + '%</div><div class="label">ציון כללי</div></div>';
    html += '<div class="result-card"><div class="big">' + answered + ' / ' + total + '</div><div class="label">נענו (' + answeredPct + '%)</div></div>';
    html += '<div class="result-card"><div class="big">' + formatTime(elapsed) + '</div><div class="label">זמן כולל</div></div>';
    html += '</div>';
    html += '<div class="result-breakdown"><h3>פילוח לפי עמוד</h3>';
    Object.keys(byPage).sort(function(a,b){return +a - +b;}).forEach(function(k) {
      var d = byPage[k];
      html += '<div class="row"><span>עמוד ' + k + '</span><span>' + d.correct + ' / ' + d.total + ' (' + Math.round(d.correct / d.total * 100) + '%)</span></div>';
    });
    html += '</div>';
    html += '<div class="result-breakdown"><h3>פילוח לפי רמת קושי</h3>';
    ['בסיסי','בינוני','מתקדם'].forEach(function(k) {
      var d = byDiff[k];
      if (!d) return;
      html += '<div class="row"><span>' + k + '</span><span>' + d.correct + ' / ' + d.total + ' (' + Math.round(d.correct / d.total * 100) + '%)</span></div>';
    });
    html += '</div>';
    html += '<p style="margin-top:16px;color:var(--muted);font-size:13px">הערה: המבחן הוא כלי הכנה — לא תחליף לראיון אמיתי.</p>';
    body.innerHTML = html;
  }

  go(0);
  renderDots();
  renderDrawerToc();
  renderTopbar();
})();
"""


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html dir="rtl" lang="he">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<meta name="theme-color" content="#0D4D7A" />
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="ראיון CV">
<link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png">
<link rel="icon" type="image/png" sizes="192x192" href="favicon-192.png">
<link rel="icon" type="image/png" sizes="512x512" href="favicon.png">
<link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png">
<title>מבחן הכנה לראיון CV — YOLO, מדדים, פרויקטים · DS23</title>
<style>
__CSS__
</style>
</head>
<body>
<header class="topbar">
  <button class="menu-btn" id="drawerBtn" aria-label="תפריט">☰</button>
  <div class="title">מבחן הכנה לראיון CV — YOLO, מדדים, פרויקטים</div>
  <div class="timer" id="timer" aria-live="polite">00:00</div>
  <div class="score" id="score" aria-live="polite">ציון: 0/0</div>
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
      <label><input type="radio" name="mode" value="practice" checked> מצב תרגול (עם משוב מיידי)</label>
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
<section class="slide" data-idx="-1" data-page="intro">
  <div class="layer-context">מדריך הכנה</div>
  <div class="entry-head"><h2>לפני שמתחילים — תמצית ההכנה לראיון CV</h2></div>
  <div class="intro-body">

<div class="intro-section">
<h3>1 · איך לענות על שאלת CV בראיון</h3>
<p>שאלה טיפוסית בראיון: <em>"איך אתה חושב על X?"</em>. מבנה תשובה שעובד תמיד:</p>
<ol>
<li><b>הגדרה קצרה</b> (שורה אחת): מה זה.</li>
<li><b>דוגמה קונקרטית</b> מפרויקט או מקוד: איפה השתמשת.</li>
<li><b>Trade-off</b>: מתי זה לא מתאים, מה האלטרנטיבה.</li>
</ol>
<p>המראיין לא מחפש חזרה על מאמר — הוא בודק אם אתה יודע <em>מתי</em> להשתמש במה. תשובה שלא מזכירה trade-off נשמעת כמו שיננת.</p>
</div>

<div class="intro-section">
<h3>2 · גיליון מדדים — נוסחאות שצריך לדעת בעל-פה</h3>
<table class="intro-table">
<thead><tr><th>מדד</th><th>נוסחה</th><th>מתי משתמשים</th></tr></thead>
<tbody>
<tr><td><b>Precision</b></td><td>TP / (TP + FP)</td><td>חשוב כש-FP עולה ביוקר (התראת שווא)</td></tr>
<tr><td><b>Recall / Sensitivity</b></td><td>TP / (TP + FN)</td><td>חשוב כש-FN עולה ביוקר (פספוס אירוע)</td></tr>
<tr><td><b>F1</b></td><td>2·P·R / (P + R)</td><td>איזון — harmonic mean, מעדיף את הנמוך</td></tr>
<tr><td><b>Specificity</b></td><td>TN / (TN + FP)</td><td>ברפואה, כש-TN מוגדר</td></tr>
<tr><td><b>Accuracy</b></td><td>(TP + TN) / ALL</td><td>רק כש-classes מאוזנים</td></tr>
<tr><td><b>IoU</b></td><td>Area_intersection / Area_union</td><td>Detection: סף 0.5 = TP</td></tr>
<tr><td><b>mAP@0.5</b></td><td>ממוצע AP ב-IoU=0.5</td><td>benchmark של YOLO, R-CNN</td></tr>
<tr><td><b>mAP@0.5:0.95</b></td><td>ממוצע AP על 10 ספי IoU</td><td>COCO standard, מחמיר יותר</td></tr>
<tr><td><b>MOTA</b></td><td>1 − (FN + FP + IDSW) / GT</td><td>Tracking — שגיאות ביחס ל-GT</td></tr>
<tr><td><b>HOTA</b></td><td>√(DetA · AssA)</td><td>Tracking מודרני — מאזן detection ו-association</td></tr>
</tbody>
</table>
<p class="intro-note"><b>טריק חישוב ידני</b>: תמיד תתחילו מ-TP. Precision = TP/(TP+FP) → אם TP=80 ו-FP=20, אז 80/100 = 0.8.</p>
</div>

<div class="intro-section">
<h3>3 · YOLO v1 → v26 בטבלה אחת</h3>
<table class="intro-table">
<thead><tr><th>גרסה</th><th>שנה</th><th>Anchor</th><th>NMS</th><th>Neck</th><th>חידוש עיקרי</th></tr></thead>
<tbody>
<tr><td>v1-v4</td><td>2016-2020</td><td>כן</td><td>נדרש</td><td>FPN</td><td>Grid-based, single-stage</td></tr>
<tr><td>v5</td><td>2020</td><td>כן</td><td>נדרש</td><td>PANet</td><td>Ultralytics PyTorch, AutoAnchor</td></tr>
<tr><td>v8</td><td>2023</td><td>לא (anchor-free)</td><td>נדרש</td><td>PAN-FPN</td><td>C2f blocks, DFL loss</td></tr>
<tr><td>v10</td><td>2024</td><td>לא</td><td><b>NMS-free</b></td><td>PAN</td><td>Consistent dual assignment</td></tr>
<tr><td>v11</td><td>2024</td><td>לא</td><td>אופציונלי</td><td>PAN</td><td>C3k2, SPPF משופר, pose/seg מאוחדים</td></tr>
<tr><td>v26</td><td>2026</td><td>לא</td><td><b>NMS-free ברירת מחדל</b></td><td>משופר</td><td>one-to-one head, transformer-hybrid</td></tr>
</tbody>
</table>
<p class="intro-note">בחירה מעשית: <b>v8s/v11n</b> לפרודקשן יציב, <b>v26</b> לניסוי חדש. הבדל mAP בין v8 ל-v11 קטן (~1-2), הבדל מהירות גדול יותר.</p>
</div>

<div class="intro-section">
<h3>4 · מושגי core של CNN</h3>
<table class="intro-table">
<thead><tr><th>מושג</th><th>נוסחה/הגדרה</th><th>טריק זכירה</th></tr></thead>
<tbody>
<tr><td><b>Kernel</b></td><td>מטריצת משקלים (3×3, 5×5, 7×7)</td><td>פילטר שמחליק על הקלט</td></tr>
<tr><td><b>Stride</b></td><td>צעד ההזזה של הפילטר</td><td>stride=2 → חוצה גודל</td></tr>
<tr><td><b>Padding</b></td><td>אפסים בשוליים</td><td>same = שומר על גודל, valid = מצטמצם</td></tr>
<tr><td><b>גודל פלט</b></td><td>floor((W + 2P − K) / S) + 1</td><td>בעל-פה!</td></tr>
<tr><td><b>Pooling</b></td><td>Max/Avg 2×2, stride=2</td><td>מקטין מרחבית, שומר עמקות</td></tr>
<tr><td><b>Receptive Field</b></td><td>RF += (K−1) · product(strides)</td><td>כמה קלט "רואה" נוירון אחד בפלט</td></tr>
<tr><td><b>Feature Map</b></td><td>פלט של conv layer</td><td>[C × H × W] → כל ערוץ = דפוס שונה</td></tr>
</tbody>
</table>
</div>

<div class="intro-section">
<h3>5 · יסודות אימון — בלוק דביר לזכור</h3>
<table class="intro-table">
<thead><tr><th>רכיב</th><th>ברירת מחדל חכמה</th><th>מתי לשנות</th></tr></thead>
<tbody>
<tr><td><b>Optimizer</b></td><td>AdamW (lr=1e-3)</td><td>SGD+momentum כש-batch גדול ויש vision backbone</td></tr>
<tr><td><b>Loss (classification)</b></td><td>Cross Entropy</td><td>Focal Loss ב-class imbalance קיצוני</td></tr>
<tr><td><b>Loss (detection box)</b></td><td>IoU / GIoU / CIoU / DIoU</td><td>CIoU מכסה את כולם — default ב-YOLOv5+</td></tr>
<tr><td><b>Init</b></td><td>Kaiming (He) ל-ReLU</td><td>Xavier/Glorot ל-sigmoid/tanh</td></tr>
<tr><td><b>Normalization</b></td><td>BatchNorm (vision)</td><td>LayerNorm (transformers), GroupNorm (batch קטן)</td></tr>
<tr><td><b>Regularization</b></td><td>Weight Decay 1e-4</td><td>Dropout רק ב-FC, לא ב-conv</td></tr>
<tr><td><b>LR Schedule</b></td><td>Cosine annealing</td><td>Step decay כש-loss מתייצב</td></tr>
<tr><td><b>Mixed Precision</b></td><td>FP16 (AMP) על GPU</td><td>FP32 רק אם יש nan בgradients</td></tr>
</tbody>
</table>
</div>

<div class="intro-section">
<h3>6 · Tracking Stack</h3>
<table class="intro-table">
<thead><tr><th>טרקר</th><th>שנה</th><th>Motion</th><th>Association</th><th>Re-ID</th></tr></thead>
<tbody>
<tr><td><b>SORT</b></td><td>2016</td><td>Kalman filter</td><td>Hungarian (IoU)</td><td>לא</td></tr>
<tr><td><b>DeepSORT</b></td><td>2017</td><td>Kalman filter</td><td>Hungarian (IoU + appearance)</td><td>CNN embedding</td></tr>
<tr><td><b>ByteTrack</b></td><td>2022</td><td>Kalman filter</td><td>2-stage (high-conf + low-conf)</td><td>לא</td></tr>
<tr><td><b>BoT-SORT</b></td><td>2022</td><td>Kalman + camera motion</td><td>Hungarian (משופר)</td><td>כן</td></tr>
<tr><td><b>BurstTracker</b> (שלך)</td><td>—</td><td>Constant velocity EMA</td><td>30%/15% radius ב-2 ספים</td><td>לא (בנפרד: OSNet)</td></tr>
</tbody>
</table>
<p class="intro-note"><b>חבילה לחיים</b>: מזהה ברמה גבוהה → Kalman → Hungarian → Re-ID (אם יש חזרות אחרי יציאה).</p>
</div>

<div class="intro-section">
<h3>7 · הפרויקטים שלך בשורה אחת</h3>
<table class="intro-table">
<thead><tr><th>פרויקט</th><th>Stack</th><th>מודל עיקרי</th><th>אתגר</th><th>מדד מפתח</th></tr></thead>
<tbody>
<tr><td><b>Turkey Footfall</b></td><td>Python · GCP e2-micro · Firestore</td><td>YOLOv8s + OSNet Re-ID</td><td>1GB RAM, 4 זרמי HLS במקביל</td><td>Footfall per camera, Re-ID accuracy</td></tr>
<tr><td><b>Real-Time Tracking</b> (YOLO26)</td><td>Python · OpenVINO · FastAPI</td><td>YOLO26 + BurstTracker + YuNet + fast-plate-ocr</td><td>10 שכבות בו-זמנית, CPU only</td><td>Latency per tick, MOTA</td></tr>
<tr><td><b>RoadGuard</b></td><td>onnxruntime-web · FastAPI · LangGraph</td><td>YOLOv8n בדפדפן, 4 RDD2022 classes</td><td>Inference בפלאפון, privacy</td><td>Recall על potholes, F1</td></tr>
<tr><td><b>Beirut Street View</b></td><td>Jupyter · CLIP · FAISS · SegFormer</td><td>CLIP+LogReg + SegFormer-Cityscapes</td><td>43K תמונות, 500 positives בלבד</td><td>AUC (GroupKFold), KS statistic</td></tr>
</tbody>
</table>
</div>

<div class="intro-section">
<h3>8 · 7 מלכודות נפוצות בראיון CV</h3>
<ol class="intro-pitfalls">
<li><b>לא לשאול על constraints</b>: לתת v8x כתשובה לשאלת "איזה מודל?" בלי לשאול על RAM, latency, deployment.</li>
<li><b>לשכוח FP vs FN</b>: להגיד "נרצה F1 גבוה" לכל שאלה. התשובה הנכונה תלויה בעלות של כל סוג שגיאה — נפילה של קשיש ≠ קופה לקנייה.</li>
<li><b>לא להזכיר trade-off</b>: "DeepSORT טוב יותר מ-SORT" — חיובי אבל חסר. התשובה: "טוב יותר ב-ID switches אבל פי 5 איטי, ב-edge כדאי SORT".</li>
<li><b>לערבב mAP@0.5 עם mAP@0.5:0.95</b>: הראשון הוא סף יחיד (רך), השני ממוצע על 10 ספים (מחמיר). COCO בוחר את השני.</li>
<li><b>NMS לפני או אחרי?</b>: NMS מופעל אחרי חיזוי, לא לפני. v10/v26 הם NMS-free — מעבירים לאימון, לא ל-inference.</li>
<li><b>Data leakage ב-CV split</b>: KFold על רצף פריימים = leakage. GroupKFold על sequence_id בפרויקט Beirut פתר בדיוק את זה.</li>
<li><b>Augmentation לא תלוית-משימה</b>: Mosaic נהדר ל-detection, מזיק ל-pose estimation (משבש סטרוקטורת גוף).</li>
</ol>
</div>

<div class="intro-section">
<h3>9 · איך המבחן בנוי</h3>
<p><b>136 שאלות</b> ממוינות לפי קושי: עמודים 1-2 (<b>בסיסי</b>, 19 שאלות) → עמודים 2-7 (<b>בינוני</b>, 45) → עמודים 7-14 (<b>מתקדם</b>, 72).</p>
<p>כפתור <b>מצב תרגול</b> (משוב מיידי אחרי כל תשובה) או <b>מצב סימולציה</b> (משוב רק בסוף). בשני המצבים הפתרון המלא זמין ב-"הצג פתרון מלא".</p>
<p class="intro-start">לחץ <b>הבאה ←</b> להתחיל.</p>
</div>

  </div>
</section>
__SLIDES__
<section class="slide" data-idx="__N__" data-page="results">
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


def main() -> int:
    slides = [slide_html(q, i) for i, q in enumerate(BANK)]
    content = HTML_TEMPLATE
    content = content.replace("__CSS__", CSS)
    content = content.replace("__SLIDES__", "\n".join(slides))
    content = content.replace("__JS__", JS)
    content = content.replace("__N__", str(len(BANK)))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(content, encoding="utf-8")
    # Validate
    errors = []
    seen = set()
    for q in BANK:
        if q.qid in seen:
            errors.append(f"duplicate qid {q.qid}")
        seen.add(q.qid)
        if len(q.options) != 4:
            errors.append(f"{q.qid}: option count != 4")
        if not (0 <= q.correct < 4):
            errors.append(f"{q.qid}: correct out of range")
        if not q.answer.strip():
            errors.append(f"{q.qid}: empty answer")
    if errors:
        for e in errors:
            print("ERR:", e, file=sys.stderr)
        return 1
    print(f"Built {OUT} with {len(BANK)} questions.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
