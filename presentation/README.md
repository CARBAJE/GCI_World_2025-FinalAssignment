# Beamer presentation: Customer retention at Company A

LaTeX Beamer source for the 15-slide final-assignment presentation. The authoritative specification is
[beamer_presentation_blueprint.md](beamer_presentation_blueprint.md) (unchanged); the notebook
`Final Assignment/retention_analysis.ipynb` (SHA-256 `04CDD0593C9C1F80CD329A33BD10D45530C8A1CFABCA61133F86D81BB0E46429`,
unchanged) is the source of truth for every number.

> **Status: source written, NOT compiled, rendered output NOT inspected.** No LaTeX distribution was available and none was
> installed or run (no `pdflatex`, `xelatex`, `lualatex` or `latexmk`). Everything below under "Static validation" is a
> text-level check, not evidence that the deck compiles or that slides fit. Treat the first compile as the real test.

## Project structure

```
presentation/
  main.tex                              the deck (15 frames, one per slide)
  references.bib                        verified / flagged references (keys used by \cit in main.tex)
  figures/                              10 vector PDFs (9 notebook figures; F21 is split in two)
  export_figures.py                     regenerates figures/ from the notebook's own plotting code
  static_checks.py                      the static checks reported below (no compilation)
  beamer_presentation_blueprint.md      specification (not modified)
  README.md                             this file
```

## Required LaTeX packages

All standard TeX Live / MiKTeX packages: `beamer` (class), `inputenc`, `fontenc`, `lmodern`, `microtype`, `graphicx`,
`booktabs`, `amsmath`, `xcolor`, `textcomp`, `tikz` (libraries `arrows.meta`, `positioning`, `shapes.geometric`, `fit`, `calc`),
`hyperref` (loaded by beamer too; used for `\url` and PDF metadata only). No `biblatex`, no custom theme, no external fonts.

## Recommended compiler and build instructions (for a future environment with LaTeX)

Use **pdfLaTeX** (TeX Live 2022 or newer, or Overleaf with the compiler set to pdfLaTeX). From `presentation/`:

```
pdflatex main.tex
pdflatex main.tex      # second run only to settle cross-references
```

`main.tex` does not use BibTeX: the reference list on slide 15 is hand-written so that it equals the Omnicampus
References field. `references.bib` documents the same nine entries and their verification status.

After the first compile, check: (1) exactly 15 pages; (2) PDF size at most 10 MB (the figures total about 0.4 MB);
(3) no `Overfull \vbox` warnings and no content running into the footer (slides 2, 6, 7, 8, 9, 11, 13 and 14 are the densest);
(4) no `Overfull \hbox` in the tables of slides 8, 10 and 13; (5) the TikZ diagrams on slides 2, 4, 7 and 14 are not clipped;
(6) rename the PDF to `<OmnicampusAccountName>.pdf`.

## Figure dependencies

`main.tex` includes `figures/*.pdf` through `\figfile{name}{width}`; each PDF was exported at exactly the width it is placed
at, so fonts are 8 to 8.5 pt at slide scale. Slide to figure map:

| Slide | File | Notebook figure (section, cell index at the hash above) | Size (cm) |
|---|---|---|---|
| 3 | `F01_bls_wireless_cpi.pdf` | F01 (§1.2, cell 8) | 8.4 x 5.0 |
| 5 | `F05_churn_by_quartile.pdf` | F05 (§4.4, cell 30) | 14.0 x 3.7 |
| 6 | `F10_missingness.pdf` | F10 (§6.2, cell 58) | 14.0 x 3.5 |
| 8 | `F16_feature_group_experiments.pdf` | F16 (§7.2, cell 103) | 8.4 x 5.0 |
| 9 | `F19_cv_paired_differences.pdf` | F19 (§7.5.7, cell 132) | 14.0 x 4.5 |
| 11 | `F21a_topdecile_precision.pdf`, `F21b_roc_curve.pdf` | F21 (§8.1, cell 150), bar and ROC panels | 4.5 x 3.6; 5.0 x 3.6 |
| 12 | `F22_risk_deciles.pdf`, `F24_segment_churn.pdf` | F22 (§9.1, cell 153); F24 (§9.6, cell 170), churn panel | 6.4 x 4.5; 7.4 x 4.5 |
| 13 | `F23_targeting_strategies.pdf` | F23 (§9.2, cell 158) | 8.6 x 4.6 |

Slides 2, 4, 7 and 14 use native TikZ (question-decision-metric chain, analytical workflow, model pipeline, retention
decision process); no raster images are used.

### How the figures were produced (and why no analysis changed)

`export_figures.py capture <scratch_dir>` executes an in-memory **copy** of the notebook from a fresh kernel with the
network blocked and pickles every matplotlib figure at `plt.show()`. The notebook file is not edited, and the notebook
writes no files, so no model artifact is touched. This replays the notebook's own code with its own seeds (it refits the
models exactly as the notebook does; nothing was changed, tuned or re-selected). `render <scratch_dir>` then:

1. checks that each replayed figure, rendered with the notebook's inline settings, is **pixel-identical** to the PNG stored
   in the notebook output (9 of 9 identical, maximum absolute difference 0);
2. restyles the pickled figure (size, font sizes, label wording, panel selection, palette) and asserts that every plotted
   quantity (line data, bar rectangles, scatter offsets, error-bar segments, axis limits) is unchanged
   (10 of 10 exports identical).

Notebook hash and the protected files were re-checked after the run (see the audit validation report).

### Documented visual relabelling (labels and formatting only; no numbers changed)

| Figure | Notebook wording | Slide wording | Reason |
|---|---|---|---|
| F16 | `B: + numerical candidates`, `C: + categorical candidates`, `D: + engineered candidates` | Numerical / Categorical / Engineered | B, C, D clash with Options B, C, N of the later comparison |
| F19 | `B: + usage_trend_ratio`, `C: + four engineered features`, `N: + permuted ratio (placebo)`; y labels repeat these | `B Usage trend`, `C Engineered`, `N Placebo` (single letters on the right panel); legend `Excluding potentially inactive` unchanged | space; A is the reference ("vs A") |
| F23 | `Random contact (expected)`, `Risk score only`, `Risk x monthly revenue` | Random / Risk only / Risk × revenue | space |
| F05, F22, F24, F21a | no value labels (F05 had `n=`) | percentage labels added above or inside bars, taken from the bar heights | readability |
| F01 | source footnote inside the figure | removed from the image; reproduced as a slide footnote with citation [2] | space; same text |
| F10 | suptitle, long block titles | suptitle removed; shorter panel titles; first `n=` label moved inside its bar | space |
| all | notebook green `#2b8a3e` (option C, threshold line) | navy (option C) and slate (dashed threshold) | one palette |
| F21 | three panels | ROC and top-10% bar only; precision-recall panel dropped (average precision is quoted in text) | space |
| F24 | two panels | churn-by-segment panel only; the share-of-customers panel is quoted in presenter notes | space |

## Citations

Keys used by `\cit{...}` / `\cits{...}{...}`: `companya_overview` [1], `bls_cpi_wireless` [2], `pedregosa2011` [3],
`sklearn_hgb` [4], `efron1993` [5], `nadeau2003` [6], `wilson1927` [7], `fleiss2003` [8], `ai_chat_history` [9].
The numbering is set by `\citeset` in `main.tex` and equals the order of the list on slide 15 and of `references.bib`.

Verification status (details in `references.bib`):

* Confirmed: [3] Pedregosa et al. (JMLR listing), [4] scikit-learn page, [5] Efron and Tibshirani (library catalogue records),
  [8] Fleiss, Levin and Paik (publisher page).
* Partly confirmed, **must be checked before submission**: [2] BLS (series page and API opened earlier; reuse terms unverified,
  HTTP 403), [6] Nadeau and Bengio (DOI confirmed; volume, issue and pages not seen), [7] Wilson (volume, issue and start page
  confirmed; end page 212 not seen), [1] Dataset Overview (supplied file; could not be re-opened by script).
* [9] is a placeholder: the AI chat-history URL was not supplied and must not be invented.

Not cited on purpose: World Bank, ITU, U.S. Census, OECD, CRTC, FCC pages and the sample decks (see the blueprint, Section 9).

## Unresolved placeholders (three, all author-supplied)

| Where | Placeholder |
|---|---|
| Slide 1 | `[AUTHOR NAME: to be supplied]` |
| Slide 1 | `[OMNICAMPUS ACCOUNT NAME: to be supplied]` (also the PDF file name) |
| Slide 15 and `references.bib` | `[CHAT-HISTORY URL: to be supplied by the author]` (also the Omnicampus References field) |

## Design decisions and deviations from the blueprint

* **Type sizes.** Text is 9 to 10 pt, table text 8.5 to 9 pt, nothing below 8 pt; titles 15 pt bold. The blueprint asked for
  13 to 14 pt body text, which does not fit a 160 mm wide frame with the required content; at 160 mm width, 9 pt corresponds
  to about 19 pt on a 13.33 in PowerPoint slide. TikZ node text is 8.5 pt (blueprint: 11 pt) for the same reason.
* **Slide titles** were shortened to fit two lines at 15 pt (for example slide 3: "US wireless prices fell 14.9% in a
  decade and have recently risen: context, not a cause"); the central message of each slide is unchanged.
* **Layout.** Title block (2 lines), thin rule, a row for the evidence strip and evidence tags, body, footer with source tag,
  five-stage tracker (Context, Data, Models, Evaluation, Business) and "n / 15". Evidence tags OBSERVED, VALIDATED, ASSUMED,
  UNVERIFIED are macros (`\tagobs`, `\tagval`, `\tagass`, `\tagunv`); the strip `\evstrip{k}` highlights Exploratory,
  Validation, Cross-validation or Held-out test.
* **Presenter notes** are `\note{...}` blocks after each frame. Beamer hides notes by default, so they add no pages; do not
  enable `show notes` for the submitted PDF.
* **Executive (plain-language) lines** are on slides 5 and 7; for the other slides the glosses are inside the text or in the
  notes to respect the word budget.
* **Held-out segment numbers** on slide 12 are given in text (not as second bars) because the notebook figure shows
  validation only.
* **Slide 4** replaces the blueprint's grey bracket by the line "Test-partition labels are not used in steps 1-6".
* **Wording rules kept:** Options B and C are "not demonstrated", never "rejected"; no causal wording about churn; scenario
  figures are tagged ASSUMED and described as scenario arithmetic; the 19-feature histogram gradient boosting model remains the
  selected headline model.

## Known limitations and unverified items

* **Layout is unverified.** Heights were budgeted by hand (about 60 mm of body per slide); no page has been rendered. The
  largest risks are text running into the footer on slides 2, 6, 8, 9, 11, 13 and 14. If a slide overflows, cut running text
  first (details are in the presenter notes), then reduce figure height by re-running `export_figures.py render` with a smaller
  `finish(...)` size.
* **Market analysis is limited** to one US BLS wireless price index (blueprint gap G1): no market size, growth or competition
  data were obtained and Company A's geography is unverified. The slide says so.
* Feature timing, the observation date, sample representativeness, the Dataset Overview wording and the README were not
  re-verified from the original Word files in this session (the README text was re-read from an earlier text extraction kept in
  `audit/scratch_refactor/_readme_full.txt`); no fairness audit exists.
* Matplotlib figures use DejaVu Sans while the slides use Latin Modern Sans; this is a small typographic mismatch.
* The deck has not been checked in PowerPoint-style viewers; hyperlinks are plain `\url` text.

## Static validation results (no compilation)

Produced by `python presentation/static_checks.py` (run from the project root) on the files in this folder:

| Check | Result |
|---|---|
| Exactly 15 frames; no agenda, divider, `\section` or appendix frame | pass (15) |
| All referenced figure files exist; no unused figure files | pass (10 files) |
| Relative paths only (no drive letters, `..` or absolute paths) | pass |
| Figure PDF page size equals the placement width (to 0.5 mm) and fits the 14 cm text width | pass |
| Balanced braces (comments removed) and balanced `\begin`/`\end` environments | pass |
| Package declarations for the commands used; only standard packages | pass |
| Citation keys: all `\cit` keys defined, all keys in `references.bib`, numbers 1 to 9 consecutive and in the order of slide 15 | pass |
| Placeholders | exactly the three listed above remain |
| Numeric tokens in the slide source versus the notebook text and outputs | every token found; a separate cell-level pass confirmed 27 key claims in their context |
| Forbidden wording ("rejected", "definitively", causal verbs, "production ready") | absent; "inferior" occurs only in "not shown to be inferior" |
| Explicit font sizes | minimum 8 pt |
| Model name, metric and score present as slide text | pass (slides 7 and 11) |

These checks do **not** show that the deck compiles, that tables and diagrams fit, or that the PDF is below the page and size
limits; they were not and cannot be run without a LaTeX installation.

## Submission checklist (open items)

1. Compile, inspect every slide, fix overflow.
2. Supply author name, Omnicampus account name (PDF file name) and the AI chat-history URL; update slide 1, slide 15,
   `references.bib` and the Omnicampus References field.
3. Verify references [2], [6] and [7] (and the Dataset Overview wording for [1]) against the original sources.
4. Decide whether the illustrative BLS-only market scope is acceptable (blueprint gap G1).
5. Confirm that the PDF has at most 15 pages and is at most 10 MB.
