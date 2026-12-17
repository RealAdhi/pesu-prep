#!/usr/bin/env python3
"""Render Pesu Prep note bodies (HTML fragments) to styled A4 PDFs with headless Chrome.

Usage:
  python3 build_notes.py <body.html> [<body.html> ...] --out <dir>

Each <name>.body.html becomes <out>/<name>.pdf  (the ".body" part is dropped).
The body is ONLY the inner HTML (h1, .sub, .toc, h2, h3, .f, .ex, .tip, .warn, tables).
Do not change the CSS: it IS the house style the user asked to keep identical.
"""
import subprocess, sys, pathlib, shutil

CSS = """
@page { size: A4; margin: 14mm 13mm 14mm 13mm; }
body { font-family: 'DejaVu Sans', 'Noto Sans', sans-serif; font-size: 10.6pt; line-height: 1.42; color: #1b1b1b; }
h1 { font-size: 20pt; margin: 0 0 2px 0; color: #12355b; }
.sub { color: #555; font-size: 9.5pt; margin-bottom: 10px; }
h2 { font-size: 14pt; color: #fff; background: #12355b; padding: 4px 8px; margin: 18px 0 8px 0; break-after: avoid; }
h3 { font-size: 11.6pt; color: #12355b; border-bottom: 1.5px solid #9fb6cf; margin: 13px 0 5px 0; padding-bottom: 1px; break-after: avoid; }
h4 { font-size: 10.8pt; margin: 9px 0 3px 0; color: #333; break-after: avoid; }
p { margin: 4px 0; }
ul, ol { margin: 3px 0 5px 0; padding-left: 20px; }
li { margin: 1.5px 0; }
.f { font-family: 'DejaVu Serif', serif; background: #eef3f9; border-left: 3px solid #12355b; padding: 4px 9px; margin: 5px 0; break-inside: avoid; }
.ex { background: #fbf7ea; border: 1px solid #e3d49a; border-radius: 4px; padding: 6px 9px; margin: 7px 0; break-inside: avoid; }
.ex b.t { color: #8a5a00; }
.tip { background: #edf7ee; border: 1px solid #a8d5ad; border-radius: 4px; padding: 5px 9px; margin: 6px 0; break-inside: avoid; }
.warn { background: #fdecec; border: 1px solid #eaa; border-radius: 4px; padding: 5px 9px; margin: 6px 0; break-inside: avoid; }
table { border-collapse: collapse; margin: 5px 0; font-size: 9.8pt; break-inside: avoid; }
th, td { border: 1px solid #b9c4d0; padding: 2px 6px; text-align: left; vertical-align: top; }
th { background: #dde6f0; }
table.m td { text-align: center; min-width: 18px; padding: 1px 5px; font-family: 'DejaVu Sans Mono', monospace; }
table.m { display: inline-table; margin: 2px 8px 2px 0; vertical-align: middle; }
.mono { font-family: 'DejaVu Sans Mono', monospace; }
.two { columns: 2; column-gap: 18px; }
.toc { font-size: 9.6pt; columns: 2; background: #f4f6f9; padding: 6px 10px; border-radius: 4px; }
.q { margin: 6px 0; break-inside: avoid; }
.marks { float: right; font-weight: bold; color: #12355b; }
.opts { margin: 2px 0 0 18px; }
"""

def chrome():
    for c in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge"):
        if shutil.which(c):
            return c
    for c in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"):
        if pathlib.Path(c).exists():
            return c
    sys.exit("No Chrome/Chromium found for PDF rendering.")

def print_pdf(html_path, out):
    """Print an HTML file to PDF with headless Chrome; exit loudly if no PDF comes out."""
    out = pathlib.Path(out)
    out.unlink(missing_ok=True)
    r = subprocess.run([chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={out.resolve()}", pathlib.Path(html_path).resolve().as_uri()],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
    if not out.exists() or out.stat().st_size == 0:
        sys.exit(f"Chrome did not produce {out} (exit {r.returncode}).\n{(r.stderr or '').strip()[-800:]}")

def render(body_path, out_dir):
    body_path = pathlib.Path(body_path)
    name = body_path.name.replace(".body.html", "").replace(".html", "")
    html = f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body_path.read_text(encoding='utf-8')}</body></html>"
    tmp = body_path.with_name(name + ".full.html")
    tmp.write_text(html, encoding="utf-8")
    out = pathlib.Path(out_dir) / f"{name}.pdf"
    out.parent.mkdir(parents=True, exist_ok=True)
    print_pdf(tmp, out)
    print(out)

if __name__ == "__main__":
    args = sys.argv[1:]
    out = "."
    if "--out" in args:
        i = args.index("--out"); out = args[i + 1]; args = args[:i] + args[i + 2:]
    for a in args:
        render(a, out)
