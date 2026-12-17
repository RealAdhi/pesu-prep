---
name: pesu-prep
description: Build exam-ready notes, trimmed slides, an MCQ/FAQ bank and a mock paper for a PES University course (ISA-1, ISA-2 or ESA) from a local folder of mixed material plus PESU Academy downloads. Use when the user says "pesu prep", "/pesu-prep", or asks to prepare a PES course/exam from a folder.
---

# Pesu Prep

Turn a messy folder of PES course material (slides, notes, question banks, Q&A, numericals sheets,
WhatsApp forwards, multiple versions of everything) plus everything on PESU Academy into:

```
<course folder>/FINAL/<EXAM>/
  Notes/    U<n>_Notes.pdf            (one per in-scope unit — the house style)
  Slides/   U<n>_Slides.pdf           (canonical version, trimmed, guide page + bookmarks)
  Practice/ MCQ_FAQ_Bank.pdf, Mock_<EXAM>.pdf, Mock_<EXAM>_Answers.pdf
  Source_Map.md
```

## Inputs (ask only for what is missing, in one AskUserQuestion)
- **Course folder path** on the user's computer (required).
- **Exam**: ISA-1, ISA-2 or ESA (required). Scope: ISA-1 → Units 1–2, ISA-2 → Units 3–4, ESA → all.
- Course name / code and the **syllabus text** (optional; if pasted, it is the coverage checklist).
- Whether to pull from PESU Academy (default: yes).

Do not ask about the ESA question pattern — see `references/exam-patterns.md`.

## Ground rules
- Output must look and read exactly like `assets/example_U*_Notes.body.html`. Read
  `references/notes-style.md` and one example **before writing any notes**.
- No study plans, battle plans or schedules — only content.
- **Copy, never move or delete** the user's files. Originals stay where they are.
- Notes are PDFs; the user does not edit them.
- Every number in the notes, MCQ bank and mock answers is checked in Python.
- Work through the phases below with a task list; keep chat narration minimal.

## Which environment
- **Claude desktop / claude.ai with computer access**: use the `device_*` tools named below.
- **Claude Code** (the folder is already on disk): skip the `device_*` calls. Read and list the
  folder directly, run the scripts with `python` from the skill folder, write outputs straight into
  `<course>/FINAL/<EXAM>/`, and skip `/mnt/user-data/outputs/`. Use `AskUserQuestion` for inputs.
- Needs on PATH: Python 3 with `pypdf`, poppler (`pdftotext`, `pdfinfo`), Chrome/Chromium; LibreOffice
  only for PPTX/DOCX. If something is missing, say which and how to install it, in one line.

## Phase 0 — Access
1. `device_request_folder_access` for the course folder (read/write). If PESU Academy is on, also the
   user's Downloads folder (read-only is enough). One request, both paths.
2. Create `<course>/_raw/pesu/` and `<course>/FINAL/<EXAM>/{Notes,Slides,Practice}` (via device_bash or
   by committing files there later).

## Phase 1 — PESU Academy (skip if declined or no browser)
Follow `references/pesu-academy.md`: user signs in, collect Slides/Notes/QB/Q&A/Assignments/FAQs/MCQs
for in-scope units (skip References), save on-page MCQs/FAQs as markdown, copy new Downloads files into
`_raw/pesu/`. Report any unit × tab that was empty or failed.

## Phase 2 — Gather
1. `device_list_dir` the course folder recursively. Ignore `FINAL/` and `_raw/inventory_text/`.
2. Stage everything relevant (PDF, PPTX, DOCX, images, markdown) in batches with `device_stage_files`
   (≤ 50 files / ≤ 500 MB per call).

## Phase 3 — Inventory & pick the right version
1. Run `python3 scripts/inventory.py <staged dirs/files> --text-dir /tmp/inv --out /tmp/inventory.md`.
2. Decide, per unit and per material type, which file is canonical:
   - **SUPERSET beats subset** (a deck containing every page of another plus more wins, even if older).
   - IDENTICAL → keep one.
   - Read the **session/year and course code inside** the file: material from an old offering
     (e.g. 2022, different code, different syllabus) is reference only — never the base for notes.
   - Prefer the current-session question banks/answers (they reveal what the professor asks).
   - Scanned PDFs (no text): render pages to PNG at ~60 dpi and read them as images; never skip silently.
   - Check every candidate against the syllabus; flag missing topics.
3. Write `Source_Map.md`: for each unit — slides used, notes/QB/Q&A/numericals used, files rejected and
   why (one line each), syllabus topics with no source.

## Phase 4 — Read
For each in-scope unit read, in this order: syllabus → QB + Q&A + numericals sheets (fully) →
slide text (use per-page titles to map topics → page ranges; open figure pages as images when a
diagram matters) → other notes for anything missing. Extract every numerical and MCQ.

## Phase 5 — Build
1. **Notes** — write `U<n>_Notes.body.html` per `references/notes-style.md`; render with
   `python3 scripts/build_notes.py <bodies> --out <outdir>`.
2. **Slides** — write a config JSON (canonical source, sections with ORIGINAL page ranges, priority
   3/2/1, short "how to read" notes, minutes so all units total roughly 1.5 h) and run
   `python3 scripts/build_slides.py config.json`. Known duplicated page blocks go in `drop_pages`.
   Check the printed dropped-page list: figure slides must survive.
3. **Practice** — `MCQ_FAQ_Bank.body.html` (all sources, deduplicated, unit → topic, answers + one-line
   why) and the mock paper + answer key per `references/exam-patterns.md`; render with build_notes.py.

## Phase 6 — Verify (do not skip)
- Re-run every numerical answer in Python; fix the notes if anything differs; flag answer-key errors.
- Render page 1 and two random pages of every PDF to PNG and look at them (layout, tables, boxes).
- Tick the syllabus checklist: every topic appears in the notes.
- Confirm slide guides list sensible page ranges.

## Phase 7 — Deliver
1. Copy outputs to `/mnt/user-data/outputs/` and `device_commit_files` them into
   `<course>/FINAL/<EXAM>/…` (≤ 25 MB per file: if a slide PDF is bigger, recompress with
   `gs -sDEVICE=pdfwrite -dPDFSETTINGS=/ebook` and check it still reads well).
2. `SendUserFile` the notes, MCQ bank and mock paper (display "attach") so they are on the phone too.
3. Reply briefly: where the folder is, which versions won and why (2–4 bullets), any answer-key errors
   found, any gaps (missing units/tabs). Nothing else.

## Files in this skill
- `scripts/inventory.py` — page-text inventory + duplicate/superset detection.
- `scripts/build_notes.py` — the fixed house CSS + HTML→PDF renderer (headless Chrome).
- `scripts/build_slides.py` — safe trimming, guide page, bookmarks.
- `references/notes-style.md` — the notes style contract.
- `references/exam-patterns.md` — ISA/ESA scope, ISA 40-mark pattern, mock paper rules.
- `references/pesu-academy.md` — browser, sign-in, navigation, Downloads handling.
- `assets/example_U1_Notes.body.html`, `assets/example_U2_Notes.body.html` — gold-standard examples
  (Image Processing, Dec 2026).
