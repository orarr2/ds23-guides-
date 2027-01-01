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
    chapter_idx = CHAPTERS.index(q.chapter)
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

    return (
        f'<section class="slide" data-idx="{idx}" data-chapter="{chapter_idx}" '
        f'data-correct="{q.correct}" data-qid="{esc(q.qid)}" '
        f'data-difficulty="{q.difficulty}">'
        f'<div class="layer-context"><span class="layer-name">{esc(q.chapter)}</span> · שאלה {idx + 1}</div>'
        f'<div class="entry-head"><h2>{esc(q.title)}</h2><span class="qid">{esc(q.qid)}</span></div>'
        f'<div class="meta-row">'
        f'<span class="chip {diff_class}">רמה: {esc(DIFF_LABEL[q.difficulty])}</span>'
        f'{project_chip}'
        f'</div>'
        f'<div class="question-prompt">{bold_fmt(q.prompt)}</div>'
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
  --bg: #FAFAFA; --fg: #111827; --muted: #6B7280;
  --accent: #0D4D7A; --accent-light: #DBEAFE; --green: #1B5E20;
  --purple: #5B21B6; --warm: #F59E0B;
  --brief-bg: #F5F5F5; --correct-bg: #DCFCE7; --wrong-bg: #FECACA;
  --mark-bg: #FEF3C7;
  --border: #E5E7EB;
  --code-bg: #1E293B; --code-fg: #F1F5F9;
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
.topbar .menu-btn { background: rgba(255,255,255,0.15); color: white; border: none;
  font-size: 22px; padding: 6px 14px; border-radius: 6px; cursor: pointer; }
.topbar .menu-btn:hover { background: rgba(255,255,255,0.3); }
.topbar .title { font-size: 16px; font-weight: 700; flex: 1; }
.topbar .timer { font-family: Consolas, monospace; font-size: 15px; opacity: 0.95; }
.topbar .score {
  font-size: 13px; padding: 4px 10px;
  background: rgba(255,255,255,0.18); border-radius: 12px;
  font-weight: 600; white-space: nowrap;
}
.topbar .counter { font-size: 13px; opacity: 0.9; direction: ltr; }

.drawer-backdrop { position: fixed; inset: 0; background: rgba(0,0,0,0.4); z-index: 20; display: none; }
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
aside.drawer .close-btn { background: none; color: white; border: none; font-size: 22px; cursor: pointer; }
aside.drawer .drawer-body { flex: 1; overflow-y: auto; padding: 12px 16px; }
.mode-switch { margin-bottom: 14px; }
.mode-switch label { display: block; padding: 6px 4px; font-size: 14px; cursor: pointer; }
.section-progress { margin: 10px 0; font-size: 13px; color: var(--muted); }
aside.drawer details { margin-bottom: 6px; }
aside.drawer summary { cursor: pointer; padding: 6px 4px; font-weight: 600; color: var(--accent); font-size: 14px; border-radius: 4px; }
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
  background: white; color: var(--fg); cursor: pointer; font-size: 14px; font-family: inherit;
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

.slide .layer-context { font-size: 13px; color: var(--muted); margin-bottom: 8px; text-align: center; }
.slide .layer-context .layer-name { color: var(--accent); font-weight: 600; }

.entry-head { display: flex; align-items: baseline; gap: 10px; margin-bottom: 10px; flex-wrap: wrap; }
.entry-head h2 { font-size: 22px; color: var(--accent); margin: 0; }
.entry-head .qid { font-size: 13px; color: var(--muted); direction: ltr; }

.meta-row { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px; font-size: 12px; }
.meta-row .chip { padding: 3px 10px; border-radius: 12px; background: var(--accent-light); color: var(--accent); font-weight: 600; }
.meta-row .chip.basic { background: #FEF9C3; color: #854D0E; }
.meta-row .chip.medium { background: #FED7AA; color: #9A3412; }
.meta-row .chip.advanced { background: #FECACA; color: #991B1B; }
.meta-row .chip.project { background: #EDE9FE; color: #5B21B6; }

.question-prompt {
  background: white; padding: 14px 18px; border-right: 4px solid var(--accent);
  border-radius: 6px; margin-bottom: 14px; font-size: 16px; line-height: 1.7;
}
.question-prompt code { background: #F3F4F6; padding: 1px 6px; border-radius: 3px; direction: ltr; unicode-bidi: isolate; font-family: Consolas, monospace; font-size: 14px; }
.question-prompt strong { color: var(--accent); }

.options-grid { display: flex; flex-direction: column; gap: 10px; margin: 14px 0; }
.option {
  padding: 12px 14px; border: 2px solid var(--border); border-radius: 8px;
  cursor: pointer; background: white; display: flex; align-items: flex-start;
  gap: 10px; min-height: 44px; transition: background .15s, border-color .15s;
}
.option:hover { border-color: var(--accent); background: #F9FAFB; }
.option .opt-label { font-size: 15px; font-weight: 700; color: var(--accent); min-width: 22px;
  background: var(--accent-light); border-radius: 50%;
  width: 28px; height: 28px; display: inline-flex; align-items: center; justify-content: center;
  flex-shrink: 0; }
.option .opt-content { flex: 1; text-align: right; font-size: 15px; line-height: 1.6; }
.option .opt-content code { background: #F3F4F6; padding: 1px 6px; border-radius: 3px; direction: ltr; unicode-bidi: isolate; font-family: Consolas, monospace; font-size: 13px; }
.option .opt-content strong { color: var(--accent); }
.option.selected { border-color: var(--accent); background: var(--accent-light); }
.option.selected .opt-label { background: var(--accent); color: white; }
.option.correct { border-color: var(--green); background: var(--correct-bg); }
.option.wrong { border-color: #B91C1C; background: var(--wrong-bg); }

.q-actions { display: flex; gap: 10px; margin-top: 14px; flex-wrap: wrap; }
.q-actions button {
  padding: 8px 14px; border-radius: 6px; border: 1px solid var(--border);
  background: white; color: var(--fg); cursor: pointer; font-size: 13px; font-family: inherit;
}
.q-actions .mark-btn.active { background: var(--mark-bg); border-color: var(--warm); color: #92400E; }
.q-actions button:hover { background: var(--accent-light); border-color: var(--accent); color: var(--accent); }

.solution { margin-top: 14px; }
.solution summary { cursor: pointer; padding: 10px 16px; background: var(--accent-light); color: var(--accent);
  border-radius: 6px; font-size: 14px; font-weight: 700; display: inline-block; list-style: none; }
.solution summary::-webkit-details-marker { display: none; }
.solution[open] summary { background: var(--accent); color: white; }
.solution .sol-body { margin-top: 10px; padding: 16px 20px; background: white;
  border-right: 3px solid var(--accent); font-size: 14px; line-height: 1.7; }
.solution .sol-body p { margin: 0 0 8px 0; }
.solution .sol-body ul { margin: 6px 0; padding-inline-start: 20px; }
.solution .sol-body li { margin: 4px 0; }
.solution .sol-body code { background: #F3F4F6; padding: 1px 6px; border-radius: 3px; direction: ltr; unicode-bidi: isolate; font-family: Consolas, monospace; font-size: 13px; color: var(--accent); }
.solution .sol-body strong { color: var(--accent); }
.solution .sol-gotchas { margin-top: 12px; padding: 10px 14px; background: #FEF3C7; border-radius: 6px; font-size: 13px; }
.solution .sol-gotchas strong { color: #92400E; }
.solution .sol-followups { margin-top: 10px; padding: 10px 14px; background: #EDE9FE; border-radius: 6px; font-size: 13px; }
.solution .sol-followups strong { color: #5B21B6; }
pre.code { background: var(--code-bg); color: var(--code-fg); padding: 14px 18px; border-radius: 6px;
  overflow-x: auto; direction: ltr; text-align: left; font-family: Consolas, "Cascadia Code", monospace;
  font-size: 13px; line-height: 1.5; margin: 8px 0; white-space: pre; }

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
  .entry-head h2 { font-size: 18px; }
  .question-prompt { font-size: 14px; }
  /* Dots: switch to horizontal scroll so all questions remain reachable */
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

/* Results page (mirror psychometric) */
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
  var totalQ = slides.filter(function(s) { return s.dataset.chapter !== 'results'; }).length;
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
    // Disable nav buttons at boundaries
    qs('#prevBtn').disabled = (i === 0);
    qs('#nextBtn').disabled = (i >= slides.length - 1);
    if (i === slides.length - 1 && slides[i].dataset.chapter === 'results') {
      renderResults();
    }
  }

  function renderTopbar() {
    var cur = state.current;
    if (slides[cur].dataset.chapter === 'results') {
      qs('#counter').textContent = 'תוצאות';
    } else {
      qs('#counter').textContent = (cur + 1) + ' / ' + totalQ;
    }
    // Live score: correct / answered
    var answered = 0, correct = 0;
    for (var i = 0; i < totalQ; i++) {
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
      var d = document.createElement('button');
      d.className = 'dot';
      d.textContent = (slides[i].dataset.chapter === 'results') ? 'ת' : (i + 1);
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
    // Scroll the active dot into view so it's always visible on mobile
    if (activeDot && activeDot.scrollIntoView) {
      try { activeDot.scrollIntoView({block: 'nearest', inline: 'center', behavior: 'instant'}); }
      catch(e) { activeDot.scrollIntoView(); }
    }
  }

  var CHAPTER_NAMES = __CHAPTER_NAMES__;

  function renderDrawerToc() {
    var toc = qs('#drawerToc');
    toc.innerHTML = '';
    var groups = {};
    slides.forEach(function(s, idx) {
      if (s.dataset.chapter === 'results') return;
      var ch = s.dataset.chapter;
      if (!groups[ch]) groups[ch] = [];
      groups[ch].push({ idx: idx, title: s.querySelector('h2').textContent, qid: s.dataset.qid });
    });
    Object.keys(groups).forEach(function(k) {
      var det = document.createElement('details');
      det.open = (groups[k][0].idx <= state.current && state.current <= groups[k][groups[k].length-1].idx);
      var sum = document.createElement('summary');
      sum.textContent = CHAPTER_NAMES[parseInt(k, 10)] + ' (' + groups[k].length + ')';
      det.appendChild(sum);
      var ul = document.createElement('ul');
      groups[k].forEach(function(item) {
        var li = document.createElement('li');
        var a = document.createElement('a');
        a.textContent = (item.idx + 1) + '. ' + item.title;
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
    var answered = state.answers.filter(function(a) { return a !== null; }).length;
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
    if (slide.dataset.chapter === 'results') return;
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
    if (slide.dataset.chapter === 'results') return;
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
        if (s.dataset.chapter === 'results') return;
        updateSlideFeedback(s, i);
      });
      renderDots();
    });
  });

  qs('#finishBtn').addEventListener('click', function() {
    state.finished = true;
    saveState();
    slides.forEach(function(s, i) {
      if (s.dataset.chapter === 'results') return;
      updateSlideFeedback(s, i);
    });
    go(slides.length - 1);
  });

  qs('#resetBtn').addEventListener('click', function() {
    if (!confirm('לאפס את כל הבחירות וההתקדמות?')) return;
    state.answers = new Array(totalQ).fill(null);
    state.marked = new Array(totalQ).fill(false);
    state.finished = false;
    state.timerStart = Date.now();
    saveState();
    slides.forEach(function(s, i) {
      if (s.dataset.chapter === 'results') return;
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
    var byChapter = {};
    var byDiff = {};
    slides.forEach(function(s, i) {
      if (s.dataset.chapter === 'results') return;
      var ans = state.answers[i];
      var right = parseInt(s.dataset.correct, 10);
      var ch = s.dataset.chapter;
      var diff = s.dataset.difficulty;
      byChapter[ch] = byChapter[ch] || { total: 0, correct: 0 };
      byDiff[diff] = byDiff[diff] || { total: 0, correct: 0 };
      byChapter[ch].total++;
      byDiff[diff].total++;
      if (ans !== null) {
        answered++;
        if (ans === right) {
          correct++;
          byChapter[ch].correct++;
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
    html += '<div class="result-breakdown"><h3>פילוח לפי פרק</h3>';
    Object.keys(byChapter).forEach(function(k) {
      var d = byChapter[k];
      html += '<div class="row"><span>' + CHAPTER_NAMES[parseInt(k, 10)] + '</span><span>' + d.correct + ' / ' + d.total + ' (' + Math.round(d.correct / d.total * 100) + '%)</span></div>';
    });
    html += '</div>';
    html += '<div class="result-breakdown"><h3>פילוח לפי רמת קושי</h3>';
    ['בסיסי','בינוני','מתקדם'].forEach(function(k) {
      var d = byDiff[k];
      if (!d) return;
      html += '<div class="row"><span>' + k + '</span><span>' + d.correct + ' / ' + d.total + ' (' + Math.round(d.correct / d.total * 100) + '%)</span></div>';
    });
    html += '</div>';
    html += '<p style="margin-top:16px;color:var(--muted);font-size:13px">הערה: המבחן הוא כלי הכנה — לא תחליף לראיון אמיתי. השתמש בפילוח לזיהוי תחומים שדורשים חיזוק.</p>';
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
__SLIDES__
<section class="slide" data-idx="__N__" data-chapter="results">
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
    chapter_names_js = "[" + ",".join(f'"{esc(c)}"' for c in CHAPTERS) + "]"
    content = HTML_TEMPLATE
    content = content.replace("__CSS__", CSS)
    content = content.replace("__SLIDES__", "\n".join(slides))
    content = content.replace("__JS__", JS.replace("__CHAPTER_NAMES__", chapter_names_js))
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
