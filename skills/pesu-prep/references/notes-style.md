# Notes house style (the user asked for this exact style every time)

Two full examples live in `assets/example_U1_Notes.body.html` and `assets/example_U2_Notes.body.html`.
**Read one of them before writing any notes.** Match their density, structure, tone and box usage.
Render with `scripts/build_notes.py` — never restyle.

## What the notes are
- Real study content: definitions, intuition in one line, every formula, comparison tables, and
  **solved numericals**. A student should be able to score full marks from the notes alone.
- NOT a study plan, battle plan, schedule, "focus on X" list, or summary of what to read. The user
  explicitly hates that. No "Strategy" or "How to study" sections.
- One PDF per unit: `U<n>_Notes.pdf`. 9–14 A4 pages is the normal range.

## Skeleton of every unit file (body HTML only)
```html
<h1>Unit N — <syllabus unit title></h1>
<div class="sub">Built from <sources actually used> · <one line on coverage, e.g. "Every QB numerical type is solved below.">
</div>
<div class="toc">1. …<br>2. …<br>…</div>        <!-- 8–17 numbered sections, two columns -->
<h2>1. Section</h2> … <h3>Sub-topic</h3> …
…
<h2>N. Rapid-fire Numericals</h2>  (or for MCQ-heavy units: "MCQ One-liners (from QB answers)")
```
Sections follow the **syllabus order** for that unit (use the syllabus the user pastes, else the slide order).

## Building blocks (use these classes, nothing else)
| Element | Use for |
|---|---|
| `<div class="f">…</div>` | formulas / definitions to memorise (Unicode math: ∑ √ ≤ ⊖ ⊕ ∘ • ∩ ∪, `<sub>`, `<sup>`) |
| `<div class="ex"><b class="t">Title.</b> …</div>` | a worked example / solved QB numerical, with the steps and the **bold** final answer |
| `<div class="tip">…</div>` | exam-ready answer template, "which method when", comparison conclusions |
| `<div class="warn">…</div>` | traps, common mistakes, errors found in official answer keys |
| `<table>` with `<th>` | comparisons (A vs B, filter families, properties), symbol → meaning |
| `<table class="m">` | small matrices / images in numericals (one `<td>` per cell) |
| `<ul>/<ol>` | algorithm steps, property lists |

## Rules for content
1. **Coverage = syllabus ∪ slides ∪ question bank.** Every topic in the syllabus gets at least a definition
   and the formulas; every topic the QB asks about gets enough depth to answer it.
2. **Every numerical type in the QB / Q&A / numericals sheets is solved** in the notes, grouped under the
   relevant topic (e.g. a "Storage set" box listing 10 storage questions with answers). Put the QB question
   number in parentheses when it helps (Q34).
3. **Verify every number with Python** before writing it (DFTs, histogram tables, Huffman lengths, CNN
   parameter counts, morphology on matrices…). If an official answer key disagrees, write the correct
   value and add a `.warn` box saying the key has a typo.
4. State conventions when answers depend on them (which Laplacian kernel, zero padding, rounding,
   ln vs log10, 1 MB = 1024² B). Give both readings if the QB wording is ambiguous.
5. "Explain / design a pipeline" questions get a reusable `.ex` or `.tip` template (ordered steps +
   why the order + side effect of each step).
6. MCQ-heavy units end with a two-column table of one-liners: concept → the exact answer the key expects.
7. Use the professor's slide terminology and examples (the paper is set from them) and mention the
   slide's worked example with its numbers when it exists.
8. Keep wording tight: short sentences, bold the keyword, no fluff, no emojis.

## Extra files that use the same builder
- `MCQ_FAQ_Bank.body.html` — all MCQs and FAQs from every source, deduplicated, grouped by unit → topic.
  Each MCQ: question, options, **answer**, one-line why. Each FAQ: question + crisp model answer.
  Tag items that also appear in the QB with `(also QB Qn)`.
- `Mock_<exam>.body.html` and `Mock_<exam>_Answers.body.html` — see `exam-patterns.md`.
- `Source_Map.md` (plain markdown, not rendered) — which file was used for what and why others were rejected.
