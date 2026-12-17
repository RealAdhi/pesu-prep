# PES University exam patterns (as told by the user)

## Scope by exam
| Exam | Units covered |
|---|---|
| ISA-1 | Unit 1 and Unit 2 only |
| ISA-2 | Unit 3 and Unit 4 only |
| ESA | All units of the course (usually 4; some courses have 5) |

Notes and slides are built **only for the units in scope**.

## ISA (40 marks) — fixed
| Part | Count × marks | Total |
|---|---|---|
| MCQ (1 mark) | 16 × 1 | 16 |
| MCQ (2 mark, usually a small numerical or two-step reasoning) | 4 × 2 | 8 |
| Subjective | 4 × 4 | 16 |
| **Total** | | **40** |

Papers are "conceptually applied with easy theory": easy numericals, model numericals, scenario
questions ("a satellite image has … which filter and why").

## ESA — all subjective
The structure varies by subject (4×3, 4×4, 5 questions…). Do not try to predict it and do not ask
the user about it. Rule of thumb: one main question per unit; its sub-questions come from different
parts of that unit. If previous-year ESA papers are among the materials, copy their structure.
Otherwise use: one question per unit, 3–4 sub-parts, marks per part 4–8, total matching the usual
100-mark paper.

## Mock paper (build for every exam)
Two PDFs via `scripts/build_notes.py`:
- `Mock_<exam>.pdf` — the paper only, realistic header (course name/code, exam, max marks, duration),
  questions in exam order, marks on the right (`<span class="marks">[4]</span>`), MCQ options as
  `<div class="opts">(a) … (b) … (c) … (d) …</div>`.
- `Mock_<exam>_Answers.pdf` — full answer key: MCQ letter + one-line reason; subjective answers written
  the way a full-marks answer should look (definition → formula → steps/diagram description → final
  answer), with marks split noted.

How to write it:
- Spread questions across every in-scope unit and its major topics in proportion to slide/QB weight.
- Mirror the style of the QB (application scenarios + easy numericals), but **do not copy QB questions
  verbatim** — change numbers/scenarios so it tests the same skill. Up to ~25% may be lightly modified
  QB items if the QB is clearly the professor's pool.
- Numbers must be clean and verified in Python.
- ISA: 16 one-mark MCQs, 4 two-mark MCQs, 4 four-mark subjective (two per unit).
- ESA: per the rule above.
