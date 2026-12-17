#!/usr/bin/env python3
"""Assert the outputs of the smoke + trim runs. Usage: python tests/check_smoke.py [--exact]

--exact also checks the notes page counts (12 and 9), which only hold with DejaVu fonts (Linux).
"""
import pathlib, sys
from pypdf import PdfReader

S = pathlib.Path("_smoke")
fails = []
def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)

notes = {}
for name, want in (("example_U1_Notes", 12), ("example_U2_Notes", 9)):
    r = PdfReader(S / "notes" / f"{name}.pdf"); notes[name] = len(r.pages)
    box = r.pages[0].mediabox
    check(abs(float(box.width) - 595) < 2 and abs(float(box.height) - 842) < 2, f"{name} is A4")
    if "--exact" in sys.argv:
        check(len(r.pages) == want, f"{name} has {want} pages (got {len(r.pages)})")

inv = (S / "inventory.md").read_text(encoding="utf-8")
check(inv.count("Notes.pdf |") == 2, "inventory lists both notes PDFs")
rel = inv.split("# Version relationships", 1)[1]
check(not any(l.startswith("- ") for l in rel.splitlines()), "inventory finds no version relationships")

r = PdfReader(S / "slides" / "U1_Slides.pdf")
check(len(r.pages) == notes["example_U1_Notes"] + 1, f"U1_Slides = guide + {notes['example_U1_Notes']} pages (got {len(r.pages)})")
check(len(r.outline) == 3, f"U1_Slides has 3 bookmarks (got {len(r.outline)})")

r = PdfReader(S / "trim" / "out" / "U3_Slides.pdf")
texts = [(p.extract_text() or "") for p in r.pages]
check(len(r.pages) == 7, f"trim deck 9 -> guide + 6 pages (got {len(r.pages)})")
check(sum(t.lstrip().startswith("Opening") for t in texts) == 2, "both figure slides titled 'Opening' survive")
check(not any("Thank You" in t for t in texts[1:]), "'Thank You' page dropped")
check(sum("Erosion shrinks" in t for t in texts) == 1, "exact duplicate dropped")
check("<check escaping>" in texts[0], "guide text is HTML-escaped")
check([o.title for o in r.outline][1:] == ["★★★ Intro & erosion <check escaping>", "★★ Dilation & opening", "★ Closing"],
      "trim deck bookmarks")

sys.exit(f"{len(fails)} check(s) failed" if fails else 0)
