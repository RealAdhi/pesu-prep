#!/usr/bin/env python3
"""Build one trimmed, bookmarked slide PDF per unit with a "slide guide" first page.

Usage:
  python3 build_slides.py <config.json>

config.json:
{
  "course": "Image Processing (UE24CS343AB1)",
  "out_dir": "/abs/path/FINAL/ISA-2/Slides",
  "units": [
    {
      "unit": 3,
      "title": "Unit 3 — Morphology, Segmentation & Colour",
      "source": "/abs/path/to/canonical_u3.pdf",      # the version chosen in Phase 3
      "drop_pages": [148, 149],                        # optional: forced drops (known duplicate blocks), ORIGINAL numbering
      "minutes": 25,                                   # suggested reading time
      "sections": [                                    # ORIGINAL page numbers of the source deck
        {"start": 1, "end": 40, "topic": "Erosion, dilation, opening, closing", "priority": 3, "note": "hand-trace one each"},
        {"start": 99, "end": 113, "topic": "Segmentation intro", "priority": 1, "note": "definitions only"}
      ]
    }
  ]
}
priority: 3 = Read properly, 2 = Glance, 1 = Flip fast, 0 = removed/duplicate (hidden from bookmarks).

Trimming rules (learned the hard way — do not loosen them):
  * drop "Thank You" pages;
  * drop a page as an exact duplicate ONLY if it has > 150 chars of text and the same text appeared earlier
    (figure slides often share just a title — they must survive);
  * drop an animation build-up page ONLY if it has >= 15 distinct words, all of them are on the next page,
    and the next page is longer;
  * never drop a page just because its title repeats.
"""
import html, json, re, sys, subprocess, pathlib, shutil
from pypdf import PdfReader, PdfWriter

def norm(t): return re.sub(r"\s+", " ", t).strip()
def words(s): return set(re.findall(r"\w+", s.lower()))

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
    sys.exit("No Chrome/Chromium found.")

def print_pdf(html_path, out):
    """Print an HTML file to PDF with headless Chrome; exit loudly if no PDF comes out."""
    out = pathlib.Path(out)
    out.unlink(missing_ok=True)
    r = subprocess.run([chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={out.resolve()}", pathlib.Path(html_path).resolve().as_uri()],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
    if not out.exists() or out.stat().st_size == 0:
        sys.exit(f"Chrome did not produce {out} (exit {r.returncode}).\n{(r.stderr or '').strip()[-800:]}")

def keep_pages(n, texts, force):
    drop, seen = set(), set()
    for i, p in enumerate(texts):
        pg = i + 1
        if pg in force:
            drop.add(pg); continue
        if p.lower().startswith("thank you") and len(p) < 120:
            drop.add(pg); continue
        if len(p) > 150 and p in seen:
            drop.add(pg); continue
        seen.add(p)
        if i + 1 < n:
            w, nx = words(p), words(texts[i + 1])
            if len(w) >= 15 and w <= nx and len(nx) > len(w) and len(texts[i + 1]) > len(p):
                drop.add(pg)
    return [p for p in range(1, n + 1) if p not in drop]

def guide_html(course, u, rows, total, orig):
    star = {3: "★★★", 2: "★★", 1: "★", 0: ""}
    lab = {3: "Read properly", 2: "Glance", 1: "Flip fast", 0: ""}
    esc = html.escape
    tr = "".join(f"<tr class='p{p}'><td>{a}–{b}</td><td>{star[p]} {lab[p]}</td><td>{esc(t)}</td><td>{esc(note)}</td></tr>"
                 for a, b, t, p, note in rows)
    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'><style>
@page{{size:A4 landscape;margin:12mm}} body{{font-family:'DejaVu Sans',sans-serif;font-size:10.5pt;color:#1b1b1b}}
h1{{color:#12355b;font-size:19pt;margin:0}} .s{{color:#555;margin:3px 0 10px}}
table{{border-collapse:collapse;width:100%}} th,td{{border:1px solid #b9c4d0;padding:4px 7px;text-align:left;vertical-align:top}}
th{{background:#12355b;color:#fff}} tr.p3 td:nth-child(2){{color:#a40000;font-weight:bold}} tr.p2 td:nth-child(2){{color:#8a5a00;font-weight:bold}}
tr.p1 td{{color:#666}} td:first-child{{white-space:nowrap;font-weight:bold}}</style></head><body>
<h1>{esc(u['title'])} — Slide guide</h1>
<div class='s'>{esc(course)}. Page numbers are the page numbers of THIS PDF (this guide is page 1). {total} slide pages, cut down from {orig}
by removing duplicate slides, animation build-ups and "Thank You" pages. Suggested time: ~{u.get('minutes', 20)} min.
The notes file for this unit has every formula and solved numerical — the slides are for pictures and the professor's framing.</div>
<table><tr><th>Pages</th><th>Priority</th><th>Topic</th><th>How to read</th></tr>{tr}</table></body></html>"""

def build(cfg, u):
    src = u["source"]
    r = PdfReader(src); n = len(r.pages)
    txt = subprocess.run(["pdftotext", "-layout", src, "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    texts = [norm(t) for t in txt.split("\f")][:n]
    texts += [""] * (n - len(texts))
    keep = keep_pages(n, texts, set(u.get("drop_pages", [])))
    newpos = {p: i + 2 for i, p in enumerate(keep)}
    rows = []
    for s in u["sections"]:
        ks = [newpos[p] for p in range(s["start"], s["end"] + 1) if p in newpos]
        if ks and s.get("priority", 2) > 0:
            rows.append((min(ks), max(ks), s["topic"], s.get("priority", 2), s.get("note", "")))
    out_dir = pathlib.Path(cfg["out_dir"]); out_dir.mkdir(parents=True, exist_ok=True)
    h = out_dir / f".guide_u{u['unit']}.html"
    h.write_text(guide_html(cfg.get("course", ""), u, rows, len(keep), n), encoding="utf-8")
    gp = out_dir / f".guide_u{u['unit']}.pdf"
    print_pdf(h, gp)
    w = PdfWriter()
    for pg in PdfReader(str(gp)).pages:
        w.add_page(pg)
    for p in keep:
        w.add_page(r.pages[p - 1])
    w.add_outline_item("Slide guide (start here)", 0)
    for a, b, t, pr, note in rows:
        w.add_outline_item("★" * pr + " " + t[:80], a - 1)
    try:
        w.compress_identical_objects(remove_duplicates=True, remove_unreferenced=True)
    except TypeError:
        w.compress_identical_objects(remove_identicals=True, remove_orphans=True)
    out = out_dir / f"U{u['unit']}_Slides.pdf"
    with open(out, "wb") as f:
        w.write(f)
    h.unlink(missing_ok=True); gp.unlink(missing_ok=True)
    dropped = [p for p in range(1, n + 1) if p not in keep]
    print(f"U{u['unit']}: {n} -> {len(keep)} pages -> {out}\n   dropped (original numbering): {dropped}")

if __name__ == "__main__":
    cfg = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    for u in cfg["units"]:
        build(cfg, u)
