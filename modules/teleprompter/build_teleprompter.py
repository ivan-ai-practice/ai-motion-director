#!/usr/bin/env python3
"""
Interactive HTML Teleprompter Generator for Multi-Camera Studio Shoots.

Converts any Markdown or plain-text script into a zero-dependency standalone
HTML teleprompter with:
  - Play/Pause (Space), Speed (Up/Down), Font Size (A-/A+), Reset (R)
  - Inline live editing (E) persisted in localStorage
  - Beam-splitter glass Mirror mode (M)
  - Multi-camera visual cues ([CAM A], [CAM B], Markdown headings)
"""
from __future__ import annotations

import argparse
import hashlib
import html
import re
import subprocess
import sys
from pathlib import Path

TEMPLATE = """<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title_esc}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html {{ scroll-behavior: auto; }}
  body {{ background: #000; color: #fff; font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; }}
  #text {{
    font-size: {font_size}px; line-height: 1.55; font-weight: 600; letter-spacing: .3px;
    max-width: 1500px; margin: 0 auto; padding: 55vh 6vw 75vh 6vw; outline: none;
    transition: transform .15s ease;
  }}
  #text.mirrored {{ transform: scaleX(-1); }}
  #text p {{ margin: 0 0 .85em 0; }}
  #text p.sep {{ color: #c79a3a; font-size: .68em; letter-spacing: .04em; margin-top: 1.3em; opacity: .95; }}
  #text p.camA {{ color: #5eead4; font-size: .60em; letter-spacing: .04em; margin-top: 1.1em; opacity: .95; }}
  #text p.camB {{ color: #fb7185; font-size: .60em; letter-spacing: .04em; margin-top: 1.1em; opacity: .95; }}
  #text p.cue {{ color: #facc15; font-size: .58em; letter-spacing: .03em; margin-top: .8em; opacity: .9; }}
  #text.editing {{ background: #0d0d0d; outline: 2px dashed #c79a3a; cursor: text; }}
  .guide {{
    position: fixed; left: 0; right: 0; top: 38%; height: 3px;
    background: rgba(255, 80, 80, .55); pointer-events: none; z-index: 5;
  }}
  #bar {{
    position: fixed; left: 0; right: 0; bottom: 0; z-index: 10; display: flex; gap: 12px;
    align-items: center; justify-content: center; padding: 12px;
    background: rgba(20, 20, 20, .92); backdrop-filter: blur(8px); flex-wrap: wrap;
  }}
  #bar button {{
    background: #2a2a2a; color: #fff; border: 1px solid #444; border-radius: 8px;
    padding: 9px 14px; font-size: 14px; cursor: pointer; font-weight: 600;
  }}
  #bar button:hover {{ background: #3a3a3a; }}
  #bar .big {{ background: #c79a3a; border-color: #c79a3a; color: #111; }}
  #bar .on {{ background: #2d7a46; border-color: #2d7a46; }}
  .val {{ min-width: 48px; text-align: center; color: #bbb; font-variant-numeric: tabular-nums; }}
  .grp {{ display: flex; align-items: center; gap: 6px; }}
  .lbl {{ color: #888; font-size: 13px; }}
  #hint {{ color: #777; font-size: 12px; }}
</style>
</head>
<body>
<div class="guide"></div>
<div id="text" spellcheck="false">
{body_html}
</div>
<div id="bar">
  <button id="play" class="big">▶ Play (Space)</button>
  <button id="edit">✎ Edit (E)</button>
  <button id="mirror">⇄ Mirror (M)</button>
  <div class="grp"><span class="lbl">Speed</span>
    <button id="sm">−</button><span class="val" id="spdv">{speed}</span><button id="sp">+</button></div>
  <div class="grp"><span class="lbl">Font</span>
    <button id="fm">A−</button><span class="val" id="fsv">{font_size}</span><button id="fp">A+</button></div>
  <button id="reset">⟲ Reset (R)</button>
  <span id="hint">Space Play/Pause · ↑↓ Speed · E Edit · M Mirror · R Reset</span>
</div>
<script>
  var KEY = '{storage_key}';
  var speed = {speed}, size = {font_size}, mirrored = {mirror_js}, timer = null, carry = 0, STEP = 30, editing = false;
  var txt = document.getElementById('text'), playBtn = document.getElementById('play'),
      editBtn = document.getElementById('edit'), mirrorBtn = document.getElementById('mirror'),
      spdv = document.getElementById('spdv'), fsv = document.getElementById('fsv');

  try {{
    var s = localStorage.getItem(KEY + '_text'); if (s) {{ txt.innerHTML = s; }}
    var ss = localStorage.getItem(KEY + '_speed'); if (ss) {{ speed = +ss; }}
    var sf = localStorage.getItem(KEY + '_size'); if (sf) {{ size = +sf; }}
    var sm = localStorage.getItem(KEY + '_mirror'); if (sm !== null) {{ mirrored = sm === '1'; }}
  }} catch (e) {{}}

  function setSpeed(v) {{
    speed = Math.max(5, Math.min(400, v)); spdv.textContent = speed;
    try {{ localStorage.setItem(KEY + '_speed', speed); }} catch (e) {{}}
  }}
  function setSize(v) {{
    size = Math.max(24, Math.min(300, v)); fsv.textContent = size; txt.style.fontSize = size + 'px';
    try {{ localStorage.setItem(KEY + '_size', size); }} catch (e) {{}}
  }}
  function setMirror(on) {{
    mirrored = !!on;
    txt.classList.toggle('mirrored', mirrored);
    mirrorBtn.classList.toggle('on', mirrored);
    try {{ localStorage.setItem(KEY + '_mirror', mirrored ? '1' : '0'); }} catch (e) {{}}
  }}
  function step() {{
    carry += speed * STEP / 1000;
    var px = Math.floor(carry);
    if (px >= 1) {{ window.scrollBy(0, px); carry -= px; }}
    var max = document.documentElement.scrollHeight - window.innerHeight;
    if (window.scrollY >= max - 1) {{ stop(); }}
  }}
  function play() {{
    if (editing || timer) return;
    carry = 0; timer = setInterval(step, STEP);
    playBtn.textContent = '⏸ Pause (Space)';
  }}
  function stop() {{
    if (timer) {{ clearInterval(timer); timer = null; }}
    playBtn.textContent = '▶ Play (Space)';
  }}
  function toggle() {{ timer ? stop() : play(); }}
  function reset() {{ stop(); window.scrollTo(0, 0); }}
  function setEdit(on) {{
    editing = on;
    if (on) {{
      stop(); txt.contentEditable = 'true'; txt.classList.add('editing');
      editBtn.classList.add('on'); editBtn.textContent = '✓ Done (E)'; txt.focus();
    }} else {{
      txt.contentEditable = 'false'; txt.classList.remove('editing');
      editBtn.classList.remove('on'); editBtn.textContent = '✎ Edit (E)';
      try {{ localStorage.setItem(KEY + '_text', txt.innerHTML); }} catch (e) {{}}
    }}
  }}
  function toggleEdit() {{ setEdit(!editing); }}

  txt.addEventListener('input', function() {{
    try {{ localStorage.setItem(KEY + '_text', txt.innerHTML); }} catch (e) {{}}
  }});
  playBtn.onclick = toggle;
  editBtn.onclick = toggleEdit;
  mirrorBtn.onclick = function() {{ setMirror(!mirrored); }};
  document.getElementById('reset').onclick = reset;
  document.getElementById('sm').onclick = function() {{ setSpeed(speed - 5); }};
  document.getElementById('sp').onclick = function() {{ setSpeed(speed + 5); }};
  document.getElementById('fm').onclick = function() {{ setSize(size - 4); }};
  document.getElementById('fp').onclick = function() {{ setSize(size + 4); }};
  document.addEventListener('keydown', function(e) {{
    if (editing) {{ if (e.key === 'Escape') {{ setEdit(false); }} return; }}
    if (e.code === 'Space') {{ e.preventDefault(); toggle(); }}
    else if (e.code === 'ArrowUp') {{ e.preventDefault(); setSpeed(speed + 5); }}
    else if (e.code === 'ArrowDown') {{ e.preventDefault(); setSpeed(speed - 5); }}
    else if (e.key === 'r' || e.key === 'R') {{ reset(); }}
    else if (e.key === 'e' || e.key === 'E') {{ toggleEdit(); }}
    else if (e.key === 'm' || e.key === 'M') {{ setMirror(!mirrored); }}
  }});
  setSpeed(speed);
  setSize(size);
  setMirror(mirrored);
</script>
</body>
</html>
"""


def parse_script_to_html(raw: str) -> str:
    blocks: list[str] = []
    for line in raw.splitlines():
        text = line.strip()
        if not text or text == "---":
            continue
        if re.match(r"^#{1,3}\s+", text):
            heading = re.sub(r"^#{1,3}\s+", "", text).strip()
            blocks.append(f'<p class="sep">{html.escape(heading)}</p>')
        elif re.match(r"^\[CAM\s*A\]", text, re.IGNORECASE):
            cue = re.sub(r"^\[CAM\s*A\]\s*", "▶ CAM A · ", text, flags=re.IGNORECASE)
            blocks.append(f'<p class="camA">{html.escape(cue)}</p>')
        elif re.match(r"^\[CAM\s*B\]", text, re.IGNORECASE):
            cue = re.sub(r"^\[CAM\s*B\]\s*", "▶ CAM B · ", text, flags=re.IGNORECASE)
            blocks.append(f'<p class="camB">{html.escape(cue)}</p>')
        elif re.match(r"^\[(PAUSE|CUE|NOTE|B-ROLL).*\]$", text, re.IGNORECASE):
            blocks.append(f'<p class="cue">{html.escape(text)}</p>')
        else:
            # Strip lightweight Markdown emphasis for clean on-camera reading
            clean = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
            clean = re.sub(r"`(.*?)`", r"\1", clean)
            blocks.append(f"<p>{html.escape(clean)}</p>")
    return "\n".join(blocks)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build standalone interactive HTML teleprompter from a Markdown/text script.")
    parser.add_argument("input", type=Path, help="Input script file (.md or .txt)")
    parser.add_argument("--out", "-o", type=Path, default=None, help="Output HTML file (default: <input>.teleprompter.html)")
    parser.add_argument("--title", default=None, help="HTML page title (default: derived from input filename)")
    parser.add_argument("--size", type=int, default=44, help="Default font size in px (default: 44)")
    parser.add_argument("--speed", type=int, default=55, help="Default scroll speed in px/sec (default: 55)")
    parser.add_argument("--mirror", action="store_true", help="Enable horizontal mirror mode for beam-splitter glass")
    parser.add_argument("--lang", default="en", help="HTML lang attribute (default: en)")
    parser.add_argument("--open", action="store_true", help="Open generated teleprompter in default browser (macOS/Linux)")
    args = parser.parse_args()

    if not args.input.is_file():
        print(f"Error: input script not found: {args.input}", file=sys.stderr)
        return 1

    raw = args.input.read_text(encoding="utf-8")
    out_path = args.out or args.input.with_suffix(".teleprompter.html")
    title = args.title or args.input.stem.replace("_", " ").replace("-", " ").title()
    digest = hashlib.sha1(f"{args.input.name}:{title}".encode("utf-8")).hexdigest()[:10]
    storage_key = f"amd_teleprompter_{digest}"

    doc = TEMPLATE.format(
        lang=html.escape(args.lang),
        title_esc=html.escape(title),
        font_size=args.size,
        speed=args.speed,
        mirror_js="true" if args.mirror else "false",
        storage_key=storage_key,
        body_html=parse_script_to_html(raw),
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(doc, encoding="utf-8")
    print(f"Teleprompter written -> {out_path}")

    if args.open:
        opener = "open" if sys.platform == "darwin" else "xdg-open"
        subprocess.run([opener, str(out_path)], check=False)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
