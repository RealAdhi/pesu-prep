#!/usr/bin/env python3
"""Build _smoke/trim/deck.pdf: a 9-page synthetic deck that exercises every build_slides.py trimming rule.

Page 3 is an animation build-up of page 4, page 7 repeats page 2 exactly, page 9 is "Thank You".
Pages 5 and 6 are figure slides sharing only a title: they must survive.
Expected after trimming: pages 3, 7, 9 dropped.
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills" / "pesu-prep" / "scripts"))
from build_slides import print_pdf  # noqa: E402

L = "Lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt ut labore et dolore magna aliqua"
DIL = "<h1>Dilation</h1><p>Dilation grows foreground objects using a structuring element and the reflection of B over every pixel position in the image</p>"
PAGES = [
    "<h1>UE24CS343AB1 Image Processing</h1><p>Unit 3</p>",
    f"<h1>Erosion</h1><p>Erosion shrinks foreground objects. {L} alpha beta gamma.</p>",
    DIL,
    DIL + "<p>Formula: A dilated by B equals union of translations; extra point appended in the final build step</p>",
    "<h1>Opening</h1><div style='height:300px;background:#888'></div>",
    "<h1>Opening</h1><div style='height:300px;background:#444'></div>",
    f"<h1>Erosion</h1><p>Erosion shrinks foreground objects. {L} alpha beta gamma.</p>",
    "<h1>Closing</h1><p>Closing is dilation followed by erosion and fills small holes and gaps in contours while keeping shapes intact.</p>",
    "<h1>Thank You</h1>",
]

out = pathlib.Path("_smoke/trim"); out.mkdir(parents=True, exist_ok=True)
body = "".join(f"<section style='page-break-after:always'>{p}</section>" for p in PAGES)
html = out / "deck.html"
html.write_text("<!DOCTYPE html><html><head><meta charset='utf-8'><style>@page{size:A4 landscape;margin:10mm}"
                "body{font-family:sans-serif;font-size:18pt}</style></head><body>" + body + "</body></html>", encoding="utf-8")
print_pdf(html, out / "deck.pdf")
print(out / "deck.pdf")
