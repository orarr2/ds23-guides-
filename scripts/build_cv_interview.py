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


def question_html(q, global_idx: int) -> str:
    """Render a single question as a compact article inside a page."""
    opts_html = []
    for i, opt_text in enumerate(q.options):
        opts_html.append(
            f'<div class="option" data-idx="{i}" role="button" tabindex="0">'
            f'<span class="opt-label">{LABELS[i]}</span>'
            f'<div class="opt-content">{bold_fmt(opt_text)}</div>'
            f'</div>'
        )
    stimulus_html = ""
    if hasattr(q, 'stimulus_svg') and q.stimulus_svg:
        stimulus_html = f'<div class="stimulus">{q.stimulus_svg}</div>'
    sol_parts = [f'<div class="sol-answer">{fmt_multiline(q.answer)}</div>']
    if q.code:
        sol_parts.append(f'<pre class="code">{esc(q.code)}</pre>')
    if q.gotchas:
        sol_parts.append(
            f'<div class="sol-gotchas"><strong>שים לב:</strong> {bold_fmt(q.gotchas)}</div>'
        )
    if q.followups:
        sol_parts.append(
            f'<div class="sol-followups"><strong>להעמקה:</strong> {bold_fmt(q.followups)}</div>'
        )
    solution = "".join(sol_parts)
    return (
        f'<article class="question" data-idx="{global_idx}" data-correct="{q.correct}" '
        f'data-qid="{esc(q.qid)}">'
        f'<div class="q-num">שאלה {global_idx + 1}</div>'
        f'<h3 class="q-title">{esc(q.title)}</h3>'
        f'<div class="question-prompt">{bold_fmt(q.prompt)}</div>'
        f'{stimulus_html}'
        f'<div class="options-grid">{"".join(opts_html)}</div>'
        f'<details class="solution"><summary>הצג פתרון מלא</summary>'
        f'<div class="sol-body">{solution}</div>'
        f'</details>'
        f'</article>'
    )


def page_html(questions, page_num: int, start_global_idx: int) -> str:
    """Render a page containing up to 10 questions."""
    q_blocks = [question_html(q, start_global_idx + i) for i, q in enumerate(questions)]
    first = start_global_idx + 1
    last = start_global_idx + len(questions)
    return (
        f'<section class="slide page-of-questions" data-page="{page_num}">'
        f'<div class="page-header-strip">עמוד {page_num} · שאלות {first}–{last}</div>'
        f'{"".join(q_blocks)}'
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

/* Topbar — compact, no timer */
header.topbar {
  position: fixed; top: 0; right: 0; left: 0; height: 48px;
  background: var(--accent); color: white;
  display: flex; align-items: center; padding: 0 12px;
  z-index: 10; border-bottom: 1px solid var(--accent);
  gap: 8px;
}
.topbar .menu-btn { background: transparent; color: white; border: 1px solid rgba(255,255,255,0.3);
  font-size: 18px; padding: 3px 10px; border-radius: 3px; cursor: pointer; }
.topbar .menu-btn:hover { background: rgba(255,255,255,0.1); }
.topbar .title { font-size: 14px; font-weight: 600; flex: 1; }
.topbar .score {
  font-size: 12px; padding: 3px 8px;
  border: 1px solid rgba(255,255,255,0.3); border-radius: 3px;
  white-space: nowrap;
}
.topbar .counter { font-size: 12px; opacity: 0.9; padding: 3px 8px;
  border: 1px solid rgba(255,255,255,0.3); border-radius: 3px; white-space: nowrap; }
@media (max-width: 500px) {
  .topbar .title { display: none; }
}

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
  position: fixed; top: 48px; bottom: 56px; right: 0; left: 0;
  overflow-y: auto; padding: 10px 18px; background: var(--surface);
}
@media (max-width: 720px) { .slides-area { padding: 8px 8px; } }
.slide { display: none; max-width: 100%; margin: 0; }
.slide.active { display: block; }
/* Intro: allow the guide to stretch wide too */
.slide[data-page="intro"] .intro-body,
.slide[data-page="intro2"] .intro-body { max-width: none; width: 100%; }

/* Strip at the top of each question page showing page number */
.page-header-strip {
  background: var(--fg); color: var(--bg);
  padding: 8px 14px; border-radius: 4px; margin-bottom: 12px;
  font-size: 14px; font-weight: 600; text-align: center;
  position: sticky; top: 0; z-index: 2;
}

/* Compact question card: each question a tight block */
.question {
  background: var(--bg); border: 1px solid var(--border);
  border-radius: 4px; padding: 12px 14px; margin-bottom: 14px;
}
.question .q-num {
  font-size: 12px; color: var(--muted); font-weight: 600;
  margin-bottom: 4px;
}
.question .q-title {
  font-size: 16px; font-weight: 700; margin: 0 0 8px 0;
  color: var(--fg); line-height: 1.3;
}

.question-prompt {
  padding: 8px 12px; margin-bottom: 10px;
  background: var(--surface); border-right: 3px solid var(--accent);
  border-radius: 3px; font-size: 14px; line-height: 1.55;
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
.intro-toc-note {
  background: var(--accent-soft); padding: 12px 16px; border-radius: 4px;
  font-size: 14px; color: var(--muted); margin-bottom: 20px !important;
  border-right: 3px solid var(--border-strong);
}
/* Figures — inline SVG diagrams in the intro guide */
.intro-figure {
  background: var(--bg); border: 1px solid var(--border);
  border-radius: 4px; padding: 14px; margin: 14px 0; text-align: center;
}
.intro-figure svg { max-width: 100%; height: auto; display: inline-block; }
.intro-figure .fig-caption {
  font-size: 12px; color: var(--muted); margin-top: 6px;
  text-align: center; font-style: italic;
}
.intro-figure-row {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 10px; margin: 14px 0;
}
.intro-figure-row .intro-figure { margin: 0; }
.intro-section ul { list-style: disc; padding-right: 22px; }
.intro-section p b, .intro-section li b { font-weight: 700; color: var(--fg); }
.intro-section code { direction: ltr; unicode-bidi: isolate; background: var(--accent-soft);
  padding: 1px 5px; border-radius: 3px; font-family: Consolas, monospace; font-size: 13px; }
@media (max-width: 600px) {
  .intro-table { font-size: 11px; }
  .intro-table th, .intro-table td { padding: 5px 6px; }
  .intro-section { padding: 12px 10px; }
  .intro-section h3 { font-size: 15px; }
}
.question-prompt code { background: var(--accent-soft); padding: 1px 6px; border-radius: 3px;
  direction: ltr; unicode-bidi: isolate; font-family: Consolas, monospace; font-size: 14px; }
.question-prompt strong { font-weight: 700; }

.options-grid { display: flex; flex-direction: column; gap: 5px; margin: 8px 0 0 0; }
.option {
  padding: 7px 10px; border: 1px solid var(--border); border-radius: 3px;
  cursor: pointer; background: var(--bg); display: flex; align-items: flex-start;
  gap: 8px; transition: border-color .12s;
}
.option:hover { border-color: var(--border-strong); }
.option .opt-label { font-size: 12px; font-weight: 700; color: var(--fg);
  min-width: 20px;
  border: 1px solid var(--border);
  border-radius: 50%;
  width: 22px; height: 22px; display: inline-flex; align-items: center; justify-content: center;
  flex-shrink: 0; margin-top: 1px; }
.option .opt-content { flex: 1; text-align: right; font-size: 13.5px; line-height: 1.5; }
.option .opt-content code { background: var(--accent-soft); padding: 1px 5px; border-radius: 3px;
  direction: ltr; unicode-bidi: isolate; font-family: Consolas, monospace; font-size: 12px; }
.option .opt-content strong { font-weight: 700; }
.option.selected { border-color: var(--accent); border-width: 2px; padding: 6px 9px; }
.option.selected .opt-label { background: var(--accent); color: white; border-color: var(--accent); }
.option.correct { border: 2px solid var(--ok); padding: 6px 9px; }
.option.wrong   { border: 2px solid var(--bad); padding: 6px 9px; }

.solution { margin-top: 8px; }
.solution summary {
  cursor: pointer; padding: 5px 10px;
  background: var(--accent-soft); border: 1px solid var(--border);
  border-radius: 3px; font-size: 12px; font-weight: 600;
  display: inline-block; list-style: none;
}
.solution summary::-webkit-details-marker { display: none; }
.solution[open] summary { background: var(--accent); color: white; border-color: var(--accent); }
.solution .sol-body {
  margin-top: 8px; padding: 10px 14px;
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 3px; font-size: 13px; line-height: 1.6;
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
  position: fixed; bottom: 0; right: 0; left: 0; height: 56px;
  background: var(--bg); border-top: 1px solid var(--border);
  display: flex; align-items: center; padding: 0 10px;
  z-index: 10; gap: 10px;
}
.nav-arrow {
  background: var(--accent); color: white; border: none;
  padding: 7px 14px; border-radius: 3px; cursor: pointer;
  font-size: 13px; font-weight: 600; display: inline-flex; align-items: center; gap: 5px;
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
  function isQuestionPage(s) {
    var p = s.dataset.page;
    return p !== 'intro' && p !== 'intro2' && p !== 'results';
  }
  // All question articles across all pages (global question index = article order)
  var allQuestions = Array.prototype.slice.call(document.querySelectorAll('.question'));
  var totalQ = allQuestions.length;
  var state = {
    current: 0,
    answers: new Array(totalQ).fill(null),
    marked: new Array(totalQ).fill(false),
    mode: 'practice',
    finished: false
  };

  function qs(sel, root) { return (root || document).querySelector(sel); }
  function qsa(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }

  function saveState() {
    try {
      localStorage.setItem('ds23-cv-interview', JSON.stringify({
        answers: state.answers, marked: state.marked, mode: state.mode,
        finished: state.finished
      }));
    } catch (e) {}
  }
  function loadState() {
    try {
      var raw = localStorage.getItem('ds23-cv-interview');
      if (!raw) return;
      var s = JSON.parse(raw);
      if (s.answers && s.answers.length === totalQ) {
        state.answers = s.answers;
        state.marked = s.marked || state.marked;
        state.mode = s.mode || 'practice';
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
      qs('#counter').textContent = 'מדריך ההכנה';
    } else if (s.dataset.page === 'intro2') {
      qs('#counter').textContent = 'פרויקט Turkey';
    } else {
      // Count question-pages only, exclude intro/results
      var qPages = slides.filter(isQuestionPage).length;
      var pgNum = parseInt(s.dataset.page, 10);
      qs('#counter').textContent = 'עמוד ' + pgNum + ' מתוך ' + qPages;
    }
    var answered = 0, correct = 0;
    for (var i = 0; i < totalQ; i++) {
      if (state.answers[i] !== null) {
        answered++;
        var c = parseInt(allQuestions[i].dataset.correct, 10);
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
      if (s.dataset.page === 'intro') d.textContent = 'מ';
      else if (s.dataset.page === 'intro2') d.textContent = 'ט';
      else if (s.dataset.page === 'results') d.textContent = 'ת';
      else d.textContent = s.dataset.page;
      if (i === state.current) { d.classList.add('active'); activeDot = d; }
      // Page-level completion indicator (colored if all questions in page answered)
      if (isQuestionPage(s)) {
        var qs_in_page = Array.prototype.slice.call(s.querySelectorAll('.question'));
        var allAnswered = true, allCorrect = true, anyAnswered = false;
        qs_in_page.forEach(function(qel) {
          var qIdx = parseInt(qel.dataset.idx, 10);
          if (state.answers[qIdx] === null) { allAnswered = false; }
          else {
            anyAnswered = true;
            if (state.answers[qIdx] !== parseInt(qel.dataset.correct, 10)) allCorrect = false;
          }
        });
        if (allAnswered && (state.finished || state.mode === 'practice')) {
          d.classList.add(allCorrect ? 'correct' : 'wrong');
        } else if (anyAnswered) {
          d.classList.add('answered');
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
    // Show all intro slides at top
    slides.forEach(function(s, idx) {
      if (s.dataset.page !== 'intro' && s.dataset.page !== 'intro2') return;
      var introLi = document.createElement('div');
      introLi.className = 'drawer-intro-link';
      var aIntro = document.createElement('a');
      aIntro.href = '#';
      aIntro.textContent = s.dataset.page === 'intro' ? 'מדריך ההכנה' : 'פרויקט Turkey Footfall';
      if (state.current === idx) aIntro.classList.add('active');
      aIntro.addEventListener('click', function(e) { e.preventDefault(); closeDrawer(); go(idx); });
      introLi.appendChild(aIntro);
      toc.appendChild(introLi);
    });
    slides.forEach(function(s, slideIdx) {
      if (!isQuestionPage(s)) return;
      var det = document.createElement('details');
      det.open = (slideIdx === state.current);
      var sum = document.createElement('summary');
      var pgNum = s.dataset.page;
      var qs_in_page = Array.prototype.slice.call(s.querySelectorAll('.question'));
      var first = qs_in_page.length ? parseInt(qs_in_page[0].dataset.idx, 10) + 1 : 0;
      var last = qs_in_page.length ? parseInt(qs_in_page[qs_in_page.length - 1].dataset.idx, 10) + 1 : 0;
      sum.textContent = 'עמוד ' + pgNum + ' (שאלות ' + first + '–' + last + ')';
      det.appendChild(sum);
      var ul = document.createElement('ul');
      qs_in_page.forEach(function(qel) {
        var qIdx = parseInt(qel.dataset.idx, 10);
        var li = document.createElement('li');
        var a = document.createElement('a');
        a.textContent = (qIdx + 1) + '. ' + qel.querySelector('.q-title').textContent;
        a.href = '#';
        if (state.answers[qIdx] !== null) a.classList.add('answered');
        if (state.marked[qIdx]) a.classList.add('marked');
        a.addEventListener('click', function(e) {
          e.preventDefault(); closeDrawer(); go(slideIdx);
          setTimeout(function() { qel.scrollIntoView({behavior:'smooth', block:'start'}); }, 80);
        });
        li.appendChild(a);
        ul.appendChild(li);
      });
      det.appendChild(ul);
      toc.appendChild(det);
    });
    var sp = qs('#sectionProgress');
    var answered = state.answers.filter(function(a){return a !== null;}).length;
    sp.textContent = 'ענית על ' + answered + ' מתוך ' + totalQ + ' שאלות';
  }

  // Wire up option clicks for every question across all pages
  allQuestions.forEach(function(qel) {
    var qIdx = parseInt(qel.dataset.idx, 10);
    qsa('.option', qel).forEach(function(opt, oi) {
      function select() {
        state.answers[qIdx] = oi;
        updateQuestionFeedback(qel, qIdx);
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
  });

  function updateQuestionFeedback(qel, qIdx) {
    var sel = state.answers[qIdx];
    var correct = parseInt(qel.dataset.correct, 10);
    var showFeedback = state.finished || state.mode === 'practice';
    qsa('.option', qel).forEach(function(opt, oi) {
      opt.classList.remove('selected', 'correct', 'wrong');
      if (oi === sel) opt.classList.add('selected');
      if (showFeedback && sel !== null) {
        if (oi === correct) opt.classList.add('correct');
        if (oi === sel && sel !== correct) opt.classList.add('wrong');
      }
    });
  }
  allQuestions.forEach(function(qel) {
    updateQuestionFeedback(qel, parseInt(qel.dataset.idx, 10));
  });

  qs('#prevBtn').addEventListener('click', function() { go(state.current - 1); });
  qs('#nextBtn').addEventListener('click', function() { go(state.current + 1); });

  document.addEventListener('keydown', function(e) {
    if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;
    if (e.key === 'ArrowLeft') go(state.current + 1);
    else if (e.key === 'ArrowRight') go(state.current - 1);
    else if (e.key === 'Escape') closeDrawer();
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
      allQuestions.forEach(function(qel) {
        updateQuestionFeedback(qel, parseInt(qel.dataset.idx, 10));
      });
      renderDots();
    });
  });

  qs('#finishBtn').addEventListener('click', function() {
    state.finished = true;
    saveState();
    allQuestions.forEach(function(qel) {
      updateQuestionFeedback(qel, parseInt(qel.dataset.idx, 10));
    });
    go(slides.length - 1);
  });

  qs('#resetBtn').addEventListener('click', function() {
    if (!confirm('לאפס את כל הבחירות וההתקדמות?')) return;
    state.answers = new Array(totalQ).fill(null);
    state.marked = new Array(totalQ).fill(false);
    state.finished = false;
    saveState();
    allQuestions.forEach(function(qel) {
      updateQuestionFeedback(qel, parseInt(qel.dataset.idx, 10));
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
    slides.forEach(function(s) {
      if (!isQuestionPage(s)) return;
      var pg = s.dataset.page;
      byPage[pg] = byPage[pg] || { total: 0, correct: 0 };
      qsa('.question', s).forEach(function(qel) {
        var qIdx = parseInt(qel.dataset.idx, 10);
        var right = parseInt(qel.dataset.correct, 10);
        byPage[pg].total++;
        if (state.answers[qIdx] !== null) {
          answered++;
          if (state.answers[qIdx] === right) {
            correct++;
            byPage[pg].correct++;
          }
        }
      });
    });
    var scorePct = total ? Math.round(correct / total * 100) : 0;
    var answeredPct = total ? Math.round(answered / total * 100) : 0;
    var html = '';
    html += '<div class="results-grid">';
    html += '<div class="result-card"><div class="big">' + correct + ' / ' + total + '</div><div class="label">תשובות נכונות</div></div>';
    html += '<div class="result-card"><div class="big">' + scorePct + '%</div><div class="label">ציון כללי</div></div>';
    html += '<div class="result-card"><div class="big">' + answered + ' / ' + total + '</div><div class="label">נענו (' + answeredPct + '%)</div></div>';
    html += '</div>';
    html += '<div class="result-breakdown"><h3>פילוח לפי עמוד</h3>';
    Object.keys(byPage).sort(function(a,b){return +a - +b;}).forEach(function(k) {
      var d = byPage[k];
      html += '<div class="row"><span>עמוד ' + k + '</span><span>' + d.correct + ' / ' + d.total + ' (' + Math.round(d.correct / d.total * 100) + '%)</span></div>';
    });
    html += '</div>';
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
  <div class="title">מבחן הכנה לראיון CV</div>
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
  <div class="entry-head"><h2>מדריך תיאורטי לראייה ממוחשבת</h2></div>
  <div class="intro-body">

<p class="intro-toc-note">המדריך מכיל הגדרות, נוסחאות והסברים תיאורטיים של המושגים שנבחנים במבחן. החומר מרוכז ממדריכי DS23 (Deep Learning, Classical ML, AI Models).</p>

<div class="intro-section">
<h3>טבלת מדדים ונוסחאות</h3>
<table class="intro-table">
<thead><tr><th>מדד</th><th>נוסחה</th><th>טווח</th><th>הסבר בעברית</th></tr></thead>
<tbody>
<tr><td>Precision</td><td>TP / (TP + FP)</td><td>[0, 1]</td>
<td>דיוק — מכל תחזיות חיוביות של המודל, איזה אחוז נכון. גבוה = מעט התראות שווא.</td></tr>
<tr><td>Recall</td><td>TP / (TP + FN)</td><td>[0, 1]</td>
<td>רגישות — מכל האובייקטים האמיתיים, איזה אחוז המודל תפס. גבוה = מעט פספוסים.</td></tr>
<tr><td>F1</td><td>2·P·R / (P + R)</td><td>[0, 1]</td>
<td>ממוצע הרמוני של דיוק ורגישות. נגרר לערך הנמוך מביניהם, מדד מאוזן.</td></tr>
<tr><td>Fβ</td><td>(1+β²)·P·R / (β²·P + R)</td><td>[0, 1]</td>
<td>F1 כללי עם משקל. β=2 מעדיף רגישות, β=0.5 מעדיף דיוק.</td></tr>
<tr><td>Specificity</td><td>TN / (TN + FP)</td><td>[0, 1]</td>
<td>סגוליות — מכל השליליים האמיתיים, איזה אחוז המודל זיהה נכון. משמש ברפואה.</td></tr>
<tr><td>Accuracy</td><td>(TP + TN) / ALL</td><td>[0, 1]</td>
<td>אחוז התחזיות הנכונות מתוך כולן. מטעה כשקלאסים לא מאוזנים.</td></tr>
<tr><td>IoU</td><td>|A ∩ B| / |A ∪ B|</td><td>[0, 1]</td>
<td>יחס חפיפה לאיחוד בין שתי תיבות. מעל 0.5 נחשב זיהוי תקף ב-COCO.</td></tr>
<tr><td>GIoU</td><td>IoU - |C − A∪B| / |C|</td><td>[-1, 1]</td>
<td>IoU מוכלל — מעניש גם כשהתיבות רחוקות לגמרי ו-IoU הרגיל שווה אפס.</td></tr>
<tr><td>mAP</td><td>(1/N)·Σ AP_class</td><td>[0, 1]</td>
<td>ממוצע Average Precision על פני כל הקלאסים. המדד המרכזי להשוואת מזהי עצמים.</td></tr>
<tr><td>AP</td><td>∫₀¹ p(r) dr</td><td>[0, 1]</td>
<td>שטח מתחת לעקומת Precision-Recall עבור קלאס אחד.</td></tr>
<tr><td>MOTA</td><td>1 - (FN+FP+IDSW)/GT</td><td>(-∞, 1]</td>
<td>מדד איכות למעקב — סופר פספוסים, התראות שווא והחלפות זהות של אובייקט.</td></tr>
<tr><td>MOTP</td><td>ממוצע IoU בהתאמות</td><td>[0, 1]</td>
<td>דיוק מיקום של תיבות מעקב — כמה מדויקת תיבת המעקב יחסית לאמת.</td></tr>
<tr><td>HOTA</td><td>√(DetA · AssA)</td><td>[0, 1]</td>
<td>המדד המודרני למעקב — איזון בין זיהוי לקישור זהויות לאורך זמן.</td></tr>
<tr><td>Cosine Sim</td><td>(a·b) / (‖a‖·‖b‖)</td><td>[-1, 1]</td>
<td>דמיון קוסינוס — מודד את הזווית בין שני וקטורים. סטנדרט ל-embeddings.</td></tr>
<tr><td>Cross Entropy</td><td>-Σ y · log(ŷ)</td><td>[0, ∞)</td>
<td>אנטרופיה חוצה — המרחק בין התפלגות התחזית להתפלגות האמת. לקלסיפיקציה.</td></tr>
<tr><td>Focal Loss</td><td>-(1-p)^γ · log(p)</td><td>[0, ∞)</td>
<td>Cross Entropy עם משקל שמוריד תרומת דגימות קלות. לחוסר איזון קיצוני.</td></tr>
<tr><td>Output size (conv)</td><td>floor((in+2P-K)/S)+1</td><td>שלם</td>
<td>גודל הפלט של שכבת קונבולוציה לפי קלט, ריפוד, גרעין וצעד.</td></tr>
<tr><td>Receptive Field</td><td>RF_prev + (K-1)·Π(strides)</td><td>שלם</td>
<td>שדה הקליטה — גודל האזור בקלט שמשפיע על נוירון בשכבה עמוקה.</td></tr>
</tbody>
</table>
</div>

<div class="intro-section">
<h3>פרספטרון ורשת נוירונים</h3>
<p><b>פרספטרון</b> הוא יחידה בסיסית בלמידה העמוקה. מקבל וקטור קלט x, משקולות w, בייאס b, ומחזיר z = w·x + b. הפלט עובר דרך פונקציית אקטיבציה לא-לינארית.</p>
<p><b>שכבה פשוטה אחת</b> של פרספטרונים מסוגלת לפתור בעיות לינארית-נפרדות בלבד. בעיית XOR (הוכחת Minsky ו-Papert, 1969) הדגימה שפרספטרון יחיד לא יכול לפתור פונקציות לא-לינאריות, מה שעצר את המחקר עד גילוי של <b>backpropagation</b> (Rumelhart, Hinton, Williams, 1986).</p>
<p><b>פרספטרון רב-שכבתי (MLP)</b> כולל שכבת קלט, שכבה/ות נסתרת/ות, ושכבת פלט. בין כל שתי שכבות עוברים weights + bias + activation. MLP עם שכבה נסתרת אחת ומספיק נוירונים הוא <b>universal approximator</b>: יכול לקרב כל פונקציה רציפה.</p>
</div>

<div class="intro-section">
<h3>פונקציות אקטיבציה</h3>
<div class="intro-figure">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 220" style="max-width:100%;height:auto">
  <rect x="40" y="20" width="480" height="160" fill="#FAFAFA" stroke="#9CA3AF"/>
  <line x1="40" y1="100" x2="520" y2="100" stroke="#6B7280" stroke-width="0.5"/>
  <line x1="280" y1="20" x2="280" y2="180" stroke="#6B7280" stroke-width="0.5"/>
  <text x="40" y="195" font-size="10" fill="#6B7280">-5</text>
  <text x="515" y="195" font-size="10" fill="#6B7280">+5</text>
  <text x="285" y="33" font-size="10" fill="#6B7280">y</text>
  <text x="510" y="115" font-size="10" fill="#6B7280">x</text>
  <!-- ReLU: 0 for x<0, x for x>=0 -->
  <polyline points="40,100 280,100 520,20" fill="none" stroke="#111827" stroke-width="2"/>
  <text x="485" y="35" font-size="11" fill="#111827" font-weight="600">ReLU</text>
  <!-- Sigmoid -->
  <path d="M 40,100 Q 200,100 280,50 T 520,32" fill="none" stroke="#2563EB" stroke-width="2"/>
  <text x="485" y="55" font-size="11" fill="#2563EB" font-weight="600">Sigmoid</text>
  <!-- Tanh: -1 to +1 -->
  <path d="M 40,132 Q 200,132 280,100 T 520,68" fill="none" stroke="#DC2626" stroke-width="2"/>
  <text x="485" y="75" font-size="11" fill="#DC2626" font-weight="600">Tanh</text>
  <!-- GELU -->
  <path d="M 40,100 Q 200,100 280,95 Q 350,80 400,55 T 520,25" fill="none" stroke="#059669" stroke-width="2" stroke-dasharray="3,3"/>
  <text x="485" y="155" font-size="11" fill="#059669" font-weight="600">GELU</text>
</svg>
<div class="fig-caption">השוואת פונקציות אקטיבציה עיקריות. ציר x: קלט z. ציר y: פלט f(z).</div>
</div>
<table class="intro-table">
<thead><tr><th>פונקציה</th><th>נוסחה</th><th>טווח</th><th>שימוש עיקרי</th></tr></thead>
<tbody>
<tr><td><b>Sigmoid</b></td><td>σ(x) = 1/(1+e⁻ˣ)</td><td>(0, 1)</td><td>פלט בינארי, gate ב-LSTM</td></tr>
<tr><td><b>Tanh</b></td><td>(eˣ - e⁻ˣ)/(eˣ + e⁻ˣ)</td><td>(-1, 1)</td><td>RNN מסורתי</td></tr>
<tr><td><b>ReLU</b></td><td>max(0, x)</td><td>[0, ∞)</td><td>שכבות נסתרות CNN (default)</td></tr>
<tr><td><b>Leaky ReLU</b></td><td>max(0.01·x, x)</td><td>(-∞, ∞)</td><td>פתרון ל-dying ReLU</td></tr>
<tr><td><b>PReLU</b></td><td>max(α·x, x), α נלמד</td><td>(-∞, ∞)</td><td>משופר על Leaky</td></tr>
<tr><td><b>ELU</b></td><td>x אם x>0, אחרת α(eˣ-1)</td><td>(-α, ∞)</td><td>smoother ReLU</td></tr>
<tr><td><b>GELU</b></td><td>x·Φ(x)</td><td>(-∞, ∞)</td><td>Transformers (BERT, GPT)</td></tr>
<tr><td><b>SiLU / Swish</b></td><td>x·σ(x)</td><td>(-∞, ∞)</td><td>YOLOv5+, EfficientNet</td></tr>
<tr><td><b>Softmax</b></td><td>e^xᵢ / Σe^xⱼ</td><td>(0, 1), Σ=1</td><td>classification multi-class</td></tr>
</tbody>
</table>
<p><b>Dying ReLU</b>: גרדיאנט של ReLU הוא 0 לכל x < 0. אם נוירון מקבל קלטים שליליים בעקביות, הוא "מת" ולא מתאמן. Leaky ReLU מחליף את 0 ב-0.01x שומר על גרדיאנט חלש.</p>
<p><b>Vanishing Gradient</b> ב-Sigmoid/Tanh: הנגזרות בקצוות קרובות ל-0. ברשתות עמוקות, הגרדיאנט מוכפל שכבה אחרי שכבה ונהיה מבוטל. ReLU פותר כי הנגזרת בחלק החיובי היא 1.</p>
</div>

<div class="intro-section">
<h3>יסודות CNN - קונבולוציה, פילטרים, מבנה</h3>
<div class="intro-figure-row">
<div class="intro-figure">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 180" style="max-width:100%;height:auto">
  <text x="160" y="15" text-anchor="middle" font-size="12" fill="#111" font-weight="600">פעולת קונבולוציה</text>
  <!-- Input 5x5 -->
  <g>
  <text x="50" y="30" text-anchor="middle" font-size="10" fill="#6B7280">קלט 5×5</text>
  <g font-family="monospace" font-size="10" fill="#111">
    <rect x="10" y="35" width="80" height="80" fill="#FFF" stroke="#9CA3AF"/>
    <rect x="10" y="35" width="48" height="48" fill="#FEF3C7" stroke="#F59E0B" stroke-width="1.5"/>
    <text x="20" y="50">3</text><text x="36" y="50">1</text><text x="52" y="50">2</text><text x="68" y="50">0</text><text x="84" y="50">1</text>
    <text x="20" y="66">0</text><text x="36" y="66">2</text><text x="52" y="66">1</text><text x="68" y="66">3</text><text x="84" y="66">0</text>
    <text x="20" y="82">1</text><text x="36" y="82">0</text><text x="52" y="82">2</text><text x="68" y="82">1</text><text x="84" y="82">2</text>
    <text x="20" y="98">2</text><text x="36" y="98">1</text><text x="52" y="98">0</text><text x="68" y="98">2</text><text x="84" y="98">1</text>
    <text x="20" y="114">1</text><text x="36" y="114">3</text><text x="52" y="114">2</text><text x="68" y="114">0</text><text x="84" y="114">1</text>
  </g>
  </g>
  <!-- Arrow -->
  <path d="M 100 75 L 130 75" stroke="#111" stroke-width="1.5" fill="none" marker-end="url(#ar1)"/>
  <defs><marker id="ar1" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
    <path d="M0,0 L6,3 L0,6 Z" fill="#111"/>
  </marker></defs>
  <!-- Kernel -->
  <g>
  <text x="170" y="30" text-anchor="middle" font-size="10" fill="#6B7280">גרעין 3×3</text>
  <g font-family="monospace" font-size="10" fill="#111">
    <rect x="140" y="35" width="60" height="60" fill="#DBEAFE" stroke="#2563EB" stroke-width="1.5"/>
    <text x="150" y="50">1</text><text x="166" y="50">0</text><text x="182" y="50">-1</text>
    <text x="150" y="66">1</text><text x="166" y="66">0</text><text x="182" y="66">-1</text>
    <text x="150" y="82">1</text><text x="166" y="82">0</text><text x="182" y="82">-1</text>
  </g>
  </g>
  <!-- Arrow -->
  <path d="M 200 75 L 230 75" stroke="#111" stroke-width="1.5" fill="none" marker-end="url(#ar1)"/>
  <!-- Output -->
  <g>
  <text x="280" y="30" text-anchor="middle" font-size="10" fill="#6B7280">פלט 3×3</text>
  <g font-family="monospace" font-size="10" fill="#111">
    <rect x="240" y="35" width="60" height="60" fill="#FFF" stroke="#9CA3AF"/>
    <rect x="240" y="35" width="20" height="20" fill="#DCFCE7" stroke="#16A34A" stroke-width="1.5"/>
    <text x="250" y="50">3</text><text x="266" y="50">-5</text><text x="282" y="50">-1</text>
    <text x="250" y="66">-1</text><text x="266" y="66">2</text><text x="282" y="66">0</text>
    <text x="250" y="82">3</text><text x="266" y="82">-2</text><text x="282" y="82">1</text>
  </g>
  </g>
  <!-- Legend -->
  <text x="160" y="140" text-anchor="middle" font-size="9" fill="#92400E">צהוב: חלון 3×3 של הקלט שמוכפל element-wise בגרעין</text>
  <text x="160" y="155" text-anchor="middle" font-size="9" fill="#166534">ירוק: מיקום הפלט המתאים (סכום המכפלות)</text>
  <text x="160" y="170" text-anchor="middle" font-size="9" fill="#2563EB">כחול: הגרעין זז ב-stride=1, החלון מזיז ימינה ולמטה</text>
</svg>
<div class="fig-caption">קונבולוציה 2D: גרעין מחליק על הקלט, כל מיקום מייצר פיקסל אחד בפלט.</div>
</div>
<div class="intro-figure">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 180" style="max-width:100%;height:auto">
  <text x="160" y="15" text-anchor="middle" font-size="12" fill="#111" font-weight="600">Padding: valid מול same</text>
  <!-- Valid (no padding) -->
  <g>
    <text x="70" y="35" text-anchor="middle" font-size="10" fill="#6B7280">valid (ללא ריפוד)</text>
    <rect x="30" y="40" width="80" height="80" fill="#FFF" stroke="#9CA3AF"/>
    <text x="70" y="85" text-anchor="middle" font-size="12" fill="#111">5×5</text>
    <text x="70" y="128" text-anchor="middle" font-size="9" fill="#6B7280">kernel 3×3</text>
    <rect x="50" y="138" width="40" height="30" fill="#DCFCE7" stroke="#16A34A"/>
    <text x="70" y="158" text-anchor="middle" font-size="11" fill="#166534">פלט 3×3</text>
  </g>
  <!-- Same padding -->
  <g>
    <text x="250" y="35" text-anchor="middle" font-size="10" fill="#6B7280">same (ריפוד=1)</text>
    <!-- Padded area -->
    <rect x="195" y="40" width="110" height="80" fill="#FEF3C7" stroke="#F59E0B" stroke-dasharray="3,2"/>
    <rect x="210" y="51" width="80" height="58" fill="#FFF" stroke="#9CA3AF"/>
    <text x="250" y="85" text-anchor="middle" font-size="12" fill="#111">5×5</text>
    <text x="195" y="51" font-size="7" fill="#92400E">0 0 0 0 0</text>
    <text x="250" y="128" text-anchor="middle" font-size="9" fill="#6B7280">kernel 3×3</text>
    <rect x="210" y="138" width="80" height="30" fill="#DCFCE7" stroke="#16A34A"/>
    <text x="250" y="158" text-anchor="middle" font-size="11" fill="#166534">פלט 5×5</text>
  </g>
</svg>
<div class="fig-caption">valid מצמצם את הפלט. same מוסיף אפסים בקצוות ושומר על הגודל.</div>
</div>
</div>
<p><b>Kernel / Filter</b> - מטריצה קטנה של משקלים (בד"כ 3×3, 5×5, או 7×7) שמחליקה על הקלט ומחשבת מכפלה אלמנטית בכל מיקום. כל kernel מזהה דפוס מקומי אחד (קצה אנכי, קצה אופקי, גוון ורוד, וכו').</p>
<p><b>Channels</b> - תמונת RGB היא קלט בגודל [3 × H × W]. שכבת conv עם 32 פילטרים מייצרת feature map בגודל [32 × H' × W']. כל אחד מ-32 הערוצים הוא "מפת תגובה" של פילטר אחד על התמונה.</p>
<p><b>Stride</b> - צעד ההזזה של הפילטר. stride=1 = מזיז פיקסל אחד בכל צעד, stride=2 = מדלג על פיקסל וחוצה את רזולוציית הפלט.</p>
<p><b>Padding</b> - אפסים (או reflect, replicate) מסביב לקלט לפני הקונבולוציה. <i>same padding</i> שומר על גודל הקלט, <i>valid padding</i> (בלי padding) מקטין את הפלט. כדי לשמור על הגודל עם kernel 3×3 נדרש padding=1; עם kernel 5×5, padding=2.</p>
<p><b>נוסחת גודל הפלט</b>: <code dir="ltr">out = floor((in + 2·P − K) / S) + 1</code></p>
<p><b>Pooling</b> - מקטין רזולוציה מרחבית ללא משקלים נלמדים. <i>Max Pooling</i> לוקח את הערך הגבוה בכל חלון (שומר על הפיצ'רים הבולטים), <i>Average Pooling</i> ממצע (חלק יותר). <i>Global Average Pooling</i> מחליף FC בסוף CNN: ממצע כל feature map לערך יחיד.</p>
<p><b>Feature Map</b> - הפלט של שכבת conv. מייצג "איפה בתמונה הופיע הדפוס שהפילטר מחפש". שכבות מוקדמות מזהות קצוות ופינות, עמוקות יותר - חלקי אובייקטים (עיניים, גלגלים), עמוקות ביותר - אובייקטים שלמים.</p>
<p><b>Receptive Field</b> - שטח הקלט שמשפיע על נוירון בשכבה עמוקה. נוסחה מצטברת: <code dir="ltr">RF = RF_prev + (K − 1) · Π(strides)</code>. שלוש שכבות של conv 3×3 ברצף נותנות RF של 7×7, זול יותר פרמטרים משכבה אחת של 7×7 (ויותר לא-לינארית).</p>
<p><b>1×1 Convolution</b> - מקטין או מגדיל את מספר הערוצים בלי לשנות רזולוציה מרחבית. משמש ב-<i>bottleneck blocks</i> (ResNet): 1×1 → 3×3 → 1×1 חוסך פרמטרים ביחס ל-3×3 בלבד.</p>
<p><b>Dilated (Atrous) Convolution</b> - הפילטר מדלג על פיקסלים בתוך הקלט. dilation=2 עם kernel 3×3 מכסה 5×5 בפועל. מרחיב RF בלי להקטין רזולוציה - שימושי בסגמנטציה.</p>
</div>

<div class="intro-section">
<h3>Normalization ו-Regularization</h3>
<p><b>Batch Normalization (BN)</b> - מנרמל את הפלט של כל שכבה על פני ה-batch. <code dir="ltr">y = γ·(x − μ_batch)/σ_batch + β</code>. γ ו-β נלמדים. יתרונות: אימון מהיר יותר, סיבוכיות פחותה לinitialization, רגולריזציה קלה. חיסרון: תלוי ב-batch size (batch=1 לא עובד).</p>
<p><b>Layer Normalization (LN)</b> - מנרמל על פני ערוצי הפיצ'רים של כל דגימה בנפרד. לא תלוי ב-batch size. ברירת המחדל ב-Transformers.</p>
<p><b>Group Normalization (GN)</b> - מנרמל קבוצות ערוצים. פתרון ל-batch קטן (batch=2 בdetection עם תמונות גדולות).</p>
<p><b>Dropout</b> - מבטל באופן אקראי נוירונים בעת אימון (rate טיפוסי 0.2-0.5). מונע co-adaptation בין נוירונים, ומאלץ למידה של פיצ'רים עמידים. בזמן inference הדרופאוט מבוטל והמשקלים מוכפלים ב-(1-rate). לא משתמשים ב-conv layers בדרך כלל (רק FC).</p>
<p><b>Weight Decay (L2 regularization)</b> - מוסיף λ·‖w‖² לפונקציית ה-loss. מעניש משקלים גדולים, מעודד פתרונות פשוטים. ערך טיפוסי: 1e-4 עד 5e-4. ב-AdamW מופרד מהopt step (בניגוד ל-Adam רגיל).</p>
<p><b>L1 Regularization (Lasso)</b> - λ·‖w‖₁. מעודד sparsity (משקלים שהם 0 ממש). פחות נפוץ ב-deep learning.</p>
<p><b>Early Stopping</b> - עצירת אימון כש-validation loss מפסיק לרדת. patience: מספר epochs לחכות לפני עצירה.</p>
<p><b>Data Augmentation</b> - יוצר תמונות חדשות מהקיימות: flip, rotate, crop, color jitter. מעלה גיוון ללא עלות איסוף. ייעודי ל-CV: Mosaic (4 תמונות לאחת, YOLOv4+), MixUp (שתי תמונות עם weighted sum), CutMix, Copy-Paste (חיתוך ודבק אובייקטים).</p>
</div>

<div class="intro-section">
<h3>אימון - Backprop, Gradient Descent, Optimizers</h3>
<div class="intro-figure">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 180" style="max-width:100%;height:auto">
  <text x="200" y="15" text-anchor="middle" font-size="12" fill="#111" font-weight="600">בלוק Residual של ResNet</text>
  <!-- Input x -->
  <text x="30" y="90" text-anchor="middle" font-size="12" fill="#111" font-weight="700">x</text>
  <path d="M 40 90 L 80 90" stroke="#111" stroke-width="1.5" marker-end="url(#ar5)"/>
  <defs><marker id="ar5" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
    <path d="M0,0 L6,3 L0,6 Z" fill="#111"/>
  </marker></defs>
  <!-- Main path: conv -> relu -> conv -->
  <rect x="85" y="75" width="70" height="30" fill="#DBEAFE" stroke="#2563EB"/>
  <text x="120" y="95" text-anchor="middle" font-size="10" fill="#1E40AF">Conv 3×3</text>
  <path d="M 160 90 L 180 90" stroke="#111" stroke-width="1.5" marker-end="url(#ar5)"/>
  <rect x="185" y="75" width="55" height="30" fill="#FEF3C7" stroke="#F59E0B"/>
  <text x="212" y="95" text-anchor="middle" font-size="10" fill="#92400E">ReLU</text>
  <path d="M 245 90 L 265 90" stroke="#111" stroke-width="1.5" marker-end="url(#ar5)"/>
  <rect x="270" y="75" width="70" height="30" fill="#DBEAFE" stroke="#2563EB"/>
  <text x="305" y="95" text-anchor="middle" font-size="10" fill="#1E40AF">Conv 3×3</text>
  <!-- F(x) label -->
  <text x="200" y="65" text-anchor="middle" font-size="10" fill="#6B7280" font-style="italic">F(x)</text>
  <!-- Skip connection -->
  <path d="M 60 90 Q 60 40 200 40 Q 340 40 345 80" fill="none" stroke="#16A34A" stroke-width="2.5" marker-end="url(#ar5green)"/>
  <defs><marker id="ar5green" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
    <path d="M0,0 L6,3 L0,6 Z" fill="#16A34A"/>
  </marker></defs>
  <text x="200" y="30" text-anchor="middle" font-size="11" fill="#16A34A" font-weight="600">skip connection: x</text>
  <!-- Add -->
  <circle cx="357" cy="90" r="14" fill="#FFF" stroke="#111" stroke-width="2"/>
  <text x="357" y="94" text-anchor="middle" font-size="14" fill="#111" font-weight="700">+</text>
  <!-- Output -->
  <path d="M 370 90 L 390 90" stroke="#111" stroke-width="1.5" marker-end="url(#ar5)"/>
  <text x="400" y="93" font-size="10" fill="#111" text-anchor="end" font-weight="600">F(x) + x</text>
  <!-- Caption -->
  <text x="200" y="140" text-anchor="middle" font-size="10" fill="#111">הקלט 'מדלג' על הבלוק ומתחבר לפלט</text>
  <text x="200" y="158" text-anchor="middle" font-size="10" fill="#111">הגרדיאנט יכול לעבור ישירות אחורה ולהישמר</text>
  <text x="200" y="174" text-anchor="middle" font-size="9" fill="#6B7280">פתר את בעיית ה-vanishing gradient בשנת 2015</text>
</svg>
<div class="fig-caption">בלוק Residual של ResNet: הפתרון ל-vanishing gradient ברשתות עמוקות.</div>
</div>
<p><b>Backpropagation</b> - אלגוריתם לחישוב גרדיאנטים של loss ביחס לכל משקל ברשת, באמצעות chain rule. עובר forward pass לחישוב הloss, אחר כך backward pass שמעביר את הגרדיאנט מהשכבה האחרונה לראשונה. הלב של אימון רשתות נוירונים.</p>
<p><b>Gradient Descent (GD)</b> - עדכון המשקלים בכיוון הפוך לגרדיאנט: <code dir="ltr">w ← w − η·∇L</code>. η = learning rate.</p>
<p><b>Batch GD</b> - משתמש בכל dataset לחישוב גרדיאנט אחד. מדויק אבל איטי וצורך זיכרון.</p>
<p><b>Stochastic GD (SGD)</b> - משתמש בדגימה אחת לגרדיאנט. רועש אבל מהיר.</p>
<p><b>Mini-batch GD</b> - משתמש בסאב-batch (בד"כ 32-256). הפשרה הסטנדרטית. השימוש הנפוץ של "SGD" בפועל.</p>
<p><b>Momentum</b> - מוסיף אינרציה לעדכונים: <code dir="ltr">v = β·v + ∇L; w ← w − η·v</code>. β≈0.9. מאיץ התכנסות, מוריד oscillations.</p>
<p><b>Nesterov Momentum</b> - מחשב את הגרדיאנט בנקודת "lookahead" (w − β·v). מעט יותר מדויק.</p>

<p><b>Adam</b> - משלב momentum (ממוצע רץ של גרדיאנט) עם RMSProp (ממוצע רץ של גרדיאנט²). לכל פרמטר learning rate מותאם. מתכנס מהר עם tuning מינימלי. חולשה: גנרליזציה לפעמים פחות טובה מ-SGD+momentum בdetection.</p>
<p><b>AdamW</b> - Adam עם decoupled weight decay. ה-L2 מוחל ישירות על w במקום דרך ה-gradient step. גנרליזציה טובה יותר, ברירת המחדל ב-Transformers ורבים ב-CV.</p>
<p><b>RMSProp</b> - מנרמל גרדיאנטים לפי ממוצע רץ של גודלם. טוב ל-RNN.</p>
<p><b>Learning Rate Schedulers</b>:
<ul>
<li><b>Step Decay</b>: מחלק lr בגורם (בד"כ 10) כל N epochs. פשוט אך נוקשה.</li>
<li><b>Exponential Decay</b>: lr(t) = lr₀ · γᵗ. חלק אבל מהיר מדי בהתחלה.</li>
<li><b>Cosine Annealing</b>: lr(t) = lr₀/2 · (1 + cos(π·t/T)). חלק, אמיתי למודלים מודרניים (YOLO, ViT).</li>
<li><b>Warm Restarts</b> (SGDR): cosine annealing שמתחיל מחדש מ-lr₀ כל T epochs. מאפשר "התעוררות" של המודל.</li>
<li><b>Warmup</b>: lr עולה מערך נמוך מאוד ל-lr₀ במשך 5-10% מהאימון. מייצב בהתחלה.</li>
</ul></p>
<p><b>Weight Initialization</b>:
<ul>
<li><b>Xavier/Glorot</b> (2010): Var(w) = 2/(n_in + n_out). מתאים ל-Sigmoid/Tanh.</li>
<li><b>Kaiming/He</b> (2015): Var(w) = 2/n_in. מתאים ל-ReLU (שיש לה 0 בחצי מהטווח).</li>
</ul></p>
<p><b>Vanishing Gradient</b> - ברשתות עמוקות, הגרדיאנט מוכפל שוב ושוב עד שהוא קרוב ל-0. התוצאה: שכבות מוקדמות לא מתעדכנות. פתרונות: ReLU (נגזרת 1), BN (שומר על גדלים), skip connections (ResNet), LSTM gates ל-RNN.</p>
<p><b>Exploding Gradient</b> - ההיפך: גרדיאנט גדל אקספוננציאלית, משקלים קופצים ל-nan. פתרון: <b>Gradient Clipping</b> (חותך גרדיאנט לנורמה מקסימלית, בד"כ 1.0 או 5.0).</p>
<p><b>ResNet Skip Connections (2015)</b> - F(x) + x. הקלט "מדלג" על הבלוק ומתחבר לפלט. הגרדיאנט יכול לעבור ישירות אחורה דרך ה-skip, ובכך נשמר. אפשר לאמן רשתות עם 150+ שכבות.</p>
<p><b>Mixed Precision Training (AMP)</b> - שימוש ב-FP16 לחישובים עיקריים ו-FP32 ל-master weights ו-gradient accumulation. חוסך זיכרון, מאיץ פי 1.5-3 על GPU Tensor Cores. נדרש <i>loss scaling</i> למניעת underflow של גרדיאנטים קטנים.</p>
<p><b>Gradient Accumulation</b> - מצטבר גרדיאנטים של כמה mini-batches לפני עדכון משקלים. מדמה batch גדול בזיכרון מוגבל: accumulate_steps=4 על batch=8 = effective batch=32.</p>
</div>

<div class="intro-section">
<h3>פונקציות Loss</h3>
<p><b>Cross Entropy (CE)</b> - למשימות classification. <code dir="ltr">CE = −Σ y_true · log(y_pred)</code>. בשילוב עם Softmax, גרדיאנט פשוט: y_pred − y_true.</p>
<p><b>Binary Cross Entropy (BCE)</b> - למשימות classification בינארי או multi-label. <code dir="ltr">BCE = −(y·log(p) + (1−y)·log(1−p))</code>.</p>
<p><b>Focal Loss (2017, RetinaNet)</b> - CE עם משקל שמוריד את contribution של דגימות קלות: <code dir="ltr">FL = −(1−p)^γ · log(p)</code>. γ=2 בדרך כלל. פתרון ל-class imbalance קיצוני (רקע vs אובייקט בdetection).</p>
<p><b>MSE (Mean Squared Error)</b> - למשימות regression: <code dir="ltr">MSE = (1/N)·Σ(y − ŷ)²</code>. רגיש ל-outliers.</p>
<p><b>MAE (Mean Absolute Error)</b> - <code dir="ltr">MAE = (1/N)·Σ|y − ŷ|</code>. עמיד יותר ל-outliers, אבל לא דיפרנציאבילי ב-0.</p>
<p><b>Huber Loss</b> - משלב את שניהם: MSE ליד 0, MAE רחוק. ל-regression עם outliers.</p>
<p><b>IoU Loss (Detection Box)</b> - <code dir="ltr">L = 1 − IoU(pred, gt)</code>. אינה דיפרנציאבילית כשהתיבות לא חופפות.</p>
<p><b>GIoU (Generalized IoU)</b> - מוסיף penalty על המרחק של התיבות: <code dir="ltr">GIoU = IoU − |C − A ∪ B| / |C|</code>, C = smallest enclosing box.</p>
<p><b>DIoU</b> - כולל את המרחק בין מרכזי התיבות.</p>
<p><b>CIoU (Complete IoU)</b> - מוסיף גם aspect ratio. Default ב-YOLOv5+ לbox regression.</p>
<p><b>Dice Loss</b> - למשימות segmentation: <code dir="ltr">Dice = 2·|A ∩ B| / (|A| + |B|)</code>. טוב ל-class imbalance ב-segmentation.</p>
<p><b>Tversky Loss</b> - הכללה של Dice עם משקלים שונים ל-FP ו-FN.</p>
<p><b>Contrastive Loss</b> - למשימות metric learning: מקרב זוגות חיוביים, מרחיק זוגות שליליים.</p>
<p><b>Triplet Loss (FaceNet)</b> - <code dir="ltr">L = max(0, d(a,p) − d(a,n) + margin)</code>. a=anchor, p=positive, n=negative. לומד embedding space שבו אותו אדם קרוב, אנשים שונים רחוקים.</p>
<p><b>CTC Loss (Connectionist Temporal Classification)</b> - למשימות של רצף ללא alignment (OCR, speech). מאפשר פלט ברצף באורך משתנה מבלי לדעת מראש איפה בתמונה כל תו.</p>
</div>

<div class="intro-section">
<h3>מדדי Classification - Confusion Matrix ועקומות</h3>
<div class="intro-figure-row">
<div class="intro-figure">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 280 200" style="max-width:100%;height:auto">
  <text x="140" y="15" text-anchor="middle" font-size="12" fill="#111" font-weight="600">Confusion Matrix</text>
  <text x="140" y="32" text-anchor="middle" font-size="10" fill="#6B7280">חזוי (Predicted)</text>
  <text x="25" y="110" text-anchor="middle" font-size="10" fill="#6B7280" transform="rotate(-90 25 110)">אמת (Actual)</text>
  <!-- Header row -->
  <text x="110" y="50" text-anchor="middle" font-size="11" fill="#111" font-weight="600">חיובי</text>
  <text x="200" y="50" text-anchor="middle" font-size="11" fill="#111" font-weight="600">שלילי</text>
  <!-- Row labels -->
  <text x="55" y="85" text-anchor="middle" font-size="11" fill="#111" font-weight="600">חיובי</text>
  <text x="55" y="145" text-anchor="middle" font-size="11" fill="#111" font-weight="600">שלילי</text>
  <!-- Cells -->
  <rect x="70" y="60" width="80" height="55" fill="#DCFCE7" stroke="#16A34A" stroke-width="1.5"/>
  <text x="110" y="85" text-anchor="middle" font-size="14" fill="#166534" font-weight="700">TP</text>
  <text x="110" y="100" text-anchor="middle" font-size="9" fill="#166534">True Positive</text>

  <rect x="160" y="60" width="80" height="55" fill="#FEE2E2" stroke="#DC2626" stroke-width="1.5"/>
  <text x="200" y="85" text-anchor="middle" font-size="14" fill="#991B1B" font-weight="700">FN</text>
  <text x="200" y="100" text-anchor="middle" font-size="9" fill="#991B1B">False Negative</text>

  <rect x="70" y="120" width="80" height="55" fill="#FEE2E2" stroke="#DC2626" stroke-width="1.5"/>
  <text x="110" y="145" text-anchor="middle" font-size="14" fill="#991B1B" font-weight="700">FP</text>
  <text x="110" y="160" text-anchor="middle" font-size="9" fill="#991B1B">False Positive</text>

  <rect x="160" y="120" width="80" height="55" fill="#DCFCE7" stroke="#16A34A" stroke-width="1.5"/>
  <text x="200" y="145" text-anchor="middle" font-size="14" fill="#166534" font-weight="700">TN</text>
  <text x="200" y="160" text-anchor="middle" font-size="9" fill="#166534">True Negative</text>
</svg>
<div class="fig-caption">מטריצת הבלבול: ארבעת התוצאות האפשריות של מסווג בינארי.</div>
</div>
<div class="intro-figure">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 280 200" style="max-width:100%;height:auto">
  <text x="140" y="15" text-anchor="middle" font-size="12" fill="#111" font-weight="600">עקומת ROC</text>
  <rect x="50" y="30" width="200" height="140" fill="#FAFAFA" stroke="#9CA3AF"/>
  <!-- Diagonal -->
  <line x1="50" y1="170" x2="250" y2="30" stroke="#9CA3AF" stroke-dasharray="3,3" stroke-width="1"/>
  <text x="230" y="75" font-size="9" fill="#6B7280">אקראי</text>
  <!-- Perfect corner -->
  <circle cx="50" cy="30" r="3" fill="#16A34A"/>
  <text x="60" y="38" font-size="9" fill="#16A34A">מושלם</text>
  <!-- Good curve -->
  <path d="M 50,170 Q 80,80 120,50 T 250,30" fill="none" stroke="#16A34A" stroke-width="2"/>
  <text x="155" y="85" font-size="10" fill="#16A34A" font-weight="600">AUC גבוה</text>
  <!-- Bad curve -->
  <path d="M 50,170 Q 130,150 180,100 T 250,30" fill="none" stroke="#DC2626" stroke-width="2"/>
  <text x="155" y="140" font-size="10" fill="#DC2626" font-weight="600">AUC נמוך</text>
  <!-- Axes -->
  <text x="150" y="190" text-anchor="middle" font-size="10" fill="#111">FPR (Specificity'=1 -)</text>
  <text x="25" y="100" text-anchor="middle" font-size="10" fill="#111" transform="rotate(-90 25 100)">TPR (Recall)</text>
</svg>
<div class="fig-caption">ROC: ככל שהעקומה קרובה יותר לפינה שמאל-עליון, AUC גבוה יותר (מסווג טוב יותר).</div>
</div>
</div>
<p><b>Confusion Matrix</b> - טבלת 2×2 (לבינארי) או N×N (למולטיקלאס) שמציגה תחזיות מול אמת.</p>
<table class="intro-table">
<thead><tr><th></th><th>חזוי חיובי</th><th>חזוי שלילי</th></tr></thead>
<tbody>
<tr><td><b>אמת חיובית</b></td><td>TP (True Positive)</td><td>FN (False Negative)</td></tr>
<tr><td><b>אמת שלילית</b></td><td>FP (False Positive)</td><td>TN (True Negative)</td></tr>
</tbody>
</table>
<p><b>Precision</b> = TP / (TP + FP). "מכל מה שזוהה כחיובי, כמה באמת חיובי". גבוה = מעט false alarms.</p>
<p><b>Recall / Sensitivity / TPR</b> = TP / (TP + FN). "מכל החיוביים האמיתיים, כמה תפסנו". גבוה = מעט פספוסים.</p>
<p><b>Specificity / TNR</b> = TN / (TN + FP). "מכל השליליים האמיתיים, כמה זיהינו נכון". משמש ברפואה.</p>
<p><b>F1 Score</b> = 2·P·R / (P + R). Harmonic mean של Precision ו-Recall. קרוב יותר לנמוך משניהם.</p>
<p><b>Fβ</b> = (1+β²)·P·R / (β²·P + R). β=2 מעדיף Recall, β=0.5 מעדיף Precision.</p>
<p><b>Accuracy</b> = (TP + TN) / (TP + TN + FP + FN). מטעה ב-imbalanced data (90% accuracy חסר משמעות אם 90% מהמקרים שליליים).</p>
<p><b>Macro-F1</b> - מחשב F1 לכל class ואז ממוצע. משקל שווה לclasses נדירים. מומלץ ב-imbalanced.</p>
<p><b>Micro-F1</b> - מחשב TP/FP/FN על כל הדגימות ביחד. שוולה ל-accuracy במולטיקלאס עם single-label.</p>
<p><b>Weighted-F1</b> - macro עם משקלים פרופורציוניים לגודל ה-class.</p>
<p><b>ROC Curve</b> - Receiver Operating Characteristic. גרף של TPR (y) מול FPR (x) על כל ספי ההחלטה. AUC (Area Under Curve) = שטח מתחת - 1.0 מושלם, 0.5 אקראי.</p>
<p><b>PR Curve</b> - Precision-Recall curve. גרף של Precision (y) מול Recall (x). עדיף ROC ב-imbalanced data.</p>
<p><b>Base Rate Fallacy</b> - מבחן עם Specificity 95% על אוכלוסייה עם 1% נגועים יכול לתת Precision של רק 17%. הסיבה: TN גדול מאוד, FP גם גדול בפועל. דורש ניתוח precision תמיד, לא רק specificity.</p>
</div>

<div class="intro-section">
<h3>מדדי Detection - IoU ו-mAP</h3>
<div class="intro-figure-row">
<div class="intro-figure">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 280 200" style="max-width:100%;height:auto">
  <text x="140" y="15" text-anchor="middle" font-size="12" fill="#111" font-weight="600">IoU - יחס חפיפה לאיחוד</text>
  <rect x="20" y="30" width="240" height="140" fill="#FAFAFA" stroke="#9CA3AF"/>
  <!-- Ground truth box (green) -->
  <rect x="50" y="55" width="110" height="95" fill="rgba(22,163,74,0.20)" stroke="#16A34A" stroke-width="2.5"/>
  <text x="50" y="50" font-size="10" fill="#166534" font-weight="600">אמת (GT)</text>
  <!-- Predicted box (blue) -->
  <rect x="95" y="80" width="130" height="75" fill="rgba(37,99,235,0.20)" stroke="#2563EB" stroke-width="2.5"/>
  <text x="225" y="50" font-size="10" fill="#2563EB" font-weight="600" text-anchor="end">חיזוי</text>
  <!-- Intersection -->
  <rect x="95" y="80" width="65" height="70" fill="rgba(234,88,12,0.40)" stroke="#EA580C" stroke-width="1.5"/>
  <text x="127" y="120" text-anchor="middle" font-size="9" fill="#9A3412" font-weight="600">חפיפה</text>
  <!-- Formula -->
  <text x="140" y="190" text-anchor="middle" font-size="10" fill="#111">IoU = שטח חפיפה / שטח איחוד</text>
</svg>
<div class="fig-caption">IoU: שטח הכתום (חפיפה) חלקי סכום השטחים הירוק+כחול פחות הכתום.</div>
</div>
<div class="intro-figure">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 280 200" style="max-width:100%;height:auto">
  <text x="140" y="15" text-anchor="middle" font-size="12" fill="#111" font-weight="600">NMS - לפני ואחרי</text>
  <!-- Before -->
  <text x="75" y="35" text-anchor="middle" font-size="10" fill="#6B7280">לפני NMS</text>
  <rect x="25" y="40" width="100" height="100" fill="#FFF" stroke="#9CA3AF"/>
  <rect x="35" y="55" width="70" height="55" fill="none" stroke="#DC2626" stroke-width="2"/>
  <rect x="45" y="60" width="70" height="55" fill="none" stroke="#DC2626" stroke-width="2"/>
  <rect x="40" y="65" width="70" height="55" fill="none" stroke="#DC2626" stroke-width="2"/>
  <text x="75" y="155" text-anchor="middle" font-size="9" fill="#991B1B">3 תיבות חופפות</text>
  <!-- Arrow -->
  <path d="M 130 90 L 160 90" stroke="#111" stroke-width="1.5" marker-end="url(#ar2)"/>
  <defs><marker id="ar2" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
    <path d="M0,0 L6,3 L0,6 Z" fill="#111"/>
  </marker></defs>
  <!-- After -->
  <text x="215" y="35" text-anchor="middle" font-size="10" fill="#6B7280">אחרי NMS</text>
  <rect x="165" y="40" width="100" height="100" fill="#FFF" stroke="#9CA3AF"/>
  <rect x="180" y="60" width="70" height="55" fill="none" stroke="#16A34A" stroke-width="2.5"/>
  <text x="215" y="155" text-anchor="middle" font-size="9" fill="#166534">רק הבטוחה ביותר</text>
  <text x="140" y="185" text-anchor="middle" font-size="9" fill="#6B7280">ממיינים לפי ביטחון, מוחקים את החופפות עם IoU &gt; 0.5</text>
</svg>
<div class="fig-caption">NMS (Non-Maximum Suppression): מסיר חיזויים כפולים של אותו אובייקט.</div>
</div>
</div>
<p><b>IoU (Intersection over Union) / Jaccard Index</b> - <code dir="ltr">IoU = |A ∩ B| / |A ∪ B|</code>. מדד לקרבה בין תיבה חזויה לתיבת אמת. 0 = אין חפיפה, 1 = חפיפה מושלמת. סף מקובל: 0.5.</p>
<p><b>Ground Truth (GT)</b> - התיבה האמיתית, תויגה ידנית.</p>
<p><b>Prediction</b> - התיבה שהמודל חזה.</p>
<p><b>True Positive (TP) בdetection</b> - חיזוי עם IoU ≥ threshold מול GT, + class נכון.</p>
<p><b>False Positive (FP)</b> - חיזוי ללא GT מתאים, או עם IoU נמוך, או class שגוי.</p>
<p><b>False Negative (FN)</b> - GT שלא קיבל חיזוי תואם.</p>
<p><b>Average Precision (AP) - לclass אחד</b>:
<ol>
<li>ממיינים את כל החיזויים של ה-class לפי ציון ביטחון יורד.</li>
<li>עוברים על החיזויים לפי הסדר, בודקים אם TP או FP.</li>
<li>בכל נקודה מחשבים Precision ו-Recall מצטברים.</li>
<li>AP = השטח מתחת לעקומת ה-PR (11-point interpolation או all-points).</li>
</ol></p>
<p><b>mAP (mean Average Precision)</b> - ממוצע AP על כל ה-classes.</p>
<p><b>mAP@0.5</b> - AP בסף IoU יחיד של 0.5. קל יותר. benchmark של YOLO ו-PASCAL VOC.</p>
<p><b>mAP@[.5:.95]</b> - ממוצע AP על 10 ספי IoU (0.5, 0.55, 0.6, ..., 0.95). מחמיר יותר, מעדיף תיבות מדויקות. standard של COCO.</p>
<p><b>AP_small / AP_medium / AP_large</b> - COCO מחלק לפי area של GT: small < 32², medium 32²-96², large > 96². מזהה חולשות של המודל.</p>
<p><b>Non-Maximum Suppression (NMS)</b> - post-processing שבוחר תיבה אחת מתוך הרבה תיבות חופפות שהמודל מוציא לאותו אובייקט. אלגוריתם:
<ol>
<li>ממיינים חיזויים לפי ציון ביטחון.</li>
<li>בוחרים את החיזוי בעל הציון הגבוה ביותר (keep).</li>
<li>מוחקים את כל החיזויים עם IoU > threshold (בד"כ 0.5) מולו.</li>
<li>חוזרים על 2-3 עד שנגמרים חיזויים.</li>
</ol></p>
<p><b>Soft-NMS</b> - במקום למחוק, מקטין את הציון של תיבות חופפות פרופורציונית ל-IoU. מאפשר שמירה של תיבות קרובות לגיטימיות.</p>
<p><b>NMS-free (YOLOv10, YOLO26)</b> - שיטת אימון שמבטיחה שהמודל יוציא תיבה אחת לכל אובייקט כבר. מקבילה ל-Hungarian matching של DETR. חוסך latency של NMS ב-inference.</p>
</div>

<div class="intro-section">
<h3>ארכיטקטורות ל-Object Detection</h3>
<div class="intro-figure">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 180" style="max-width:100%;height:auto">
  <text x="270" y="15" text-anchor="middle" font-size="12" fill="#111" font-weight="600">Backbone → Neck → Head</text>
  <!-- Image -->
  <rect x="15" y="50" width="75" height="75" fill="#DBEAFE" stroke="#2563EB" stroke-width="1.5"/>
  <text x="52" y="93" text-anchor="middle" font-size="11" fill="#1E40AF" font-weight="600">תמונה</text>
  <text x="52" y="140" text-anchor="middle" font-size="9" fill="#6B7280">640×640</text>
  <!-- Arrow -->
  <path d="M 95 87 L 125 87" stroke="#111" stroke-width="1.5" marker-end="url(#ar3)"/>
  <defs><marker id="ar3" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
    <path d="M0,0 L6,3 L0,6 Z" fill="#111"/>
  </marker></defs>
  <!-- Backbone -->
  <rect x="130" y="40" width="120" height="100" fill="#FEF3C7" stroke="#F59E0B" stroke-width="2"/>
  <text x="190" y="75" text-anchor="middle" font-size="12" fill="#92400E" font-weight="700">Backbone</text>
  <text x="190" y="93" text-anchor="middle" font-size="10" fill="#92400E">CSPDarknet</text>
  <text x="190" y="108" text-anchor="middle" font-size="10" fill="#92400E">/ ResNet</text>
  <text x="190" y="125" text-anchor="middle" font-size="9" fill="#6B7280">שולף פיצ'רים</text>
  <!-- Arrow -->
  <path d="M 255 87 L 285 87" stroke="#111" stroke-width="1.5" marker-end="url(#ar3)"/>
  <!-- Neck -->
  <rect x="290" y="40" width="120" height="100" fill="#DCFCE7" stroke="#16A34A" stroke-width="2"/>
  <text x="350" y="75" text-anchor="middle" font-size="12" fill="#166534" font-weight="700">Neck</text>
  <text x="350" y="93" text-anchor="middle" font-size="10" fill="#166534">FPN + PAN</text>
  <text x="350" y="108" text-anchor="middle" font-size="10" fill="#166534">BiFPN</text>
  <text x="350" y="125" text-anchor="middle" font-size="9" fill="#6B7280">מאחד רמות</text>
  <!-- Arrow -->
  <path d="M 415 87 L 445 87" stroke="#111" stroke-width="1.5" marker-end="url(#ar3)"/>
  <!-- Head -->
  <rect x="450" y="40" width="85" height="100" fill="#FEE2E2" stroke="#DC2626" stroke-width="2"/>
  <text x="492" y="75" text-anchor="middle" font-size="12" fill="#991B1B" font-weight="700">Head</text>
  <text x="492" y="93" text-anchor="middle" font-size="10" fill="#991B1B">class + box</text>
  <text x="492" y="108" text-anchor="middle" font-size="10" fill="#991B1B">(+ mask/pose)</text>
  <text x="492" y="125" text-anchor="middle" font-size="9" fill="#6B7280">מוציא פלט</text>
  <!-- Bottom labels -->
  <text x="190" y="160" text-anchor="middle" font-size="9" fill="#6B7280">שכבות עמוקות (P3, P4, P5)</text>
  <text x="350" y="160" text-anchor="middle" font-size="9" fill="#6B7280">ממזג בין סמנטיקה ומרחב</text>
  <text x="492" y="160" text-anchor="middle" font-size="9" fill="#6B7280">per-scale</text>
</svg>
<div class="fig-caption">מבנה כללי של מזהה עצמים: Backbone שולף פיצ'רים, Neck ממזג, Head מחזה.</div>
</div>
<p><b>Two-stage detectors (R-CNN family)</b>:
<ul>
<li><b>R-CNN (2014)</b>: Selective Search מוציא ~2000 region proposals, CNN מריץ על כל אחת. איטי (40 שניות לתמונה).</li>
<li><b>Fast R-CNN (2015)</b>: CNN פעם אחת על כל התמונה, RoI Pooling מוציא פיצ'רים לכל proposal. פי 200 מהיר.</li>
<li><b>Faster R-CNN (2015)</b>: Region Proposal Network (RPN) מחליף את Selective Search. אימון end-to-end.</li>
<li><b>Mask R-CNN (2017)</b>: Faster R-CNN + ענף נוסף שמפיק מסכת סגמנטציה לכל אובייקט.</li>
</ul></p>
<p><b>One-stage detectors</b> (YOLO, SSD, RetinaNet): מזהים וממיינים בpass יחיד. מהירים יותר, היסטורית פחות מדויקים. YOLO מודרני (v8+) מתחרה ב-Faster R-CNN בדיוק.</p>
<p><b>Anchor-based</b> - המודל חוזה offsets מ-anchors קבועים (aspects מוגדרים מראש). דורש tuning של anchors לכל dataset.</p>
<p><b>Anchor-free</b> - חוזה ישירות קואורדינטות של תיבה מכל נקודה בgrid. פשוט יותר, מאז YOLOv8, FCOS.</p>
<p><b>Grid-based</b> - חלוקת התמונה ל-S×S תאים. כל תא אחראי לזהות אובייקט שמרכזו בו (רעיון של YOLO משנת 2016).</p>
<p><b>DETR (Detection Transformer, 2020)</b> - שימוש ב-transformer encoder-decoder עם object queries. NMS-free, אבל אימון איטי. RT-DETR משפר למהירות real-time.</p>
<p><b>Backbone / Neck / Head</b>:
<ul>
<li><b>Backbone</b>: CNN שמוציא פיצ'רים מהתמונה (ResNet, CSPDarknet, EfficientNet).</li>
<li><b>Neck</b>: משלב פיצ'רים מרמות שונות של ה-backbone (FPN, PAN, BiFPN).</li>
<li><b>Head</b>: חוזה את התוצאה הסופית (תיבות + classes).</li>
</ul></p>
<p><b>FPN (Feature Pyramid Network, 2017)</b> - top-down pathway: פיצ'רים סמנטיים (משכבות עמוקות) נמזגים עם פיצ'רים מרחביים (שכבות רדודות). מאפשר זיהוי אובייקטים בגדלים שונים.</p>
<p><b>PAN (Path Aggregation Network, 2018)</b> - מוסיף bottom-up pathway ל-FPN. פיצ'רים לוקליים חוזרים למעלה. שיפור של ~2-3 mAP.</p>
<p><b>BiFPN (EfficientDet, 2019)</b> - FPN דו-כיווני עם learnable weights לכל input.</p>
<p><b>SPPF (Spatial Pyramid Pooling - Fast)</b> - משלב pool בגדלים שונים. מוסיף RF רחב בעלות חישובית נמוכה.</p>
</div>

<div class="intro-section">
<h3>YOLO - משפחה מלאה</h3>
<table class="intro-table">
<thead><tr><th>גרסה</th><th>שנה</th><th>Backbone</th><th>Anchor</th><th>NMS</th><th>חידוש עיקרי</th></tr></thead>
<tbody>
<tr><td>v1 (Redmon)</td><td>2016</td><td>GoogLeNet-like</td><td>לא</td><td>כן</td><td>Single-stage detection, grid 7×7</td></tr>
<tr><td>v2 / YOLO9000</td><td>2017</td><td>Darknet-19</td><td>כן (K-means)</td><td>כן</td><td>Anchors, batchnorm, dimension clustering</td></tr>
<tr><td>v3</td><td>2018</td><td>Darknet-53</td><td>כן</td><td>כן</td><td>Multi-scale (3 heads), residual connections</td></tr>
<tr><td>v4</td><td>2020</td><td>CSPDarknet-53</td><td>כן</td><td>כן</td><td>Bag of Freebies/Specials, Mosaic</td></tr>
<tr><td>v5 (Ultralytics)</td><td>2020</td><td>CSPDarknet</td><td>כן (AutoAnchor)</td><td>כן</td><td>PyTorch-native, PANet, 5 sizes (n/s/m/l/x)</td></tr>
<tr><td>v6 (Meituan)</td><td>2022</td><td>EfficientRep</td><td>לא</td><td>כן</td><td>Industrial-optimized, anchor-free</td></tr>
<tr><td>v7 (WongKinYiu)</td><td>2022</td><td>ELAN</td><td>כן</td><td>כן</td><td>Trainable bag-of-freebies</td></tr>
<tr><td>v8 (Ultralytics)</td><td>2023</td><td>CSPDarknet + C2f</td><td>לא</td><td>כן</td><td>Anchor-free, DFL loss, unified det/seg/pose/cls</td></tr>
<tr><td>v9</td><td>2024</td><td>GELAN</td><td>לא</td><td>כן</td><td>Programmable Gradient Info (PGI)</td></tr>
<tr><td>v10 (Tsinghua)</td><td>2024</td><td>CSPNet v10</td><td>לא</td><td><b>NMS-free</b></td><td>Consistent Dual Assignment (one-to-one + one-to-many)</td></tr>
<tr><td>v11 (Ultralytics)</td><td>2024</td><td>C3k2 blocks</td><td>לא</td><td>אופציונלי</td><td>Enhanced SPPF, smaller+faster+better</td></tr>
<tr><td>v12 (Ultralytics)</td><td>2025</td><td>Attention-hybrid</td><td>לא</td><td>אופציונלי</td><td>Attention in backbone, SOTA accuracy</td></tr>
<tr><td>v26</td><td>2026</td><td>Transformer-hybrid</td><td>לא</td><td><b>NMS-free default</b></td><td>End-to-end, one-to-one head default</td></tr>
</tbody>
</table>
<p><b>C2f block (v8)</b> - "Cross Stage Partial 2 features". פיצול ומיזוג של feature maps עם 2 ענפי 3×3 conv. יעיל יותר מ-C3 של v5.</p>
<p><b>C3k2 block (v11)</b> - שיפור של C2f עם kernel size שניתן לקונפיגורציה, מקטין פרמטרים.</p>
<p><b>DFL (Distribution Focal Loss)</b> - במקום לחזות ערך יחיד של קואורדינטה, חוזים התפלגות על רגרסיה דיסקרטית. ביטוי ודאות טוב יותר.</p>
<p><b>Assignment - one-to-one מול one-to-many</b>: כיצד לקבוע איזה prediction אחראי לאיזה GT. one-to-many (anchor-based רגיל) מוציא כמה תיבות לאותו GT → דורש NMS. one-to-one (DETR, YOLOv10) מוציא אחת → NMS-free.</p>
</div>

<div class="intro-section">
<h3>ארכיטקטורות CNN היסטוריות</h3>
<p><b>LeNet-5 (1998, LeCun)</b> - CNN ראשון. MNIST. 5 שכבות.</p>
<p><b>AlexNet (2012, Krizhevsky)</b> - ניצח ImageNet בהפרש של 10%. 8 שכבות, ReLU, Dropout, GPU. הולדת עידן ה-deep learning.</p>
<p><b>VGG-16/19 (2014, Simonyan)</b> - פשטות קיצונית: רק שכבות של 3×3 conv ו-2×2 max pool. 138M פרמטרים. אלגנטי אך כבד.</p>
<p><b>GoogLeNet / Inception (2014)</b> - Inception module: כמה kernels במקביל (1×1, 3×3, 5×5) ואיחוד. הרבה פחות פרמטרים מ-VGG.</p>
<p><b>ResNet (2015, He)</b> - Residual blocks: F(x) + x. אפשר רשתות של 152 שכבות. פתר vanishing gradient. נקודת מפנה.</p>
<p><b>DenseNet (2016)</b> - כל שכבה מחוברת לכל השכבות הקודמות. Dense connections.</p>
<p><b>MobileNet (2017)</b> - Depthwise separable convolutions. מיועד למובייל.</p>
<p><b>EfficientNet (2019)</b> - שיטת compound scaling: מרחיב רוחב (channels), עומק (layers) ורזולוציה יחד בפרופורציה אופטימלית.</p>
<p><b>Vision Transformer (ViT, 2020)</b> - מחלק תמונה לפאצ'ים של 16×16, מזין לtransformer רגיל. דורש הרבה data (300M+). Swin Transformer מחליף את ה-global attention בlocal עם shifted windows.</p>
</div>

<div class="intro-section">
<h3>Segmentation</h3>
<p><b>Semantic Segmentation</b> - label לכל פיקסל, ללא הפרדה בין אובייקטים באותו class (כל האנשים = class "person").</p>
<p><b>Instance Segmentation</b> - מפריד גם בין אובייקטים באותו class (אדם #1, אדם #2, וכו').</p>
<p><b>Panoptic Segmentation</b> - משלב semantic (stuff: שמיים, דשא) + instance (things: אנשים, רכבים).</p>
<p><b>U-Net (2015)</b> - encoder-decoder עם skip connections בין שכבות מקבילות. פותח לתמונות רפואיות. הבסיס להרבה ארכיטקטורות segmentation.</p>
<p><b>Mask R-CNN (2017)</b> - Faster R-CNN + ענף שמפיק מסכה ברמת פיקסל לכל RoI. standard לinstance segmentation.</p>
<p><b>DeepLab v3+ (2018)</b> - Atrous Spatial Pyramid Pooling (ASPP). קטיפת RF רחב בלי downsampling.</p>
<p><b>SegFormer (2021, NVIDIA)</b> - Transformer-based semantic segmentation. hierarchical encoder, MLP decoder. מהיר ומדויק.</p>
<p><b>SAM (Segment Anything Model, 2023, Meta)</b> - foundation model ל-segmentation. מקבל prompts (point, box, text). מאומן על 1.1 מיליארד מסכות.</p>
</div>

<div class="intro-section">
<h3>Tracking</h3>
<div class="intro-figure">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 200" style="max-width:100%;height:auto">
  <text x="280" y="15" text-anchor="middle" font-size="12" fill="#111" font-weight="600">צינור Tracking-by-Detection</text>
  <!-- Detection -->
  <rect x="10" y="40" width="100" height="70" fill="#FEF3C7" stroke="#F59E0B" stroke-width="2"/>
  <text x="60" y="68" text-anchor="middle" font-size="11" fill="#92400E" font-weight="700">Detection</text>
  <text x="60" y="85" text-anchor="middle" font-size="9" fill="#92400E">YOLO/Faster R-CNN</text>
  <text x="60" y="99" text-anchor="middle" font-size="9" fill="#92400E">פריים → תיבות</text>
  <path d="M 115 75 L 145 75" stroke="#111" stroke-width="1.5" marker-end="url(#ar4)"/>
  <defs><marker id="ar4" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
    <path d="M0,0 L6,3 L0,6 Z" fill="#111"/>
  </marker></defs>
  <!-- Kalman predict -->
  <rect x="150" y="40" width="100" height="70" fill="#DBEAFE" stroke="#2563EB" stroke-width="2"/>
  <text x="200" y="68" text-anchor="middle" font-size="11" fill="#1E40AF" font-weight="700">Kalman Predict</text>
  <text x="200" y="85" text-anchor="middle" font-size="9" fill="#1E40AF">x̂ = F·x + B·u</text>
  <text x="200" y="99" text-anchor="middle" font-size="9" fill="#1E40AF">חיזוי מצב חדש</text>
  <path d="M 255 75 L 285 75" stroke="#111" stroke-width="1.5" marker-end="url(#ar4)"/>
  <!-- Hungarian -->
  <rect x="290" y="40" width="100" height="70" fill="#DCFCE7" stroke="#16A34A" stroke-width="2"/>
  <text x="340" y="68" text-anchor="middle" font-size="11" fill="#166534" font-weight="700">Hungarian</text>
  <text x="340" y="85" text-anchor="middle" font-size="9" fill="#166534">IoU / cosine sim</text>
  <text x="340" y="99" text-anchor="middle" font-size="9" fill="#166534">שיוך (matching)</text>
  <path d="M 395 75 L 425 75" stroke="#111" stroke-width="1.5" marker-end="url(#ar4)"/>
  <!-- Update -->
  <rect x="430" y="40" width="120" height="70" fill="#FEE2E2" stroke="#DC2626" stroke-width="2"/>
  <text x="490" y="68" text-anchor="middle" font-size="11" fill="#991B1B" font-weight="700">Update + Re-ID</text>
  <text x="490" y="85" text-anchor="middle" font-size="9" fill="#991B1B">OSNet embedding</text>
  <text x="490" y="99" text-anchor="middle" font-size="9" fill="#991B1B">לזיהוי חזרות</text>
  <!-- Loop arrow -->
  <path d="M 490 115 Q 490 150 200 150 Q 50 150 60 115" fill="none" stroke="#6B7280" stroke-width="1.5" stroke-dasharray="4,3" marker-end="url(#ar4)"/>
  <text x="280" y="170" text-anchor="middle" font-size="10" fill="#6B7280">פריים הבא: חוזרים על הצינור עם מצב מעודכן</text>
  <text x="280" y="192" text-anchor="middle" font-size="9" fill="#6B7280">מזהים חדשים יקבלו ID חדש; שכבר במעקב → עדכון קיים</text>
</svg>
<div class="fig-caption">SORT/DeepSORT/ByteTrack: Detection לכל פריים + Kalman+Hungarian ל-association.</div>
</div>
<p><b>Multi-Object Tracking (MOT)</b> - מעקב אחרי כמה אובייקטים בו-זמנית על פני פריימים. בעיות עיקריות: association (מי הוא מי בין פריימים), occlusion (הסתרה זמנית), new/exit tracks.</p>
<p><b>Tracking-by-Detection</b> - הפרדיגמה המקובלת: מזהה עצמאי לכל פריים, ואז tracker שמקשר detections עוקבות.</p>
<p><b>Kalman Filter</b> - מסנן סטטיסטי שמעריך מצב של system על פני זמן עם מדידות רועשות. שני שלבים בכל פריים:
<ol>
<li><b>Predict</b>: <code dir="ltr">x̂ = F·x + B·u</code> - מצב חזוי לפי מודל תנועה (בד"כ constant velocity).</li>
<li><b>Update</b>: משלב את המצב החזוי עם המדידה החדשה, משוקל לפי ודאות.</li>
</ol>
המצב: [x, y, w, h, vx, vy, vw, vh]. משמש ב-SORT, DeepSORT, ByteTrack.</p>
<p><b>Hungarian Algorithm</b> - אלגוריתם לפתרון assignment problem: איך לשייך N detections ל-M tracks במינימום עלות (מקסימום IoU). O(n³).</p>
<p><b>SORT (Simple Online Realtime Tracking, 2016)</b> - Kalman + Hungarian. מהיר מאוד, אבל נופל על occlusions ארוכות.</p>
<p><b>DeepSORT (2017)</b> - SORT + CNN embedding (ReID feature) + cosine distance ל-association. עמיד יותר, איטי יותר.</p>
<p><b>ByteTrack (2022)</b> - משתמש גם בdetections בביטחון נמוך לשמירת tracks קיימים (לא לפתיחת חדשים). שיפור משמעותי ב-MOTA עם overhead מזערי.</p>
<p><b>BoT-SORT (2022)</b> - ByteTrack + Camera Motion Compensation + משופר ReID. SOTA ברוב הbenchmarks.</p>
<p><b>Re-identification (Re-ID)</b> - זיהוי אותו object אחרי שיצא והופיע שוב. מבוסס embedding vectors. <b>OSNet</b> (Omni-Scale Network) הוא מודל פופולרי עם 256D-512D embeddings, מאומן על dataset כמו Market-1501, MSMT17.</p>
<p><b>מדדי Tracking</b>:
<ul>
<li><b>MOTA</b> = 1 − (FN + FP + IDSW) / GT. הוותיק, שולט ב-FN.</li>
<li><b>MOTP</b> = Mean IoU של המטצ'ים. מדד localization.</li>
<li><b>IDF1</b> = F1 של identity matching. מדד association.</li>
<li><b>HOTA</b> = √(DetA · AssA). מאזן detection ו-association. הסטנדרט המודרני (2020).</li>
<li><b>IDSW (ID Switches)</b> - מספר הפעמים שtrack החליף ID.</li>
</ul></p>
</div>

<div class="intro-section">
<h3>Pose Estimation</h3>
<div class="intro-figure">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 280 320" style="max-width:280px;height:auto">
  <text x="140" y="15" text-anchor="middle" font-size="12" fill="#111" font-weight="600">17 נקודות ציון של COCO</text>
  <!-- Skeleton connections (draw first so they appear behind dots) -->
  <g stroke="#2563EB" stroke-width="2" fill="none">
    <!-- Head to shoulders -->
    <line x1="140" y1="45" x2="115" y2="90"/>
    <line x1="140" y1="45" x2="165" y2="90"/>
    <!-- Shoulders across -->
    <line x1="115" y1="90" x2="165" y2="90"/>
    <!-- Left arm -->
    <line x1="115" y1="90" x2="95" y2="145"/>
    <line x1="95" y1="145" x2="85" y2="200"/>
    <!-- Right arm -->
    <line x1="165" y1="90" x2="185" y2="145"/>
    <line x1="185" y1="145" x2="195" y2="200"/>
    <!-- Torso to hips -->
    <line x1="115" y1="90" x2="120" y2="180"/>
    <line x1="165" y1="90" x2="160" y2="180"/>
    <line x1="120" y1="180" x2="160" y2="180"/>
    <!-- Left leg -->
    <line x1="120" y1="180" x2="115" y2="240"/>
    <line x1="115" y1="240" x2="110" y2="295"/>
    <!-- Right leg -->
    <line x1="160" y1="180" x2="165" y2="240"/>
    <line x1="165" y1="240" x2="170" y2="295"/>
  </g>
  <!-- Keypoints -->
  <g fill="#DC2626" stroke="#991B1B" stroke-width="1">
    <!-- Face -->
    <circle cx="140" cy="45" r="4"/> <text x="148" y="48" font-size="8" fill="#111">אף</text>
    <circle cx="133" cy="40" r="3"/>
    <circle cx="147" cy="40" r="3"/>
    <circle cx="127" cy="45" r="3"/>
    <circle cx="153" cy="45" r="3"/>
    <!-- Shoulders -->
    <circle cx="115" cy="90" r="4"/> <text x="80" y="85" font-size="8" fill="#111">כתף שמ'</text>
    <circle cx="165" cy="90" r="4"/> <text x="175" y="85" font-size="8" fill="#111">כתף ימ'</text>
    <!-- Elbows -->
    <circle cx="95" cy="145" r="4"/> <text x="60" y="150" font-size="8" fill="#111">מרפק שמ'</text>
    <circle cx="185" cy="145" r="4"/> <text x="195" y="150" font-size="8" fill="#111">מרפק ימ'</text>
    <!-- Wrists -->
    <circle cx="85" cy="200" r="4"/> <text x="50" y="205" font-size="8" fill="#111">שורש שמ'</text>
    <circle cx="195" cy="200" r="4"/> <text x="205" y="205" font-size="8" fill="#111">שורש ימ'</text>
    <!-- Hips -->
    <circle cx="120" cy="180" r="4"/> <text x="80" y="175" font-size="8" fill="#111">אגן שמ'</text>
    <circle cx="160" cy="180" r="4"/> <text x="170" y="175" font-size="8" fill="#111">אגן ימ'</text>
    <!-- Knees -->
    <circle cx="115" cy="240" r="4"/> <text x="80" y="245" font-size="8" fill="#111">ברך שמ'</text>
    <circle cx="165" cy="240" r="4"/> <text x="175" y="245" font-size="8" fill="#111">ברך ימ'</text>
    <!-- Ankles -->
    <circle cx="110" cy="295" r="4"/> <text x="75" y="300" font-size="8" fill="#111">קרסול שמ'</text>
    <circle cx="170" cy="295" r="4"/> <text x="180" y="300" font-size="8" fill="#111">קרסול ימ'</text>
  </g>
</svg>
<div class="fig-caption">17 נקודות ציון של COCO: פנים (5), כתפיים (2), מרפקים (2), שורשי כף יד (2), אגן (2), ברכיים (2), קרסוליים (2).</div>
</div>
<p><b>Pose Estimation</b> - זיהוי מפרקי גוף (keypoints). סטנדרט COCO: 17 keypoints (אף, 2 עיניים, 2 אוזניים, 2 כתפיים, 2 מרפקים, 2 שורשי כף יד, 2 אגנים, 2 ברכיים, 2 קרסוליים).</p>
<p><b>Top-down</b> - שלב 1: detection של תיבות אנשים. שלב 2: pose על כל תיבה בנפרד. יתרון: pose model רואה אדם בגודל מלא → מדויק. חיסרון: יקר (forward pass לכל אדם).</p>
<p><b>Bottom-up</b> - שלב 1: מוצא את כל הkeypoints בתמונה. שלב 2: קיבוץ לאנשים. יתרון: קצב תלוי ברזולוציה, לא במספר אנשים. חיסרון: פחות מדויק, בעיות קיבוץ.</p>
<p><b>OpenPose (2017)</b> - bottom-up. Part Affinity Fields (PAFs) מחברים keypoints לגוף.</p>
<p><b>HRNet (2019)</b> - שומר רזולוציה גבוהה לאורך כל הרשת. SOTA במשך שנים.</p>
<p><b>YOLOv8-pose / v11-pose</b> - top-down במסגרת YOLO. חוזה box + 17 keypoints ביחד. מהיר, אינטגרציה קלה.</p>
<p><b>Gesture Recognition</b> - זיהוי מחוות מעל keypoints. דוגמאות: hand_raised (שורש כף יד מעל כתף), wave (תנועה אופקית), both_hands_up (שתי ידיים מעל כתפיים). דורש גם temporal window (כמה פריימים).</p>
</div>

<div class="intro-section">
<h3>Face Detection, Recognition, ו-LPR</h3>
<p><b>Face Detection</b> - מציאת תיבות של פנים בתמונה.</p>
<ul>
<li><b>Viola-Jones (2001)</b>: Haar cascades. קלאסי, עדיין עובד על CPU.</li>
<li><b>MTCNN (2016)</b>: cascaded CNN (3 רשתות ברצף).</li>
<li><b>YuNet (2021, OpenCV)</b>: קל מאוד (~300KB ONNX), מהיר (~20ms ב-CPU), גם landmarks.</li>
<li><b>RetinaFace (2019)</b>: ResNet/MobileNet, מדויק יותר, כבד יותר (~100MB).</li>
<li><b>MediaPipe Face (Google)</b>: 6 landmarks, מהיר מאוד, מיועד למובייל.</li>
</ul>
<p><b>Face Recognition</b> - זיהוי מי האדם.</p>
<ul>
<li><b>FaceNet (2015, Google)</b>: CNN → 128D embedding, אומן עם Triplet Loss.</li>
<li><b>Triplet Loss</b>: מקרב embedding של אותו אדם, מרחיק של אחרים.</li>
<li><b>Siamese Network</b>: שתי רשתות עם משקלים משותפים, משוות embeddings.</li>
<li><b>ArcFace (2018)</b>: Additive Angular Margin - מפריד classes בטווח זוויתי.</li>
</ul>
<p><b>Face Alignment</b> - מורפולוגיה של פנים לתצורה סטנדרטית לפני recognition (עיניים באותו גובה).</p>
<p><b>License Plate Recognition (LPR)</b> - two-stage:
<ol>
<li><b>Detection</b>: YOLO ייעודי מזהה את מלבן הלוחית.</li>
<li><b>OCR</b>: crop של הלוחית → מודל שקורא את התווים (CRNN, fast-plate-ocr, PaddleOCR).</li>
</ol></p>
<p><b>CTC Loss ב-OCR</b> - מאפשר פלט של רצף תווים ללא alignment. חוזה רצף של characters (כולל blank), ואז collapsing מסיר repetitions ו-blanks. פתרון הסטנדרטי ל-OCR ו-speech.</p>
<p><b>Country grammar gates</b> - לוחית ישראלית בפורמט 12-345-67 (8 ספרות). קריאה עם אותיות נדחית דטרמיניסטית.</p>
</div>

<div class="intro-section">
<h3>CLIP, Vision Transformers, Embeddings</h3>
<p><b>CLIP (Contrastive Language-Image Pre-training, 2021, OpenAI)</b> - אומן על 400M זוגות תמונה-טקסט מהאינטרנט. שני encoders: אחד לתמונה (ViT או ResNet), אחד לטקסט. שניהם מייצרים embedding באותו מרחב 512D.</p>
<p><b>Contrastive Learning</b> - מטרה: embedding של תמונה קרוב לembedding של הטקסט שמתאר אותה, ורחוק מטקסטים אחרים. loss: InfoNCE.</p>
<p><b>Zero-shot Classification</b> - בלי אימון על classes חדשים: "a photo of a cat", "a photo of a dog", ... לוקחים את הembedding של הטקסט, משווים לembedding של התמונה, classifying לפי הקרוב ביותר.</p>
<p><b>שימושים של CLIP</b>:
<ul>
<li><b>Image retrieval</b>: "find images like this one" - משווים embeddings.</li>
<li><b>Text-to-image search</b>: "a building with red roof" → תמונות מתאימות.</li>
<li><b>Feature extraction</b>: CLIP embedding + classifier פשוט (LogReg) למשימות נישה.</li>
<li><b>OWL-ViT (2022)</b>: CLIP-like לdetection עם open vocabulary.</li>
</ul></p>
<p><b>FAISS (Facebook AI Similarity Search)</b> - ספרייה לחיפוש similarity מהיר על embeddings.</p>
<ul>
<li><b>IndexFlat</b>: brute force, מדויק. טוב עד 10K embeddings.</li>
<li><b>IVF (Inverted File)</b>: clustering לפי שכנים. מהיר פי 10-100.</li>
<li><b>HNSW (Hierarchical Navigable Small World)</b>: graph-based. מהיר פי 1000.</li>
<li><b>PQ (Product Quantization)</b>: דוחס embeddings, חוסך RAM.</li>
</ul>
<p><b>Cosine Similarity</b> - <code dir="ltr">sim(a, b) = (a·b) / (‖a‖·‖b‖)</code>. טווח [-1, 1]. סטנדרט לembedding comparison.</p>
<p><b>Euclidean Distance</b> - <code dir="ltr">d(a, b) = √Σ(aᵢ − bᵢ)²</code>. שקול ל-cosine על embeddings מנורמלים (L2-normalized).</p>
</div>

<div class="intro-section">
<h3>Production ו-Real-Time Inference</h3>
<p><b>ONNX (Open Neural Network Exchange)</b> - פורמט ניטראלי למודלים בין frameworks. מאפשר אימון ב-PyTorch והרצה עם ONNX Runtime ב-C++/JS/Python.</p>
<p><b>ONNX Runtime (ORT)</b> - מנוע inference אופטם. EP (Execution Providers): CPU, CUDA, OpenVINO, TensorRT, CoreML, DirectML.</p>
<p><b>OpenVINO (Intel)</b> - toolkit ל-inference אופטם על CPU ו-iGPU של Intel. המרה .pt/.onnx → IR (.xml + .bin). מהיר פי 1.5-2.5 לעומת ORT רגיל על CPU.</p>
<p><b>TensorRT (NVIDIA)</b> - inference engine אופטם ל-GPU של NVIDIA. graph fusion, kernel auto-tuning, precision calibration. מהיר פי 2-5 לעומת PyTorch על אותו GPU.</p>
<p><b>Quantization</b>:
<ul>
<li><b>FP32 → FP16 (half precision)</b>: פי 2 מהיר ב-GPU, חצי RAM. איבוד דיוק זניח.</li>
<li><b>FP32 → INT8</b>: פי 4 מהיר, רבע RAM. דורש calibration על dataset representative.</li>
<li><b>PTQ (Post-Training Quantization)</b>: אחרי אימון, מהיר להחיל.</li>
<li><b>QAT (Quantization-Aware Training)</b>: מסמלץ quantization באימון. מדויק יותר, יקר יותר.</li>
</ul></p>
<p><b>Batch vs Streaming</b>:
<ul>
<li><b>Batch inference</b>: מריץ dataset מלא, throughput-oriented.</li>
<li><b>Streaming/Real-time</b>: פריים-פריים, latency-oriented.</li>
</ul></p>
<p><b>Edge vs Cloud</b>:
<ul>
<li><b>Edge (on-device)</b>: פרטיות, אין latency רשת, עלות קבועה. מוגבל בחומרה.</li>
<li><b>Cloud</b>: כל מודל גדול ניתן להרצה, תשלום לפי שימוש, דורש רשת.</li>
</ul></p>
</div>

<div class="intro-section">
<h3>Data Augmentation ל-CV</h3>
<p><b>Geometric augmentation</b>: horizontal flip, rotate (±15°), scale, crop, translate, perspective warp.</p>
<p><b>Color augmentation (HSV)</b>: שינוי Hue, Saturation, Value. ב-YOLO: hsv_h=0.015, hsv_s=0.7, hsv_v=0.4 בdefaults.</p>
<p><b>Mosaic Augmentation (YOLOv4+)</b> - 4 תמונות שונות מחוברות לאחת, כל אובייקטי GT עוברים טרנספורמציה לפי המיקום החדש. מלמד את המודל על contexts שונים וגודלים שונים של אותם objects.</p>
<p><b>MixUp</b> - שתי תמונות עם alpha blending: <code dir="ltr">x = λ·x₁ + (1−λ)·x₂</code>, gt=שילוב. יעיל ל-classification, פחות ל-detection.</p>
<p><b>CutMix</b> - "קוצצים" אזור מתמונה אחת ודובקים על אחרת, gt=פרופורציה. שילוב של Cutout ו-MixUp.</p>
<p><b>Copy-Paste</b> - מעתיקים instance segmentation mask של אובייקט ומדביקים על תמונה אחרת. מעולה לclass imbalance.</p>
<p><b>Cutout / RandomErasing</b> - מחיקת רבוע אקראי מהתמונה. רגולריזציה.</p>
<p><b>Albumentations / imgaug</b> - ספריות פופולריות לaugmentation ב-Python.</p>
</div>

<div class="intro-section">
<h3>Transfer Learning ו-Domain Shift</h3>
<p><b>Transfer Learning</b> - שימוש במודל שאומן על dataset גדול (ImageNet, COCO) כבסיס לdataset קטן של משימה חדשה.</p>
<p><b>Feature Extraction</b> - הקפאת כל השכבות למעט הHead האחרון, אימון head בלבד. מהיר מאוד, מתאים לdataset קטן ודומה.</p>
<p><b>Fine-tuning</b> - הקפאת רק השכבות הראשונות, אימון השכבות העמוקות. מאפשר התאמה לdomain חדש.</p>
<p><b>Gradual Unfreezing</b> - מתחילים באימון head בלבד, אחרי כמה epochs פותחים שכבות עמוקות יותר, וכן הלאה.</p>
<p><b>Discriminative LR</b> - lr נמוך לשכבות מוקדמות (שכבר למדו פיצ'רים טובים), lr גבוה לשכבות עמוקות.</p>
<p><b>Domain Shift</b> - הפער בין distribution של אימון ו-distribution של פרודקשן. מודל שהגיע ל-99% בdataset כנס יכול לרדת ל-33% בשטח בגלל תאורה, זווית, איכות מצלמה שונים.</p>
<p><b>Domain Adaptation</b> - שיטות לצמצום Domain Shift: fine-tuning על dataset מהdomain היעד, או unsupervised domain adaptation (DANN).</p>
</div>

<div class="intro-section">
<h3>Cross-Validation ו-Split Strategies</h3>
<p><b>Train/Val/Test Split</b> - חלוקה קלאסית: 70/15/15 או 80/10/10. Val ל-hyperparameter tuning, Test לcheck סופי.</p>
<p><b>K-Fold CV</b> - חלוקה ל-K (בד"כ 5 או 10) folds. אימון על K-1, בדיקה על 1, סיבוב K פעמים. התוצאה: ממוצע.</p>
<p><b>Stratified KFold</b> - שומר על פרופורציה של classes בכל fold. חיוני ב-imbalanced.</p>
<p><b>GroupKFold</b> - שומר שקבוצות שלמות (sequence_id, patient_id, user_id) נשארות ב-fold אחד. מונע data leakage.</p>
<p><b>Time Series Split</b> - חלוקה כרונולוגית. train תמיד לפני test. חיוני לנתוני זמן.</p>
<p><b>Leave-One-Out CV (LOOCV)</b> - K=N (כל דגימה fold). יקר מאוד.</p>
<p><b>Data Leakage</b> - מידע מ-test דולף ל-train. גורם ל-overestimate של ביצועים. דוגמאות: פריימים עוקבים באימון ובדיקה, נרמול על dataset שלם לפני split.</p>
</div>


  </div>
</section>

<section class="slide" data-idx="-0.5" data-page="intro2">
  <div class="entry-head"><h2>פרויקט Turkey Footfall — צלילה טכנית</h2></div>
  <div class="intro-body">

<p class="intro-toc-note">מערכת לניתוח תנועת הולכי רגל וכלי רכב ממצלמות רחוב פומביות, ממומשת בארבע מצלמות HLS בטורקיה, תאילנד, יפן וארה"ב. הצינור: HLS → YOLOv8s → Re-ID → Firestore → דשבורד. רץ על GCP e2-micro במסלול Always Free ב-$0 לחודש.</p>

<div class="intro-section">
<h3>מה המערכת מייצרת</h3>
<p>המערכת ממירה 4 מצלמות רחוב פומביות לזרם נתונים כמותי:</p>
<p><code dir="ltr" style="display:block;padding:8px;font-size:11px">Live HLS stream → YOLOv8 frame inference → counts + appearance Re-ID → Firestore → real-time web dashboard + Jupyter analytics</code></p>
<p>בכל סבב דגימה (40 שניות בפריסת הענן), הקולקטור אוסף burst של פריימים מכל מצלמה, מריץ YOLO על כל פריים, מחשב ספירות מדוללות, חתימות מראה ושערי אנומליה, ואז כותב את התוצאה ל-Firestore. הדשבורד נרשם עם <code>onSnapshot</code> — בלי polling.</p>
<ul>
<li><b>Footfall:</b> כמה אנשים / כלי רכב בכל מצלמה בכל סבב.</li>
<li><b>Re-identification:</b> זיהוי מחדש של אותה ישות לאורך זמן (OSNet embeddings כאשר קובץ ONNX קיים, HSV histogram כגיבוי).</li>
<li><b>אנומליות:</b> עומס קיצוני, חסימת מצלמה, החשכה, שהייה ממושכת, מבקר חוזר, חפץ נטוש, חשד לנפילה.</li>
<li><b>מהירות אופיינית של רכבים:</b> בקמ"ש — מוצגת רק כשיש מסה סטטיסטית (לפחות 5 דגימות ולפחות 10% מהסבבים).</li>
<li><b>דוח PDF:</b> במייל לפי דרישה; דיגסט מתוזמן פעמיים ביום.</li>
</ul>
</div>

<div class="intro-section">
<h3>ארכיטקטורה — איפה כל דבר רץ</h3>
<div class="intro-figure">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 260" style="max-width:100%;height:auto">
  <!-- GCP VM container -->
  <rect x="10" y="10" width="620" height="100" fill="#FEF3C7" stroke="#F59E0B" stroke-width="2" stroke-dasharray="4,3"/>
  <text x="320" y="28" text-anchor="middle" font-size="12" fill="#92400E" font-weight="700">GCP e2-micro VM (1 GB RAM, 24/7, $0/month)</text>
  <!-- collector box -->
  <rect x="30" y="40" width="580" height="55" fill="#FFF" stroke="#92400E" stroke-width="1"/>
  <text x="320" y="62" text-anchor="middle" font-size="11" fill="#111" font-weight="600">collector.py</text>
  <text x="320" y="80" text-anchor="middle" font-size="10" fill="#6B7280" font-family="monospace">loop { grab_frame → YOLO → count → Re-ID → events }  —  4 cameras parallel, ~40s/round</text>
  <!-- Arrow down -->
  <path d="M 320 113 L 320 140" stroke="#111" stroke-width="2" marker-end="url(#ar_turkey)"/>
  <defs><marker id="ar_turkey" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">
    <path d="M0,0 L7,3.5 L0,7 Z" fill="#111"/>
  </marker></defs>
  <text x="340" y="130" font-size="10" fill="#6B7280">Firestore + Storage</text>
  <!-- Bottom row: Dashboard + Report -->
  <rect x="50" y="145" width="260" height="70" fill="#DBEAFE" stroke="#2563EB" stroke-width="1.5"/>
  <text x="180" y="170" text-anchor="middle" font-size="12" fill="#1E40AF" font-weight="700">Dashboard (onSnapshot)</text>
  <text x="180" y="188" text-anchor="middle" font-size="10" fill="#1E40AF">localhost:8000 · ציבורי דרך Firebase</text>
  <text x="180" y="204" text-anchor="middle" font-size="10" fill="#6B7280">4 אריחי וידאו חיים + טלמטריה</text>
  <rect x="340" y="145" width="260" height="70" fill="#DCFCE7" stroke="#16A34A" stroke-width="1.5"/>
  <text x="470" y="170" text-anchor="middle" font-size="12" fill="#166534" font-weight="700">Report on-demand</text>
  <text x="470" y="188" text-anchor="middle" font-size="10" fill="#166534">כפתור "Send Report" → PDF במייל</text>
  <text x="470" y="204" text-anchor="middle" font-size="10" fill="#6B7280">דיגסט אוטומטי 12:00 ו-20:00</text>
  <!-- Training sync loop -->
  <path d="M 180 225 Q 180 245 320 245 Q 460 245 460 225" fill="none" stroke="#6B7280" stroke-width="1.5" stroke-dasharray="3,3"/>
  <text x="320" y="255" text-anchor="middle" font-size="9" fill="#6B7280">operator labels → Storage → GitHub Actions → hot-load של ראש אימון חדש</text>
</svg>
<div class="fig-caption">המערכת מורכבת מ-VM אחד בענן, Firestore כמסד נתונים חי, דשבורד שנרשם ב-onSnapshot, ולולאת אימון חוזרת.</div>
</div>
<table class="intro-table">
<thead><tr><th>מרכיב</th><th>פרטים</th></tr></thead>
<tbody>
<tr><td><b>VM</b></td><td>GCP e2-micro — 2 vCPU shared (0.25 guaranteed), 1024 MB RAM, 30 GB SSD, Debian 12, us-east1-c. כלול ב-Always Free.</td></tr>
<tr><td><b>Firestore</b></td><td>מסד נתונים NoSQL של גוגל. הדשבורד נרשם ב-<code>onSnapshot</code> — כל כתיבה מגיעה מיד.</td></tr>
<tr><td><b>Firebase Storage</b></td><td>snapshots JPEG + ייצוא JSON של heatmap. lifecycle של 24 שעות על <code>snapshots/</code>.</td></tr>
<tr><td><b>GitHub Actions</b></td><td>CI חינמי — אימון הראש (head-only fine-tune) רץ שם. ראש מקודם נוחת ב-Storage, הקולקטור עושה hot-swap ללא restart.</td></tr>
<tr><td><b>Cloudflare Worker</b></td><td>מחזיר את זרם IBB של איסטנבול כשהוא חסום גיאוגרפית מה-VM (שרץ ב-us-east1).</td></tr>
</tbody>
</table>
</div>

<div class="intro-section">
<h3>10 שכבות הניתוח החי</h3>
<p>כל אריח בדשבורד יכול להריץ ניתוח חי על אותה מצלמה שהוא מנגן. שכבה אחת פעילה בכל רגע. הנתונים נסרקים ל-JSON ומצוירים על קנבס שקוף מעל הווידאו (poll כל 500ms).</p>
<table class="intro-table">
<thead><tr><th>שכבה</th><th>מה היא עושה</th><th>ספים עיקריים</th></tr></thead>
<tbody>
<tr><td><b>Paths</b></td><td>מסלול + קמ"ש לכל track של רכב. מחשב scale מ-pixels ל-meters לפי אורכי רכב ידועים (4.5m לרכב, 12m לאוטובוס).</td><td>chip קמ"ש רק ב-≥8 קמ"ש ו-≥5 דגימות</td></tr>
<tr><td><b>Pose</b></td><td>17 נקודות ציון של COCO, top-down על תיבות אנשים.</td><td>גובה תיבה מינימלי 96 פיקסלים</td></tr>
<tr><td><b>Gestures</b></td><td>3 מחוות: hand_raised, both_hands_up, wave. חלון זמני של keypoints.</td><td>wave: ≥2 חציות מרפק בפריים pose</td></tr>
<tr><td><b>Body</b></td><td>זיהוי התנהגות: fall/fight/erratic/running/standing/dwelling. לוקחת flags מהשלד + course reversals + קינמטיקה.</td><td>FALL_ANGLE=65°, FALL_ASPECT=1.15, ≥3 ticks עמידה קודמת</td></tr>
<tr><td><b>Faces</b></td><td>YuNet של OpenCV. סף 0.60, צלע מלבן ≥24 פיקסלים.</td><td>FACE_RESCUE_SCALE=1.5 (ריצה שנייה על הגדלה)</td></tr>
<tr><td><b>Line</b></td><td>חציית קו וירטואלי שהמפעיל צייר. IN/OUT לפי היפוך סימן של foot point.</td><td>—</td></tr>
<tr><td><b>Loiter</b></td><td>שהייה בפוליגון. ray casting ל-containment, קירור לכל track.</td><td>DEFAULT_LOITER_DWELL_S=30s</td></tr>
<tr><td><b>Parking</b></td><td>היפוך תפוסה של מקומות חניה שהמפעיל צייר. סריקה חוזרת כל 12 שניות.</td><td>חפיפת תיבה-משבצת</td></tr>
<tr><td><b>Plates</b></td><td>LPR דו-שלבי: yolov11-s לזיהוי לוחית + fast-plate-ocr cct_s_v2 לקריאה. מטמון לכל track, grammar gates פר-מדינה.</td><td>אינטגרציה רב-פריימית (majority vote)</td></tr>
<tr><td><b>Heat</b></td><td>מפת חום של פעילות בגריד 48×27 (16:9 aspect). צבירת foot-point עם דעיכת חצי-חיים.</td><td>HEAT_HALF_LIFE_S=180s</td></tr>
</tbody>
</table>
</div>

<div class="intro-section">
<h3>סולם fallback של מדינות</h3>
<div class="intro-figure">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 150" style="max-width:100%;height:auto">
  <rect x="20" y="30" width="110" height="70" fill="#FEE2E2" stroke="#DC2626" stroke-width="2"/>
  <text x="75" y="55" text-anchor="middle" font-size="12" fill="#991B1B" font-weight="700">🇹🇷 טורקיה</text>
  <text x="75" y="75" text-anchor="middle" font-size="9" fill="#991B1B">IBB Istanbul</text>
  <text x="75" y="90" text-anchor="middle" font-size="9" fill="#991B1B">(נושא הפרויקט)</text>
  <path d="M 130 65 L 160 65" stroke="#111" stroke-width="1.5" marker-end="url(#ar_country)"/>
  <defs><marker id="ar_country" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
    <path d="M0,0 L6,3 L0,6 Z" fill="#111"/>
  </marker></defs>
  <rect x="165" y="30" width="110" height="70" fill="#FEF3C7" stroke="#F59E0B" stroke-width="2"/>
  <text x="220" y="55" text-anchor="middle" font-size="12" fill="#92400E" font-weight="700">🇹🇭 תאילנד</text>
  <text x="220" y="75" text-anchor="middle" font-size="9" fill="#92400E">skylinewebcams</text>
  <text x="220" y="90" text-anchor="middle" font-size="9" fill="#92400E">(גיבוי 1)</text>
  <path d="M 275 65 L 305 65" stroke="#111" stroke-width="1.5" marker-end="url(#ar_country)"/>
  <rect x="310" y="30" width="110" height="70" fill="#DCFCE7" stroke="#16A34A" stroke-width="2"/>
  <text x="365" y="55" text-anchor="middle" font-size="12" fill="#166534" font-weight="700">🇯🇵 יפן</text>
  <text x="365" y="75" text-anchor="middle" font-size="9" fill="#166534">webcamera24</text>
  <text x="365" y="90" text-anchor="middle" font-size="9" fill="#166534">(גיבוי 2)</text>
  <path d="M 420 65 L 450 65" stroke="#111" stroke-width="1.5" marker-end="url(#ar_country)"/>
  <rect x="455" y="30" width="95" height="70" fill="#DBEAFE" stroke="#2563EB" stroke-width="2"/>
  <text x="502" y="55" text-anchor="middle" font-size="12" fill="#1E40AF" font-weight="700">🇺🇸 ארה"ב</text>
  <text x="502" y="75" text-anchor="middle" font-size="9" fill="#1E40AF">YouTube Live</text>
  <text x="502" y="90" text-anchor="middle" font-size="9" fill="#1E40AF">(גיבוי סופי)</text>
  <text x="280" y="125" text-anchor="middle" font-size="10" fill="#6B7280">הגריד עובר למדינה הבאה רק כשהפעילה לא מעמידה אפילו מצלמה אחת חיה</text>
  <text x="280" y="140" text-anchor="middle" font-size="9" fill="#6B7280">שדות day/night בדוח בוחרים לפי אזור הזמן של כל מצלמה</text>
</svg>
<div class="fig-caption">המערכת מציגה 4 מצלמות ממדינה אחת ועוברת למדינה הבאה רק אם הפעילה קרסה לגמרי.</div>
</div>
<p><b>HostBreaker:</b> 4 סירובי גישה רצופים (HTTP 403/429) גורמים לכל מצלמות ה-host לנוח 20 דקות; בקשת גישוש בודדת מחזירה אותן. CDN חוסם מקבל ~3 בקשות בשעה במקום ~120.</p>
<p><b>Cooldown:</b> מצלמה שהחטיאה 3 דגימות ברצף נחה 15 דקות. מצלמות <code>tvkur</code> (קוניה) הן מסלול fail-fast — החמצה אחת מספיקה.</p>
<p><b>התאוששות לפני הדוח:</b> כמה דקות לפני כל דוח מתוזמן (12:00 ו-20:00 שעון ישראל), המערכת מגששת שוב את המדינות בעדיפות גבוהה יותר — כדי שטורקיה תחזור לגריד ברגע ש-IBB משתחררת.</p>
</div>

<div class="intro-section">
<h3>הצינור של טיק אחד</h3>
<p>כל מחזור עיבוד של פריים אחד עובר דרך צינור משותף של 7 שלבים:</p>
<table class="intro-table">
<thead><tr><th>שלב</th><th>פונקציה</th><th>מה קורה</th></tr></thead>
<tbody>
<tr><td>1</td><td><code>resolve_stream(cam)</code></td><td>פענוח המקור: HLS / YouTube / skyline → כתובת סטרים. מטמון ב-<code>data/resolve_cache.json</code>.</td></tr>
<tr><td>2</td><td><code>grab_frame(url, timeout)</code></td><td>פותח VideoCapture, קופץ לזנב ה-HLS, מפענח פעם אחת. זמן נחסם בקשיחות כדי שמצלמה תקועה לא תקפיא את הלולאה.</td></tr>
<tr><td>3</td><td><code>_infer(frame)</code></td><td>YOLOv8s מייצר תיבות. שערי ביטחון פר-קלאס + סינון ל-COCO classes רלוונטיים.</td></tr>
<tr><td>4</td><td><code>tracker.update(boxes)</code></td><td>BurstTracker: 2-tier confidence — high-conf (≥0.45) פותח track, low-conf רק מאריך. EMA של מהירות עם משקל 0.6.</td></tr>
<tr><td>5</td><td><code>_pose_pass(frame)</code></td><td>רק כש-layer ∈ pose/gestures/body. top-down על crops של אנשים (imgsz=256, pad=25%).</td></tr>
<tr><td>6</td><td><code>_accumulate(boxes)</code></td><td>heat + line counter + anomaly state.</td></tr>
<tr><td>7</td><td><code>_publish(img)</code></td><td>JSON טלמטריה קומפקטי + JPEG גולמי ל-frontend.</td></tr>
</tbody>
</table>
<p><b>Lock על המנוע:</b> <code>INFER_LOCK</code> מסדר בטור כל קריאה למודל בתהליך הזה (Ultralytics predict לא thread-safe על מודל משותף). על CPU: סשן חי אחד — 1-2 fps, ארבעה במקביל — 0.3-0.5 fps כל אחד.</p>
</div>

<div class="intro-section">
<h3>שערים (Gates) מרכזיים</h3>
<table class="intro-table">
<thead><tr><th>שער</th><th>ערך</th><th>משמעות</th></tr></thead>
<tbody>
<tr><td><code>LIVE_IMGSZ</code></td><td>512</td><td>גודל הקלט למנוע בזמן אמת (הוקטן מ-640 לקיצור טיק ב-30-40% על CPU).</td></tr>
<tr><td><code>LIVE_CONF_FLOOR</code></td><td>0.12</td><td>רצפת המודל — כל זיהוי מתחתיה נזרק מהמודל עצמו.</td></tr>
<tr><td><code>LIVE_GATE_SCALE</code></td><td>0.7</td><td>שער פר-class כפול ערך זה במסלול הלייב.</td></tr>
<tr><td><code>TRACK_HIGH_CONF</code></td><td>0.45</td><td>מעליו זיהוי יכול להתחיל track חדש; מתחתיו רק להאריך קיים.</td></tr>
<tr><td><code>DISPLAY_MIN_CONF</code></td><td>0.32</td><td>שער תצוגה — הציור מפרסם רק אובייקטים שאושרו על ידי הטרקר.</td></tr>
<tr><td><code>NIGHT_LUMA_ON/OFF</code></td><td>65 / 80</td><td>מתחת ל-65 בהירות ממוצעת נדלק פרופיל לילה (CLAHE). כבה רק מעל 80 (היסטרזיס).</td></tr>
<tr><td>חסימת מצלמה</td><td>שטח ≥50% + conf ≥0.45</td><td>אירוע obstruction נפלט פעם אחת במעבר מצב, בכל שכבה.</td></tr>
</tbody>
</table>
</div>

<div class="intro-section">
<h3>Re-identification (Re-ID)</h3>
<div class="intro-figure">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 200" style="max-width:100%;height:auto">
  <!-- Person crop -->
  <rect x="20" y="30" width="80" height="120" fill="#FEF3C7" stroke="#F59E0B" stroke-width="2"/>
  <text x="60" y="95" text-anchor="middle" font-size="11" fill="#92400E" font-weight="700">crop</text>
  <text x="60" y="110" text-anchor="middle" font-size="10" fill="#92400E">128×256</text>
  <text x="60" y="170" text-anchor="middle" font-size="9" fill="#6B7280">bbox אדם</text>
  <path d="M 105 90 L 135 90" stroke="#111" stroke-width="1.5" marker-end="url(#ar_reid)"/>
  <defs><marker id="ar_reid" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
    <path d="M0,0 L6,3 L0,6 Z" fill="#111"/>
  </marker></defs>
  <!-- OSNet -->
  <rect x="140" y="55" width="110" height="70" fill="#DBEAFE" stroke="#2563EB" stroke-width="2"/>
  <text x="195" y="85" text-anchor="middle" font-size="12" fill="#1E40AF" font-weight="700">OSNet x0_25</text>
  <text x="195" y="105" text-anchor="middle" font-size="10" fill="#1E40AF">ONNX ~5MB</text>
  <text x="195" y="145" text-anchor="middle" font-size="9" fill="#6B7280">Omni-Scale CNN</text>
  <path d="M 255 90 L 285 90" stroke="#111" stroke-width="1.5" marker-end="url(#ar_reid)"/>
  <!-- Embedding -->
  <rect x="290" y="55" width="110" height="70" fill="#DCFCE7" stroke="#16A34A" stroke-width="2"/>
  <text x="345" y="85" text-anchor="middle" font-size="12" fill="#166534" font-weight="700">Embedding</text>
  <text x="345" y="105" text-anchor="middle" font-size="10" fill="#166534">256D / 512D</text>
  <text x="345" y="145" text-anchor="middle" font-size="9" fill="#6B7280">וקטור</text>
  <path d="M 405 90 L 435 90" stroke="#111" stroke-width="1.5" marker-end="url(#ar_reid)"/>
  <!-- SQLite -->
  <rect x="440" y="55" width="100" height="70" fill="#FEE2E2" stroke="#DC2626" stroke-width="2"/>
  <text x="490" y="85" text-anchor="middle" font-size="12" fill="#991B1B" font-weight="700">SQLite</text>
  <text x="490" y="105" text-anchor="middle" font-size="10" fill="#991B1B">cosine &gt; 0.75</text>
  <text x="490" y="145" text-anchor="middle" font-size="9" fill="#6B7280">TTL 24h</text>
  <text x="280" y="190" text-anchor="middle" font-size="9" fill="#6B7280">אם ONNX לא זמין — fallback ל-HSV histogram</text>
</svg>
<div class="fig-caption">זיהוי חזרות של אדם שיצא והופיע שוב — בתוך אותה מצלמה, לאותו יום.</div>
</div>
</div>

<div class="intro-section">
<h3>מבנה התיקיות ב-VM</h3>
<pre class="code" style="font-size:11px;line-height:1.5">/opt/turkey-footfall/                ← הריפו, clone של main
├── src/
│   ├── app/                         ← מודולי פייתון
│   ├── data/
│   │   ├── reid.db                  ← SQLite של embeddings
│   │   ├── osnet_x0_25_msmt17.onnx  ← מודל Re-ID (~5MB)
│   │   ├── per_camera_conf.json     ← gates מכוילי-precision
│   │   └── adapters/                ← ראשים אחרי fine-tune
│   ├── web/                         ← dashboard
│   └── .venv/                       ← Python venv (~2GB)
├── yolov8s.pt                       ← משקולות zero-shot
/etc/turkey-footfall/                ← סודות
├── serviceAccount.json              ← Firebase Admin key
├── proxy.env                        ← IBB relay secrets
└── digest.env                       ← Gmail app password
/swapfile                            ← 2GB swap (שלב ידני)</pre>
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
    # Group questions into pages of 10
    pages = []
    PAGE_SIZE = 10
    for p in range(0, len(BANK), PAGE_SIZE):
        chunk = BANK[p:p + PAGE_SIZE]
        pages.append(page_html(chunk, p // PAGE_SIZE + 1, p))
    content = HTML_TEMPLATE
    content = content.replace("__CSS__", CSS)
    content = content.replace("__SLIDES__", "\n".join(pages))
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
