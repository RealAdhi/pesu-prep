# pesu-prep

A Claude skill that turns a PES University course folder into exam notes, trimmed slides, an MCQ/FAQ bank and a mock paper (ISA-1, ISA-2, ESA). The workflow is in `skills/pesu-prep/SKILL.md`. The scripts are in `skills/pesu-prep/scripts/`.

## Rules
- The user runs Windows + PowerShell 5.1. Never chain with `&&`. Use separate lines or `;`.
- Keep every file LF (`.gitattributes` enforces `eol=lf`).
- No AI attribution in commits: no `Co-Authored-By`, no session links, no "Generated with".
- Never commit course PDFs/PPTX/DOCX, generated outputs, or personal data (names, SRNs, emails). Check `git status` before every commit.
- Keep the notes CSS in `build_notes.py` unchanged. It is the house style. The two `assets/example_*.body.html` files set the standard.
- Ask before pushing.

## Requirements
Python 3 + `pypdf`, poppler (`pdftotext`, `pdfinfo`), Chrome or Edge. LibreOffice is optional (only for .pptx/.docx in `inventory.py`).

## Smoke test (run from the repo root; uses only repo files and writes to `_smoke/`, which is gitignored)
```powershell
python skills/pesu-prep/scripts/build_notes.py skills/pesu-prep/assets/example_U1_Notes.body.html skills/pesu-prep/assets/example_U2_Notes.body.html --out _smoke/notes
python skills/pesu-prep/scripts/inventory.py _smoke/notes --text-dir _smoke/inv --out _smoke/inventory.md
python skills/pesu-prep/scripts/build_slides.py tests/smoke_slides.json
python tests/make_trim_deck.py
python skills/pesu-prep/scripts/build_slides.py tests/trim_slides.json
python tests/check_smoke.py
```
Expected: two A4 PDFs (12 and 9 pages), an inventory with no version relationships, and `_smoke/slides/U1_Slides.pdf` with a guide page plus 12 pages and 3 bookmarks. `build_notes.py` leaves `*.full.html` next to the bodies. They are gitignored, but delete them anyway.

`check_smoke.py` asserts all of this, plus the trimming rules on a synthetic 9-page deck (pages 3, 7 and 9 must be dropped, both figure slides must stay). Add `--exact` on Linux to also check the notes page counts, which depend on DejaVu fonts. CI (`.github/workflows/smoke.yml`) runs everything on Ubuntu and on Windows PowerShell 5.1 for every push.
