"""Render assets/demo.svg from REAL CLI output.

Runs the actual validator on examples/vr-abilities.json and
examples/ember-bolt.json, captures stdout verbatim, and writes a
terminal-card SVG. Regenerate any time with:

    python scripts/render_demo.py
"""
from __future__ import annotations

import html
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "demo.svg"


def run_cli(*args) -> list:
    proc = subprocess.run(
        [sys.executable, "-m", "lootgate", *args],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
    )
    return proc.stdout.splitlines()


def main() -> int:
    lines = ["$ lootgate validate examples/vr-abilities.json"]
    lines += run_cli("validate", "examples/vr-abilities.json")
    lines += ["", "$ lootgate duel examples/ember-bolt.json"]
    lines += run_cli("duel", "examples/ember-bolt.json")
    char_w, line_h = 7.2, 19
    width = int(max(len(l) for l in lines) * char_w + 32)
    height = 44 + len(lines) * line_h + 14
    body = []
    for i, line in enumerate(lines):
        y = 44 + i * line_h
        fill = "#E2E8F0"
        if line.startswith("[FAIL]") or "✗" in line:
            fill = "#F87171"
        elif line.startswith("[PASS]"):
            fill = "#4ADE80"
        elif line.startswith("$"):
            fill = "#FBBF24"
        body.append(
            f'<text x="16" y="{y}" fill="{fill}" font-size="13" '
            f'xml:space="preserve">{html.escape(line)}</text>')
    dots = "".join(
        f'<circle cx="{18 + i * 18}" cy="16" r="5" fill="{c}"/>'
        for i, c in enumerate(["#F87171", "#FBBF24", "#4ADE80"]))
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'role="img" aria-label="LootGate terminal demonstration" '
        f'font-family="ui-monospace, Menlo, Consolas, monospace">\n'
        f'<rect width="{width}" height="{height}" rx="10" fill="#0F172A"/>\n'
        f'{dots}\n' + "\n".join(body) + "\n</svg>\n")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(svg, encoding="utf-8")
    print(f"wrote {OUT} ({len(lines)} lines, {width}x{height})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
