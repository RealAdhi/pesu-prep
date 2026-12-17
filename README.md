# pesu-prep

A Claude skill that turns a messy folder of **PES University** course material into exam-ready study material for **ISA-1, ISA-2 or ESA**.

Give it your course folder (slides, notes, question banks, Q&A, numericals sheets, WhatsApp forwards, three versions of the same deck) and it builds:

```
<course folder>/FINAL/<EXAM>/
  Notes/     U1_Notes.pdf, U2_Notes.pdf ...   full study notes, one per unit, every QB numerical solved
  Slides/    U1_Slides.pdf ...                best slide version, duplicates removed, guide page + bookmarks
  Practice/  MCQ_FAQ_Bank.pdf                 every MCQ/FAQ, deduplicated, with answers
             Mock_<EXAM>.pdf + _Answers.pdf   a realistic mock paper and a full answer key
  Source_Map.md                               which file was used for what, and why others were rejected
```

| Notes page 1 | Notes page 2 |
|---|---|
| ![sample page 1](docs/sample-1.png) | ![sample page 2](docs/sample-2.png) |

## What it does well
- **Picks the right version.** Finds identical and superset decks, and spots old-session material (different year or course code) so it isn't used as the base.
- **Covers the syllabus.** Coverage = syllabus + slides + question bank. Gaps are flagged.
- **Checks the numbers.** Every numerical is re-computed in Python. Errors in official answer keys get a warning box.
- **Knows the exam pattern.** ISA-1 = Units 1–2, ISA-2 = Units 3–4, ESA = all. ISA mock follows the 40-mark pattern (16×1 + 4×2 MCQ, 4×4 subjective).
- **Can pull from PESU Academy.** With a browser connected, it collects slides, notes, QB, Q&A, assignments, FAQs and MCQs for the units in scope. **You sign in yourself**; it never sees or types your password.
- **Never touches your originals.** It copies, never moves or deletes.

## Install

### Claude Code
```
/plugin marketplace add RealAdhi/pesu-prep
/plugin install pesu-prep@pesu-prep
```

### Claude desktop / claude.ai
1. Download this repo as a ZIP (green **Code** button → Download ZIP).
2. Zip just the `skills/pesu-prep` folder.
3. Settings → Capabilities → Skills → **Upload skill**, and pick that zip.

### Manual (Claude Code, no marketplace)
Copy `skills/pesu-prep` into `~/.claude/skills/pesu-prep`.

## Use
Just ask:

> pesu prep my Image Processing folder for ISA-2: `D:\Sem5\ImageProcessing`

It asks once for anything missing (folder, exam, optional syllabus text, whether to use PESU Academy), then works through the phases on its own. Paste the syllabus if you have it: it becomes the coverage checklist.

## Requirements
The scripts run on your machine (Claude Code) or in Claude's sandbox (claude.ai). Locally you need:

| Tool | Why | Install |
|---|---|---|
| Python 3.9+ with `pypdf` | slide trimming | `pip install pypdf` |
| poppler (`pdftotext`, `pdfinfo`) | reading PDFs | Windows: `winget install oschwartz10612.Poppler` · Mac: `brew install poppler` · Linux: `apt install poppler-utils` |
| Chrome, Chromium or Edge | HTML → PDF | usually already installed |
| LibreOffice (optional) | reading PPTX/DOCX | libreoffice.org |

## What's inside
| Path | What |
|---|---|
| `skills/pesu-prep/SKILL.md` | the workflow Claude follows (phases 0–7) |
| `skills/pesu-prep/scripts/inventory.py` | page-text inventory + duplicate/superset detection |
| `skills/pesu-prep/scripts/build_notes.py` | house-style CSS + HTML → A4 PDF renderer |
| `skills/pesu-prep/scripts/build_slides.py` | safe slide trimming, guide page, bookmarks |
| `skills/pesu-prep/references/` | notes style contract, exam patterns, PESU Academy steps |
| `skills/pesu-prep/assets/` | two gold-standard example notes (Image Processing, Units 1–2) |

You can use the scripts on their own too:
```
python skills/pesu-prep/scripts/inventory.py <folder> --text-dir inv --out inventory.md
python skills/pesu-prep/scripts/build_notes.py U1_Notes.body.html --out out/
python skills/pesu-prep/scripts/build_slides.py config.json
```

## Notes
- Built for PES University's ISA/ESA format. Other universities: change `references/exam-patterns.md`.
- Study material from PESU Academy belongs to the university and your professors. Keep generated PDFs for personal study; don't repost course content publicly.
- Not affiliated with PES University.

## Contributing
Found a wrong exam pattern, a script bug, or a better notes style? Open an issue or a PR.

## License
MIT
