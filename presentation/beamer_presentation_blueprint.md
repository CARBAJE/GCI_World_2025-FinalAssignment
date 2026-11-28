# Beamer presentation blueprint: Customer retention at Company A

**Status:** authoritative specification for the later LaTeX Beamer implementation (P4). No `.tex` file, figure export or other presentation file exists yet; none was created with this blueprint.
**Written:** 2026-11-27 (evening session). **Notebook of record:** `Final Assignment/retention_analysis.ipynb`, SHA-256 `04CDD0593C9C1F80CD329A33BD10D45530C8A1CFABCA61133F86D81BB0E46429` (180 cells). If this hash differs when the deck is built, re-verify every number in Section 8 before use.
**Deadline:** 2026-11-28 11:30 UTC (Omnicampus). **Submission file:** a PDF of at most 15 slides and at most 10 MB.

---

## 0. How to use this document (for the building agent)

1. Read this file completely, then `AGENTS.md`, `.github/copilot-instructions.md` and `audit/project_state.md` (project rules: evidence-based claims, no causal claims, approval before major changes, audit trail).
2. The notebook is the source of truth for every analytical number; Section 8 lists each number with its notebook location. Never type a number that is not in Section 8 or in the notebook output.
3. This file is the source of truth for presentation structure, design and wording. Where it says "needs approval", ask the user before acting.
4. Build order: (a) export figures per Section 6, (b) write `presentation/main.tex` following Sections 3 and 5, (c) compile, (d) run the checklist in Section 10, (e) record the work in `audit/` (project_state, decision_log, validation_report).
5. Do not describe the rejected feature configurations as inferior; the notebook concludes only that their benefit was **not demonstrated**.
6. Two submission items are unknown and must not be invented: the Omnicampus account name (file name) and the Copilot chat-history URL (P5). Use the placeholders in Section 9.

---

## 1. Assignment requirements (source: `Final Assignment/README.docx`)

`README.docx` could not be opened by script in this session (operating-system `PermissionError`; one attempt, not retried). The requirements below come from the earlier complete extraction of the README text, preserved in the session tool output. **Re-verify against the document before submission.**

| # | Requirement (README wording, condensed) | Slide(s) meeting it |
|---|---|---|
| R1 | Move beyond technical reporting; form a clear business proposal driven by insights from the data | 2, 12–14 |
| R2 | Base the proposal on actual EDA, highlighting client-specific challenges | 5, 6 |
| R3 | Build and report at least one ML or statistical model; **explicitly write model name, evaluation metric and score in the slide text** (figures alone are not enough) | 7, 10, 11 |
| R4 | Explain how the model's quantitative insights inform the proposal | 11–14 |
| R5 | Use external sources (data, reports, papers) and conduct market analysis; cite sources clearly | 3, 15 (see gap G1 in Section 10) |
| R6 | Understandable to client executives with no ML background | all (plain-language lines, Section 3.6) |
| R7 | Use multiple data visualizations, not just raw numbers | 3, 5, 6, 8, 9, 11, 12, 13 |
| R8 | Logical consistency from analysis through proposal | Section 4 narrative arc |
| R9 | Quantify impact (revenue lift, cost savings, risk reduction) and state assumptions | 13, 14 (labelled ASSUMED) |
| R10 | Cite all external data, methods, figures or text on the slides (footnote or tag) and in the reference list; the list must match the citations on the slides | 15 and per-slide citations |
| R11 | At most 15 slides including title, dividers and references; PDF; at most 10 MB; file named after the Omnicampus account | Section 3.1, 9 |
| R12 | If generative AI was used, paste the chat-history URL in the references field | Section 9 (P5, URL pending) |
| R13 | Justify the target variable from EDA and market context | 2 |
| R14 | Notebook with reproducible analysis submitted separately | out of scope (exists) |

Course hints used for design (from the README, section 7-2, and the supplied *Practical Guide & Examples* PDF): translate methods into plain language; use conceptual diagrams; give every slide a clear title and message; design each chart with purpose (colors, legends, units); balance the number of figures; show "from model to money" with assumptions and a pilot (A/B) before rollout.

---

## 2. Review of the two sample decks (design inspiration only)

**Method and limits.** `Sample Slides from Past Outstanding Students/Sample1.pptx` and `Sample2.pptx` were analyzed from the file XML (slide size, theme, fonts, colors, word counts, shapes, embedded images) and from the largest embedded images. They were **not rendered** (no PowerPoint renderer is available), so layout judgements below are inferred and approximate. Content, numbers and layouts must not be copied.

| Dimension | Sample1 (15 slides; 4:3, 10 × 7.5 in) | Sample2 (12 slides; 16:9) |
|---|---|---|
| Narrative structure | Industry situation → data → visualization → model → important features → two business proposals → revenue impact → long-term support → quotation. Repeated agenda slides act as dividers | Assumed scenario → proposal for a new AI business → system overview → three numbered use cases with simulations → quotation |
| Slide composition | About 88 words per slide on average (range 19–147); mostly images with short text boxes | About 205 words per slide on average (range 16–413); text-heavy with many shapes |
| Typography | Mixed families (Microsoft JhengHei, Arial, Calibri); sizes mostly 11–18 pt | Calibri and Arial; many small sizes (5–6 pt appear), body 12–14 pt |
| Color palette | Office-default blues (4472C4, DAE3F3), grey, one orange accent (ED7D31) | Navy (001F5F, 002060, 2E528F), black text, red (FF0000) emphasis |
| Chart presentation | Tables and charts pasted as pictures (one is a raw dataframe screenshot); decorative chalk-arrow background image | Pictures; one slide combines a table, graphic frame and four images |
| Diagram design | Boxes and arrows built from many native shapes | Boxes and arrows from many shapes; cartoon illustrations |
| Information density | Moderate | Very high on several slides |
| Business storytelling | Clear: problem → proposal → revenue impact → commercial offer | Strong: explicit assumptions and numbered use cases with simulated revenue |
| Academic explanation | Light; methods summarized | Light; claims supported by a simulation slide |
| Strengths | Clear sections; business-first ending; visual support | Explicit assumptions; use-case structure; quantified simulations; 16:9 |
| Weaknesses | 4:3 format; dataframe screenshots; decorative imagery; mixed fonts; repeated agenda slides consume the slide budget | Text density; stock photos and cartoons (decorative); red emphasis; tiny fonts; limited methodological transparency |

**Adopt:** the business-first storyline and the explicit assumptions of Sample2; the visual clarity and moderate density of Sample1; a closing commercial/recommendation slide. **Avoid:** screenshots of raw tables, stock or cartoon imagery, repeated agenda slides, text blocks above about 80 words, mixed fonts, saturated colors. **Add (our differentiator):** methodological rigor: evidence tiers, uncertainty intervals and a negative control, which neither sample shows.

---

## 3. Design system (LaTeX Beamer)

### 3.1 Document setup
- `\documentclass[aspectratio=169,11pt]{beamer}` (slide size 160 mm × 90 mm). **pdfLaTeX** with standard TeX Live/MiKTeX packages; no Beamer theme package beyond a custom minimal template. No LaTeX toolchain exists on this machine, so compilation was **not tested** here; compile on a machine or service (for example Overleaf) with TeX Live 2022 or newer.
- Packages (all standard): `inputenc/fontenc[T1]`, `lmodern`, `microtype`, `graphicx`, `booktabs`, `tikz` (libraries `arrows.meta, positioning, shapes.geometric, fit, calc`), `amsmath`, `xcolor`, `hyperref` (URLs only, `hidelinks`), `textcomp`. Avoid `biblatex`; write the reference list by hand (Slide 15) to keep it identical to the Omnicampus list.
- `\setbeamertemplate{navigation symbols}{}`; no frame numbers on the title slide; slide number "n / 15" at bottom right.
- Output name: `<OmnicampusAccountName>.pdf` (account name unknown; see Section 9). Keep the PDF under 10 MB (PNG figures at 300 dpi and at most about 12 figures should stay well below this; check after compiling).

### 3.2 Palette (muted; matches the notebook figures)
| Role | Name | Hex |
|---|---|---|
| Primary / titles | Navy | `#1F3A5F` |
| Secondary / data | Steel blue (same blue as the notebook figures) | `#477D95` |
| Accent (one use per slide at most) | Muted orange (notebook accent) | `#DB8850` |
| Body text | Charcoal | `#2B2F36` |
| Secondary text, rules | Slate grey / light grey | `#5B6470` / `#E3E6EA` |
| Background | White (matches the white figure backgrounds; avoids halos) | `#FFFFFF` |

Contrast: navy and charcoal on white exceed 7:1. Do not use gradients, shadows, or more than three hues on a slide.

### 3.3 Typography
Latin Modern Sans (`\usepackage{lmodern}` with `\renewcommand{\familydefault}{\sfdefault}`) for all text; math in Latin Modern Math. Sizes: frame title 20 pt (navy, bold, at most two lines, written as a sentence stating the message); body 13–14 pt; table text 11–12 pt; footnotes and citations 8–9 pt (never below 8 pt). Mathematical notation: `$\mathrm{Precision@10\%}$`, `$p$`, `$\Delta$`, `$\rho$`; define each symbol in words on first use.

### 3.4 Layout grid and slide template
- Margins 10 mm; title block at the top (navy, with a thin light-grey rule below); content area split 2:3 or 3:2 when a figure is used; one idea per slide.
- **Footer strip (replaces section-divider slides):** a small progress tracker with five labelled segments, the current one in navy and the others in light grey: *Context · Data · Models · Evaluation · Business*. Left: a short source tag (for example "Source: notebook §8"). Right: slide number.
- **Evidence tag** (top right of every slide that states results): one of four small rounded labels, 8 pt capitals: **OBSERVED** (steel blue), **VALIDATED** (navy), **ASSUMED** (orange), **UNVERIFIED** (grey outline). Where a slide mixes tiers, tag the specific callout rather than the whole slide. On model-selection slides use the tier names of notebook §7.6 in a one-line "evidence strip": *Exploratory → Validation → Cross-validation → Held-out test*; business assumptions are always tagged ASSUMED.
- Word budget: at most about 80 words of running text per slide (excluding figure, table and footnote text). Sample1 averages 88 and Sample2 about 205 words; we target the lower end.
- **Executive line:** every slide with technical content carries one plain-language sentence in italics (for example: "Precision@10% is the share of contacted customers who actually churn").

### 3.5 Figure policy
- Use the validated notebook figures (Section 6). Their plotted values must not change. The notebook figures were authored for a notebook screen (about 100 dpi, 8–15 in wide); on a 160 mm slide their text would shrink to roughly 4–5 pt and be unreadable. Therefore the build must **re-render selected figures with the identical plotting code** at slide size (formatting only: figure size, font sizes, label wording, 300 dpi), through an export script, **after the user approves this step**. If not approved, insert the original PNGs full-width and split multi-panel figures into separate frames (not recommended).
- Slide-export formatting rules: figure width equals its placement width (full text width 14 cm = 5.5 in; half width about 6.8 cm = 2.7 in); minimum rendered text 8 pt; axis labels with units; colors from Section 3.2; no figure titles inside the image when the slide title already states the message (keep a short axis-based caption); source line retained where the notebook figure has one (BLS chart).
- Verification that no data change: for every re-rendered figure, the export script must assert that the plotted arrays (heights, line y-values, interval ends) equal those of the notebook figure and print a one-line confirmation; record the check in `audit/validation_report.md`.
- Tables: `booktabs` only (`\toprule`, `\midrule`, `\bottomrule`), no vertical rules, three significant decimals or as in the notebook output; numbers right-aligned.

### 3.6 Language
Professional academic English; short declarative sentences; avoid ML jargon without a plain-language gloss (precision@10%, ROC AUC, cross-validation, placebo are each glossed once). No unsupported claims; no causal wording ("drives", "causes", "leads to") about churn; use "is associated with".

### 3.7 TikZ diagrams (three, built natively, not images)
1. **Analytical workflow** (Slide 4): left-to-right chain of rounded rectangles (navy outline, white fill): *Data (2 tables, 100,000 customers) → Stratified split 60/20/20 (seed 42) → EDA and preprocessing (training only) → Feature assessment → Model development and selection (validation) → Robustness check (training-only CV) → Held-out test (once) → Business analysis*. A grey bracket under the first six boxes reads "Labels of the test partition unused until the end".
2. **Model pipeline** (Slide 7, small): *Raw features → median imputation + missingness indicators → histogram gradient boosting → risk score → top 10% contact list*, with a note "fitted on training data only".
3. **Retention decision process** (Slide 14): *Score customers → rank → choose objective (risk-only, or risk × revenue) → outreach offer → randomized pilot with no-contact control → compare measured retention with break-even → scale or stop*; the pilot and break-even boxes use the orange accent; the "measured retention" step is tagged UNVERIFIED (not yet measured).
Keep node text at 11 pt or larger and use `\node[draw=navy, rounded corners=2pt, minimum height=9mm, align=center]` style; arrows `-{Stealth}` in slate grey.

---

## 4. Narrative arc (one message per slide)

**Storyline in one paragraph.** Company A cannot contact every customer, so the question is whom to contact first (S2). Market context is illustrative only (S3). The data and workflow are reproducible and keep test data untouched (S4). The data show real but modest associations with churn (S5) and informative missingness (S6). A gradient-boosting ranker beats a linear benchmark in the top decile (S7); additional features were tested under pre-specified rules and a cross-validation with a placebo, and the validated baseline was retained, with the benefit of alternatives not demonstrated (S8–S10). On held-out data the top 10% holds 78% churners (S11). Churn tracks risk, not revenue (S12); value-weighting changes who is contacted and what a campaign could be worth under stated assumptions (S13); a randomized pilot is needed to learn whether outreach retains customers (S14).

**Evidence discipline (must be visible on the slides).**
| Kind | Where it appears | How it is labelled |
|---|---|---|
| Exploratory findings | S5, S6, S8 (screens, validation-set comparisons) | OBSERVED / "Exploratory" in the evidence strip |
| Validation evidence | S7, S8, S10 | VALIDATED + "Validation" |
| Cross-validation robustness | S9, S10 | VALIDATED (robustness) + "Cross-validation"; say "not independent confirmation" |
| Held-out test | S11 | VALIDATED + "Held-out test (used once)" |
| Hypothetical business scenarios | S13, S14 | ASSUMED, with the assumptions listed |
| Unverified assumptions | S2, S3, S14 | UNVERIFIED (feature timing, observation date, representativeness, treatment effect) |

---

## 5. Slide-by-slide blueprint (15 slides)

Slide count: 15 (title 1, content 13, references 1; no divider slides, no agenda slide: the footer tracker provides orientation). Notebook references use section numbers (stable) and cell indices as of the hash above (0-based; they shift if cells are added).

### Slide 1

**SLIDE TITLE:** Prioritizing Customer Retention at Company A: A Risk-Based Outreach Proposal
**CENTRAL MESSAGE:** A churn-ranking model can concentrate churners in a small contact list; whether outreach retains customers must be tested in a controlled pilot.
**ACADEMIC OBJECTIVE:** State the problem, the method and the epistemic stance (evidence tiers) up front.
**CONTENT:** Title; subtitle "Churn prediction, model selection and a controlled-pilot recommendation"; author and Omnicampus account (placeholder); course "GCI World 2026 September, Final Assignment"; date. One line: "All results come from a reproducible notebook; held-out data were used once."
**KEY QUANTITATIVE EVIDENCE:** none on the slide.
**RECOMMENDED VISUALIZATION:** none (no decorative imagery).
**SOURCE NOTEBOOK SECTION:** whole notebook.
**REQUIRED CITATIONS:** none.
**LATEX BEAMER DESIGN NOTES:** `\titlepage` replacement: navy title 28 pt left-aligned, thin steel-blue rule, no logo, no footer tracker.
**PRESENTER NOTES (about 30 s):** Introduce the client problem in one sentence and the structure: context, data, models, evaluation, business. Mention that every result is labelled by its strength of evidence.

### Slide 2

**SLIDE TITLE:** Company A needs to decide whom to contact first, and churn risk can guide a capacity-limited effort
**CENTRAL MESSAGE:** The practical problem is prioritization under a limited contact budget; churn is the best-supported target in the supplied data.
**ACADEMIC OBJECTIVE:** Define the business objective, decision, target and metric, and justify the target from the data (README R13).
**CONTENT:** (a) Problem: a retention team can contact only part of the customer base; the working assumption is 10% (hypothetical, ASSUMED). (b) Decision: a ranked list, not an automatic offer. (c) Target: `churn` = customer left 31–60 days after an observation date (Dataset Overview). (d) Why churn: documented, binary, time-windowed; the data contain no offers, contact history, responses or margins, so offer response or lifetime value cannot be modelled. (e) Metric: precision@10% (share of contacted customers who churn) because it matches the decision. Right column: three stacked boxes *Question → Decision → Metric*.
**KEY QUANTITATIVE EVIDENCE:** 100,000 customers; 49.56% carry the churn label (OBSERVED in this extract; representativeness UNVERIFIED); capacity 10% (ASSUMED).
**RECOMMENDED VISUALIZATION:** TikZ three-box chain (simple, native). No notebook figure.
**SOURCE NOTEBOOK SECTION:** §1, §1.3, §3.
**REQUIRED CITATIONS:** [1] Dataset Overview (target definition).
**LATEX BEAMER DESIGN NOTES:** Two columns 55/45; legend of the four evidence tags in small type at the bottom ("How to read the tags").
**PRESENTER NOTES (about 60 s):** Stress that prediction ranks risk; it does not tell who is persuadable. Say that 49.6% prevalence is unusual and may reflect sampling; do not extrapolate absolute rates.

### Slide 3

**SLIDE TITLE:** US wireless prices fell 14.9% over the decade and have recently turned up: market context, not a cause of churn
**CENTRAL MESSAGE:** The only verified external series gives illustrative market context; it cannot explain Company A's churn.
**ACADEMIC OBJECTIVE:** Present the market analysis honestly, with provenance, definitions and limits (README R5).
**CONTENT:** Left: BLS chart. Right (3 bullets): what it shows (index level and 12-month change); what it suggests (step-like decline, partial reversal; price room for competition is background only); what it cannot show (US national series; Company A's geography is unverified; not joined to any customer; no causal claim). Footnote: reuse terms of the BLS data are unverified; the snapshot stays inside the project.
**KEY QUANTITATIVE EVIDENCE:** index 55.850 (Jan 2016) to 47.525 (Oct 2026), −14.9%; lowest 44.678 (Jun 2026); 12-month change +3.0% in Oct 2026 versus −2.1% a year earlier; 130 monthly observations (OBSERVED, market level).
**RECOMMENDED VISUALIZATION:** F01 (notebook §1.2, cell 8): two-panel line plus bars. Question: how have wireless price levels moved? Appropriate: time series with explicit dates and annotations. Formatting: re-render at about 6.8 cm × 6.5 cm or place full height on the left; keep the embedded source line; relabel nothing. Values unchanged (verified against the snapshot in the notebook).
**SOURCE NOTEBOOK SECTION:** §1.1, §1.2.
**REQUIRED CITATIONS:** [2] BLS series CUUR0000SEED03 and API.
**LATEX BEAMER DESIGN NOTES:** Tag OBSERVED and UNVERIFIED (geography). The grey "limits" box uses a light-grey fill without border.
**PRESENTER NOTES (about 60 s):** Say plainly that market size, growth and competition data were not obtained (gap G1); this slide is context only. Avoid any statement that prices drive churn.

### Slide 4

**SLIDE TITLE:** A reproducible workflow keeps the held-out data untouched until the final evaluation
**CENTRAL MESSAGE:** The analysis is structured so that selection and testing never mix.
**ACADEMIC OBJECTIVE:** Explain data, partitions and workflow so that results can be interpreted as evidence of a given strength.
**CONTENT:** Top: TikZ workflow (Section 3.7, diagram 1). Bottom-left mini table (booktabs): customers 100,000; tables 2 (`Client.csv`, `Record.csv`, joined one-to-one on `Customer_ID`); predictor columns 98; baseline features 19; partitions 60,000 / 20,000 / 20,000 (stratified, seed 42). Bottom-right "Known data limits": observation date and feature windows undocumented; three columns documented only as "NaN"; Company A anonymous and geography unverified.
**KEY QUANTITATIVE EVIDENCE:** as above (OBSERVED); partition churn rates 49.56% in each partition (§5).
**RECOMMENDED VISUALIZATION:** TikZ workflow; table.
**SOURCE NOTEBOOK SECTION:** §3, §5, §6.8, §7.
**REQUIRED CITATIONS:** [1] Dataset Overview.
**LATEX BEAMER DESIGN NOTES:** Workflow nodes numbered 1–8 (small numerals); the "test used once" node uses the navy fill with white text; no other colors.
**PRESENTER NOTES (about 60 s):** Walk through the chain; stress that the test partition is touched only in step 7 and that all outcome-informed exploration uses training data.

### Slide 5

**SLIDE TITLE:** Churn is higher for older equipment and for declining usage, but no single variable separates churners strongly
**CENTRAL MESSAGE:** The data show real but modest associations, which motivates a multi-feature ranking model.
**ACADEMIC OBJECTIVE:** Present EDA findings with quantitative evidence, implication and business relevance (README R2).
**CONTENT:** Left: figure. Right: three short statements: (1) churn rises from 40.8% to 56.2% across equipment-age quartiles; (2) it falls from 53.7% to 46.3% across usage-change quartiles; (3) strongest single-variable signal is equipment age (univariate AUC 0.575, where 0.5 means no association). Business reading: older handsets and shrinking usage are over-represented among churners, a hint for outreach design; association, not evidence that replacing a handset reduces churn.
**KEY QUANTITATIVE EVIDENCE:** quartile churn rates 40.8 / 46.6 / 54.8 / 56.2% and 53.7 / 49.5 / 47.8 / 46.3%; mean equipment age 421.7 days (churners) versus 363.1 (stayers); AUC 0.575 (all OBSERVED, training partition).
**RECOMMENDED VISUALIZATION:** F05 (notebook §4.4, cell 30): churn by quartile for `eqpdays` and `change_mou`. Question: do equipment age and usage change show churn gradients? Appropriate: grouped bars with sample sizes. Formatting: re-render each panel at about 6.5 cm width, add percent signs on bar labels, keep y-axis 0–100%. Values unchanged.
**SOURCE NOTEBOOK SECTION:** §4.4 (with group means, cell 31), §4.7.
**REQUIRED CITATIONS:** none external (own analysis; footnote "Source: notebook §4.4").
**LATEX BEAMER DESIGN NOTES:** Tag OBSERVED. Executive line: "Quartile = one quarter of customers, ordered from lowest to highest value."
**PRESENTER NOTES (about 60 s):** Emphasize the word "associated". Note that the weaker usage-change gradient is partly affected by an undocumented definition of the variable (notebook §6.1).

### Slide 6

**SLIDE TITLE:** Missing records carry signal, and the 19 baseline features are a workable, not demonstrably optimal, starting set
**CENTRAL MESSAGE:** Careful preprocessing preserves informative missingness, and the broad feature screen justifies testing a few additional candidates rather than assuming the baseline is best.
**ACADEMIC OBJECTIVE:** Explain data quality, preprocessing and feature assessment decisions and their rationale.
**CONTENT:** Left: figure (churn when a block of fields is missing). Right: (1) 98 predictor columns screened; 23 demographic, household, geographic and credit-related columns are treated as sensitive or proxy attributes, excluded and not analysed; (2) 60 numeric pairs are highly correlated (|ρ| ≥ 0.90), 12 of the 19 baseline features sit in such groups: kept, because tree models tolerate redundancy; (3) preprocessing: median imputation plus missingness indicators, fitted on training data only; 133 invalid negative equipment ages set to missing; (4) missing usage records may be lines that are already inactive (UNVERIFIED).
**KEY QUANTITATIVE EVIDENCE:** missing `hnd_webcap` (10.2% of customers) churn 59.0% (95% interval 57.7–60.2%); recent-change block (0.9%, n = 548) 75.5%; current-period block (0.4%, n = 223) 68.6%; training average 49.6%; 21 of 75 screened columns have missing values in 7 patterns (all OBSERVED, training).
**RECOMMENDED VISUALIZATION:** F10 (notebook §6.2, cell 58): share missing and churn when missing, by block, with Wilson 95% intervals. Question: is missingness random? Appropriate: paired panels with intervals and a reference line. Formatting: re-render at about 13 cm × 6 cm, y labels shortened (for example "hnd_webcap", "recent-change block") and minimum font 8 pt. Values unchanged.
**SOURCE NOTEBOOK SECTION:** §4.2, §4.8, §5, §6.2–6.3.
**REQUIRED CITATIONS:** [7] Wilson (1927) for the confidence intervals (footnote).
**LATEX BEAMER DESIGN NOTES:** Tags OBSERVED and UNVERIFIED (inactive-line interpretation). Executive line: "A Wilson interval is the usual uncertainty range for a percentage."
**PRESENTER NOTES (about 75 s):** Explain why the sensitive columns were excluded and not analysed. Say that the baseline set was inherited, not proven optimal, which is why the next slides test alternatives.

### Slide 7

**SLIDE TITLE:** Histogram gradient boosting ranks churners better than a linear benchmark at the contact capacity
**CENTRAL MESSAGE:** On the validation partition the boosted-tree model reaches precision@10% of 0.765 versus 0.622 for logistic regression.
**ACADEMIC OBJECTIVE:** Justify the model choice, implementation and selection rule (README R3).
**CONTENT:** Table (booktabs) with model name, metric and score as text. Below: "Why two models": logistic regression is transparent but linear and sensitive to skew; histogram gradient boosting captures non-linear effects and interactions without scaling. "Selection rule (fixed in advance)": validation precision@10%, ROC AUC as tie-break; the winner is refitted on training plus validation data; no hyperparameter search. TikZ mini pipeline (Section 3.7, diagram 2). Limits line: one random split; AUC 0.60–0.68 means modest overall discrimination; this supports the model for this task and sample, not general superiority.
**KEY QUANTITATIVE EVIDENCE (VALIDATED, validation partition):** logistic regression precision@10% 0.622, ROC AUC 0.596, average precision 0.575; histogram gradient boosting 0.765, 0.675, 0.662; settings `max_iter=200`, `max_leaf_nodes=15`, `l2_regularization=1.0`, `random_state=42`.
**RECOMMENDED VISUALIZATION:** booktabs table plus TikZ mini pipeline (no notebook figure).
**SOURCE NOTEBOOK SECTION:** §7 (cell 87 table, cell 88 selection and refit).
**REQUIRED CITATIONS:** [3] Pedregosa et al. (2011); [4] scikit-learn `HistGradientBoostingClassifier` documentation.
**LATEX BEAMER DESIGN NOTES:** Table font 12 pt; bold the selected row; precision@10% column highlighted with a thin navy rule. Executive line: "Precision@10% = of the 10% of customers we would contact, the share who actually churn."
**PRESENTER NOTES (about 75 s):** Say model name, metric and score aloud (README requirement). Avoid "better in general".

### Slide 8

**SLIDE TITLE:** Twelve candidate features were tested under pre-specified rules; none of the three groups met all criteria
**CENTRAL MESSAGE:** Adding numeric, categorical or engineered features did not demonstrate enough extra value; the engineered group came close.
**ACADEMIC OBJECTIVE:** Show how alternatives were evaluated (pre-specified criteria, multiple seeds, bootstrap interval) and why none was adopted.
**CONTENT:** Left: figure. Right: "Candidates" (numeric: `hnd_price`, `uniqsubs`, `actvsubs`, `totrev`; categorical: `hnd_webcap`, `dualband`, `refurb_new`, `asl_flag`; engineered: four ratios) and "Rules fixed in advance": gain of at least +0.010 in precision@10%; bootstrap interval above zero; gain in at least 4 of 5 seeds; no loss above 0.002 in average precision or ROC AUC; plus data-quality, leakage and privacy gates. Result line: engineered group a near miss (positive in 5 of 5 seeds, at least +0.010 in only 3). `hnd_price` and `asl_flag` flagged as possible socioeconomic proxies.
**KEY QUANTITATIVE EVIDENCE (VALIDATION, exploratory, reused validation set):** mean change in precision@10% over five seeds: numeric group +0.0015, categorical group +0.0020, engineered group +0.0100; engineered group seed 42: +0.0175 (bootstrap 95% interval +0.0032 to +0.0293); gain at least +0.010 in 0, 1 and 3 of 5 seeds.
**RECOMMENDED VISUALIZATION:** F16 (notebook §7.2, cell 103): paired differences with intervals and per-seed points. Question: does any group beat the baseline beyond noise? Appropriate: forest plot with the pre-specified threshold. **Required formatting change:** the figure labels the groups "B/C/D", which clashes with Options B/C/N used on slides 9–10; relabel the y-axis to "Numeric group", "Categorical group", "Engineered group" (label text only). Re-render at about 14 cm × 5.5 cm. Values unchanged.
**SOURCE NOTEBOOK SECTION:** §6.8 (protocol), §7.2 (cells 99–103), §7.4.
**REQUIRED CITATIONS:** [5] Efron and Tibshirani (1993) for the bootstrap.
**LATEX BEAMER DESIGN NOTES:** Evidence strip: "Exploratory → **Validation** → Cross-validation → Held-out test" with "Validation" highlighted. Tag VALIDATED with note "validation set reused for every comparison".
**PRESENTER NOTES (about 75 s):** Stress that criteria were written before the experiments and that the engineered group is a near miss, not a failure. Say that the same 20,000 validation customers were reused, so these results are not independent confirmation.

### Slide 9

**SLIDE TITLE:** A promising lead for usage_trend_ratio did not hold up in repeated cross-validation, and a placebo shows how large chance gains can be
**CENTRAL MESSAGE:** The apparent gain is consistent with chance together with selection, so it is not adopted.
**ACADEMIC OBJECTIVE:** Explain the hypothesis, the robustness protocol, the negative control and the uncertainty (README R3, R8).
**CONTENT:** Left: figure. Right: (1) Hypothesis: `usage_trend_ratio = avg3mou / avg6mou` (recent minutes of use relative to the six-month baseline) emerged **post hoc** from an ablation, so it needed a fresh test. (2) Test: training-only 5 × 5 repeated stratified cross-validation (25 folds); Option B adds the ratio, Option C adds four engineered features, Option N adds a randomly permuted copy of the ratio (placebo). (3) Result: B and C do not differ measurably from the baseline; the placebo moves the metric as much. (4) Uncertainty: paired bootstrap and a corrected interval; folds are not independent samples. Executive line: "A placebo is a deliberately meaningless feature; it shows how large a gain luck alone can produce."
**KEY QUANTITATIVE EVIDENCE (VALIDATED as robustness evidence):** out-of-fold precision@10%: baseline 0.7512; paired change B +0.0003 (bootstrap 95% interval −0.0044 to +0.0051), C +0.0028 (−0.0019 to +0.0079), placebo −0.0005 (−0.0030 to +0.0027); placebo per-repeat changes −0.0085 to +0.0057; the ratio's univariate AUC 0.477 and churn of 75.5% at ratio 0 (OBSERVED, training).
**RECOMMENDED VISUALIZATION:** F19 (notebook §7.5.7, cell 132): fold-level paired differences with corrected interval, and pooled differences with bootstrap interval, with and without potentially inactive customers. Question: does any option beat the baseline by the pre-specified margin, and how large is chance? Appropriate: shows spread, intervals and the threshold together. Formatting: re-render as two half-width panels or use only the left panel plus the bootstrap panel at 14 cm × 5 cm; shorten option labels ("B: + usage_trend_ratio" etc.). Values unchanged.
**SOURCE NOTEBOOK SECTION:** §7.5 (cells 113–140; methodology cell 116 text, results cell 123, uncertainty cells 126–129, figure cell 132).
**REQUIRED CITATIONS:** [6] Nadeau and Bengio (2003) for the corrected resampled interval; [5] Efron and Tibshirani (1993).
**LATEX BEAMER DESIGN NOTES:** Evidence strip with "Cross-validation" highlighted; tag VALIDATED (robustness, not independent). Footnote: "Same sample and split; 25 folds are not independent; effects below about ±0.005 cannot be detected."
**PRESENTER NOTES (about 90 s):** The honest summary is "not demonstrated", not "no effect". The placebo is the key teaching point: chance alone produced per-repeat gains up to +0.0057.

### Slide 10

**SLIDE TITLE:** The 19-feature baseline is retained: extra features did not demonstrate sufficient incremental value
**CENTRAL MESSAGE:** Retaining the simpler model is a defensible decision given the evidence, the added complexity and the unverified data windows.
**ACADEMIC OBJECTIVE:** Make the model-selection decision, its evidence tiers and its limits explicit (README R3, R8).
**CONTENT:** Decision table (booktabs) with columns Option | Added features | CV precision@10% | Change vs A (95% bootstrap) | Decision. Under the table, four short bullets: *Performance* (no demonstrated gain); *Complexity* (32 vs 34 vs 40 model inputs after preprocessing); *Maintenance and reproducibility* (ratios depend on undocumented windows; undefined for 0.1–3.6% of customers); *Uncertainty* (all intervals include zero; effects below about ±0.005 undetectable). Closing statement: "B and C are not shown to be inferior; their benefit is not demonstrated. Held-out data played no role in this decision." Optional right strip: evidence tiers (Exploratory, Validation, Cross-validation, Held-out test, Business assumptions) with what each can and cannot support.
**KEY QUANTITATIVE EVIDENCE (VALIDATED, robustness):** A 0.7512 (19 features, 32 inputs); B 0.7515 (+0.0003; −0.0044 to +0.0051; 34 inputs); C 0.7540 (+0.0028; −0.0019 to +0.0079; 40 inputs); N 0.7507 (−0.0005; −0.0030 to +0.0027; 34 inputs).
**RECOMMENDED VISUALIZATION:** booktabs decision table (typeset, not an image), mirroring notebook §7.6 and §7.5.9. No figure.
**SOURCE NOTEBOOK SECTION:** §7.6 (cells 141–145), §7.5.9 (cell 137 decision table output).
**REQUIRED CITATIONS:** none external.
**LATEX BEAMER DESIGN NOTES:** Decision column wording: A "Retained as headline model"; B "Not adopted: not demonstrated"; C "Not adopted: small gain, criteria not met"; N "Negative control". Do not use "rejected" or "inferior". Tag VALIDATED.
**PRESENTER NOTES (about 75 s):** Read the decision aloud with the caveat. Explain that the labels in the notebook ("requires independent validation") are the pre-specified rule's mechanical output and mean "not demonstrated".

### Slide 11

**SLIDE TITLE:** On held-out customers the top 10% of the ranking holds 78% churners, against 50% for random selection
**CENTRAL MESSAGE:** The selected model concentrates churners in a small contact list; overall discrimination is modest.
**ACADEMIC OBJECTIVE:** Report the final model's held-out performance with all required metrics and a correct reading of each (README R3, R4).
**CONTENT:** A callout box with the required text: "Model: histogram gradient boosting (19 features). Metric: precision@10%. Score: 0.784 (1,568 of 2,000 contacted customers churned); random expectation 0.496; lift 1.58." Beside it: recall@10% 0.158; ROC AUC 0.671; average precision 0.664; accuracy at a 0.5 threshold 0.617 versus 0.504 for always predicting "stays". One interpretation sentence: with 2,000 contacts only about 20% of roughly 9,900 churners could be reached even by a perfect ranking, so recall@10% is bounded by capacity.
**KEY QUANTITATIVE EVIDENCE (VALIDATED, held-out test, this sample and split):** values above; test partition used once after selection.
**RECOMMENDED VISUALIZATION:** F21 (notebook §8.1, cell 150): ROC curve, precision–recall curve, top-10% bar. Question: how well does the final model rank unseen customers? Appropriate: standard discrimination curves plus the decision-relevant top-decile comparison. Formatting: split into the bar panel (large, left) and the ROC panel (small, right); drop the precision–recall panel or keep it small; minimum font 8 pt. Values unchanged.
**SOURCE NOTEBOOK SECTION:** §8 (cell 147), §8.1 (cell 150).
**REQUIRED CITATIONS:** [3] Pedregosa et al. (2011) (metrics implementation).
**LATEX BEAMER DESIGN NOTES:** Tag VALIDATED with "held-out test (used once)". Executive line: "ROC AUC 0.5 is a coin flip; 1.0 is perfect."
**PRESENTER NOTES (about 75 s):** Be explicit that these numbers describe this extract and a random split, not future periods or other populations, and not the effect of outreach.

### Slide 12

**SLIDE TITLE:** Churn rises from 22% to 77% across risk deciles, and it tracks predicted risk rather than customer revenue
**CENTRAL MESSAGE:** A ranked list is actionable, and sorting customers by value does not separate churn.
**ACADEMIC OBJECTIVE:** Connect prediction to segmentation and prioritization with evidence and sensitivity checks.
**CONTENT:** Two figures side by side. Under them: segment definition (top 30% of predicted risk; training-median revenue proxy 48.19; cutoffs provisional) and one sentence on sensitivity: across nine cutoff combinations the High risk / High value segment keeps churn between 64.9% and 69.7%. Business reading: risk and value are different questions; revenue is a proxy, not margin or lifetime value.
**KEY QUANTITATIVE EVIDENCE:** deciles 22.2% (lowest) to 76.5% (highest), validation (OBSERVED); segments, validation: High risk / High value 67.2% (13.8% of customers), High risk / Low value 67.0% (16.2%), Low risk / High value 41.7% (35.9%), Low risk / Low value 42.4% (34.1%); test confirmation 64.8%, 67.2%, 42.2%, 42.8% (VALIDATED, cutoffs fixed beforehand).
**RECOMMENDED VISUALIZATION:** F22 (notebook §9.1, cell 153) and F24 (§9.6, cell 170, right panel only). Questions: does observed churn increase with predicted risk? does it differ by value? Appropriate: decile bars with a reference line; segment bars. Formatting: re-render F22 at about 6.8 cm × 5.5 cm; extract the churn-by-segment panel of F24 and add the test-partition values as second bars only if produced from the same notebook table (cell 170 output), otherwise state them in text. Values unchanged.
**SOURCE NOTEBOOK SECTION:** §9.1, §9.6, §9.7 (sensitivity cell 173).
**REQUIRED CITATIONS:** none external.
**LATEX BEAMER DESIGN NOTES:** Tags OBSERVED (validation) and VALIDATED (test confirmation). Use steel blue for bars and the orange accent only for the reference line.
**PRESENTER NOTES (about 75 s):** Explain deciles in plain words ("ten equal groups of customers ordered by predicted risk"). Stress that cutoffs are provisional and that predicted risk is not treatment effectiveness.

### Slide 13

**SLIDE TITLE:** Weighting by revenue changes who is contacted; what a campaign could be worth depends on assumptions not yet measured
**CENTRAL MESSAGE:** Two defensible contact lists serve different objectives, and the financial scenarios are hypothetical until a pilot measures the retention effect.
**ACADEMIC OBJECTIVE:** Quantify potential impact transparently, separating observed list properties from assumed outcomes (README R9).
**CONTENT:** Left: figure (validation). Right: small booktabs scenario table (ASSUMED). Below: the assumptions in one line: 100,000 eligible customers, 10,000 contacts, 30% contribution margin, six retained months, 2 billing units per contact, revenue proxy 51.62 units per month; no offer cost. Closing sentence: "These are scenario calculations, not realized or guaranteed savings."
**KEY QUANTITATIVE EVIDENCE:** validation: risk-only list churn rate 76.5% and 15.4% of all churners reached; risk × revenue list 57.1% and 11.5%; monthly revenue of churners reached per contact 39.9 versus 82.8 units (about twice); only 19.4% of customers appear on both lists (OBSERVED). Scenario (ASSUMED): if 2%, 5% or 10% of would-be churners among contacts are prevented, expected saves 157, 392, 784 and net −5,430, +16,425, +52,849 billing units; break-even prevented fraction at 2 units per contact: risk-only 2.8% (scenario 2.75%), risk × revenue 1.4%, random 3.9%; at 10 units per contact 13.9%, 6.9% and 19.5%.
**RECOMMENDED VISUALIZATION:** F23 (notebook §9.2, cell 158): churn rate among contacted and revenue per contact by strategy. Question: how do the two prioritization rules differ? Appropriate: paired bars with the random baseline. Formatting: re-render at about 8.5 cm × 5.5 cm; add value labels (from the cell 158 table); values unchanged. Table from cells 162 and 164 outputs, typeset with booktabs.
**SOURCE NOTEBOOK SECTION:** §9.2, §9.3, §9.4.
**REQUIRED CITATIONS:** none external.
**LATEX BEAMER DESIGN NOTES:** Tag ASSUMED in orange on the scenario table; tag OBSERVED on the figure. Currency unit: "billing units" (units undocumented); never write currency symbols.
**PRESENTER NOTES (about 90 s):** Say that the scenario shows what would have to be true (for example about 2.8% of would-be churners retained to break even), not what will happen. Revenue per contact is higher for the second list, churners reached is higher for the first.

### Slide 14

**SLIDE TITLE:** Recommendation: contact by risk, state the objective, and test the retention effect in a randomized pilot before scaling
**CENTRAL MESSAGE:** The model supports prioritization; only a controlled pilot can show whether outreach retains customers.
**ACADEMIC OBJECTIVE:** Turn the evidence into actionable, testable recommendations and state limitations (README R1, R4).
**CONTENT:** Top: TikZ retention decision process (Section 3.7, diagram 3). Left-bottom: pilot design: arms risk-only, risk × revenue and optionally High risk / High value only, each with a no-contact control; sample size per arm to detect a 2 / 3 / 5 percentage-point absolute reduction in churn within High risk / High value: 8,785 / 3,932 / 1,434 customers (5% significance, 80% power; planning arithmetic). Right-bottom: "Before deployment" (confirm observation date, feature windows, the meaning of `change_mou`, treatment of customers with missing records, sample representativeness) and "Limitations": random rather than chronological split; feature timing unverified; no fairness audit (23 sensitive columns excluded; proxy effects possible); one illustrative US market series; scenario inputs assumed.
**KEY QUANTITATIVE EVIDENCE:** pilot sizes above (ASSUMED planning arithmetic based on observed validation churn 67.2%); segment churn 67.2% and 67.0%.
**RECOMMENDED VISUALIZATION:** TikZ decision process; compact booktabs table for pilot sizes (two rows). No notebook figure.
**SOURCE NOTEBOOK SECTION:** §9.4, §9.7 (cell 173), §9.8–9.9 (cells 175–176), §10, §11.
**REQUIRED CITATIONS:** [8] Fleiss, Levin and Paik (2003) (sample-size arithmetic).
**LATEX BEAMER DESIGN NOTES:** The "measure retention effect" node carries an UNVERIFIED tag; limitations as a short grey-bordered list of at most five lines; hold text to the word budget by moving detail to presenter notes.
**PRESENTER NOTES (about 90 s):** The playbook offers in notebook §9.8 are hypotheses to test. A single high-risk segment can only detect large effects, so the pilot should be sized as shown. End with the ask: approve the pilot design and confirm the data questions with Company A.

### Slide 15

**SLIDE TITLE:** References
**CENTRAL MESSAGE:** Every external source, dataset and method used on the slides is cited and matches the submitted reference list.
**ACADEMIC OBJECTIVE:** Meet citation requirements (README R10).
**CONTENT:** The numbered list of Section 9 at 8–9 pt in one or two columns; line "AI assistance: chat history URL [to be supplied by the author]". No images.
**KEY QUANTITATIVE EVIDENCE:** none.
**RECOMMENDED VISUALIZATION:** none.
**SOURCE NOTEBOOK SECTION:** §11 References.
**REQUIRED CITATIONS:** all of [1]–[9].
**LATEX BEAMER DESIGN NOTES:** Use a plain `\begin{thebibliography}`-style hand-written list inside a frame (`allowframebreaks` not needed); hyperlinks via `\url`. The in-slide tags [1]–[9] must match these numbers exactly.
**PRESENTER NOTES:** Not presented; leave on screen during questions.

---

## 6. Figure register and export instructions

Figures live only inside the notebook outputs (no image files exist). Extract by decoding `image/png` from the cell outputs (cell index at the notebook hash above; anchor = first plotting statement). Figures used on slides, with formatting changes (label text, size, fonts, dpi only):

| ID | Slide | Cell (anchor) | Notebook section | Analytical question | Original figsize (in) | Slide size (target) | Adjustment |
|---|---|---|---|---|---|---|---|
| F01 | 3 | 8 (`if BLS_AVAILABLE:` plot block) | §1.2 | How did wireless price levels move? | 10 × 7.6 | 6.8 cm wide × about 6.5 cm | shrink fonts less than 25%; keep source line |
| F05 | 5 | 30 (`relationship_features`) | §4.4 | Churn gradients by quartile | 11 × 4 | 14 cm × 5 cm (two panels) | % on labels |
| F10 | 6 | 58 (`MIN_PLOT_COUNT = 20`) | §6.2 | Is missingness informative? | 12.5 × about 4.5 | 14 cm × 6 cm | shorten block labels |
| F16 | 8 | 103 (`fig, ax = plt.subplots(figsize=(9.5, ...` ) | §7.2 | Do feature groups beat baseline? | 9.5 wide, 0.9 per row | 14 cm × 5.5 cm | **relabel B/C/D to Numeric/Categorical/Engineered group** |
| F19 | 9 | 132 (`fig, (ax_fold, ax_ci)`) | §7.5.7 | CV paired differences and uncertainty | 13.5 × 4.8 | 14 cm × 5 cm | shorten option labels |
| F21 | 11 | 150 (`roc_curve(y_test`) | §8.1 | Held-out ranking quality | 15 × 4 | bar panel 8 cm + ROC 6 cm | split panels |
| F22 | 12 | 153 (`risk_model_dev = ...`) | §9.1 | Churn by risk decile | 8 × 4 | 6.8 cm × 5.5 cm | none |
| F24 | 12 | 170 (`HIGH_RISK_SHARE`) | §9.6 | Churn by risk-value segment | 11 × 3.8 | right panel only, 6.8 cm | extract panel |
| F23 | 13 | 158 (`validation_targeting = ...`) | §9.2 | Risk-only vs risk × revenue | 11 × 3.8 | 8.5 cm × 5.5 cm | value labels from the table |

Notebook figures **not** used (kept in the notebook): F02–F04, F06–F09 (EDA detail), F11–F15 (screening and the earlier flag experiment), F17 (ratio distribution; the AUC 0.477 and churn 75.5% at ratio 0 are quoted in text on slide 9 and may be shown as an inset if space allows), F18 and F20 (extra CV panels). Optional backup slides are not allowed within the 15-slide limit.

**Export procedure (needs user approval):** (1) execute the notebook from a fresh kernel in `Final Assignment/`; (2) in a separate export script (for example `presentation/export_figures.py`, created only after approval) reproduce each figure from the in-memory variables with slide-size `figsize`, font sizes and the label changes above, `dpi=300`; (3) assert plotted data equality with the notebook figure (heights, line data, interval ends); (4) save to `presentation/figures/`; (5) record the checks in `audit/validation_report.md`. No new analysis, data or numbers may be introduced; the notebook itself is not modified.

---

## 7. Method-to-message map (why, how, what, why not)

| Method | Why selected | How implemented | What it demonstrates | Why alternatives not adopted | Slide |
|---|---|---|---|---|---|
| Precision@10% as primary metric | Matches a 10%-capacity outreach decision | Top 10% by score; compare with random | Yield of the contact list | Accuracy at 0.5 ignores capacity (shown only as context) | 2, 7, 11 |
| Logistic regression vs histogram gradient boosting | Transparent benchmark versus non-linear model | Same preprocessing; validation split; no tuning | Boosting ranks the top tail better (0.765 vs 0.622) | Linear model sensitive to skew; kept as benchmark | 7 |
| Pre-specified criteria for features | Prevents post-hoc justification | Seeds 42–46; paired bootstrap; AP/AUC guard | No group met all criteria | Adopting on a single favorable metric | 8 |
| Repeated CV with placebo | Tests a post-hoc lead on other customers; calibrates chance | 5 × 5 stratified folds, same folds/seed, permuted-ratio control | Lead not reproduced; chance gains are comparable | Re-using the validation set would not be independent | 9 |
| Held-out test used once | Unbiased final estimate | After selection; no feature or model choice | 0.784 vs 0.496 | Using it to choose would contaminate the estimate | 11 |
| Risk-value segmentation | Separate "who may leave" from "who is worth more" | Top 30% risk; training-median revenue; sensitivity grid | Churn tracks risk, not revenue | A composite value score had no evidential basis | 12 |
| Scenario + break-even | Quantify what would have to be true | Explicit assumptions; test top 10% | Break-even about 2.8% prevented | Treating scenarios as forecasts | 13 |
| Randomized pilot | Only way to measure treatment effect | Arms with controls; sample-size arithmetic | n per arm for 2–5 point effects | Using predicted risk as effectiveness | 14 |

---

## 8. Quantitative claims register (every number used on slides)

Source locations are in the notebook at the hash on the first page. "Label" is the evidence tag. All values were compared with the notebook outputs when this blueprint was validated (Section 10).

| Slide | Value | Location (section; cell) | Label |
|---|---|---|---|
| 2, 4 | 100,000 customers; 49.56% churn in the extract | §3 (cell 15 output); §5 | OBSERVED |
| 2 | Capacity 10% | §2 config (cell 12) | ASSUMED |
| 3 | 55.850 (Jan 2016), 47.525 (Oct 2026), −14.9%; lowest 44.678 (Jun 2026); +3.0% and −2.1% | §1.2 (cell 8 output) | OBSERVED |
| 4 | 60,000 / 20,000 / 20,000; 98 predictors; 19 features | §5 (cell 20 table); §6.2 (cell 57 output) | OBSERVED |
| 5 | 40.8, 46.6, 54.8, 56.2% and 53.7, 49.5, 47.8, 46.3% | §4.4 (cell 30 output) | OBSERVED |
| 5 | Means 363.1 and 421.7 days | §4.4 (cell 31 output) | OBSERVED |
| 5 | AUC 0.575 | §4.7 (cell 40) and §6.4 (cell 66 output) | OBSERVED |
| 6 | 23 sensitive/proxy columns; 75 screened; 21 with missing values in 7 patterns | §6.2 (cell 57 output) | OBSERVED |
| 6 | Missing `hnd_webcap` 10.2%, churn 59.0% (57.7–60.2%); recent-change block 0.9%, n = 548, 75.5%; current-period block 0.4%, n = 223, 68.6% | §6.2 (cell 57 table) | OBSERVED |
| 6 | 60 pairs with |ρ| ≥ 0.90; 12 of 19 in groups | §6.3 (cell 61–62 outputs) | OBSERVED |
| 6 | 133 negative equipment ages | §3 (cell 15 output) | OBSERVED |
| 7 | 0.622 / 0.596 / 0.575 and 0.765 / 0.675 / 0.662 | §7 (cell 87 output) | VALIDATED |
| 8 | +0.0015, +0.0020, +0.0100; seed 42 +0.0175 (+0.0032 to +0.0293); 0, 1, 3 of 5 seeds | §7.2 (cell 101 output) | VALIDATED (exploratory) |
| 9 | 0.7512; +0.0003, +0.0028, −0.0005 with intervals; −0.0085 to +0.0057 | §7.5 (cells 123–129 outputs) | VALIDATED (robustness) |
| 9 | AUC 0.477; churn 75.5% at ratio 0 | §7.5.3 (cell 113 output) | OBSERVED |
| 10 | 32 / 34 / 40 inputs; undefined 0.1–3.6% | §7.5, §7.6 (cells 122, 116) | VALIDATED / OBSERVED |
| 11 | 0.784; 1,568 of 2,000; 0.496; lift 1.58; recall 0.158; AUC 0.671; AP 0.664; accuracy 0.617 vs 0.504 | §8 (cell 147 output) | VALIDATED (held-out) |
| 11 | About 20% of roughly 9,900 churners reachable | arithmetic: 2,000 contacts against 0.4956 × 20,000 = 9,912 test churners | derived |
| 12 | Deciles 22.2% to 76.5% | §9.1 (cell 153 output) | OBSERVED |
| 12 | Segments 67.2, 67.0, 41.7, 42.4% (13.8, 16.2, 35.9, 34.1%); test 64.8, 67.2, 42.2, 42.8%; cutoffs 0.571 and 48.19 | §9.6 (cell 170 output) | OBSERVED / VALIDATED |
| 12 | High risk / High value churn 64.9–69.7% across nine cutoff combinations | §9.7 (cell 173 output) | OBSERVED |
| 13 | 76.5%, 15.4%; 57.1%, 11.5%; 39.9 and 82.8; overlap 19.4% | §9.2 (cell 158 output) | OBSERVED |
| 13 | 157 / 392 / 784 saves; −5,430 / +16,425 / +52,849 | §9.3 (cell 162 output) | ASSUMED |
| 13 | Break-even 3.9%, 2.8%, 1.4% (2 units); 19.5%, 13.9%, 6.9% (10 units); 2.75% | §9.4, §9.3 (cells 164, 162 outputs) | ASSUMED |
| 13 | 51.62 units from 1,543 test churners | §9.3 (cell 162 output) | ASSUMED (proxy) |
| 14 | 8,785 / 3,932 / 1,434 (High risk / High value) | §9.7 (cell 173 output) | ASSUMED (planning) |

---

## 9. References (final list for Slide 15 and the Omnicampus field)

Only sources cited on the slides are listed. **Verification status was checked on 2026-11-27 unless noted.**

| Tag | Reference | Verification |
|---|---|---|
| [1] | Company A. *Dataset Overview*. GCI World 2026 supplied course material (file `ENG_Company _A_ Dataset Overview.docx`). | Supplied file; definitions read earlier in the session (file locked for scripts this session) |
| [2] | U.S. Bureau of Labor Statistics. Consumer Price Index for All Urban Consumers (CPI-U), wireless telephone services, U.S. city average, not seasonally adjusted, series CUUR0000SEED03. https://data.bls.gov/timeseries/CUUR0000SEED03 ; BLS Public Data API, https://api.bls.gov/publicAPI/v2/timeseries/data/CUUR0000SEED03 (2016–2023) and https://api.bls.gov/publicAPI/v1/timeseries/data/CUUR0000SEED03 (2024–2026). Accessed 2026-11-27. | Series page and API opened; all 130 values matched. **BLS reuse terms unverified (HTTP 403)**; do not redistribute the data, show only the derived figure with attribution |
| [3] | Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830. | Confirmed via JMLR listing |
| [4] | scikit-learn documentation, `HistGradientBoostingClassifier`. https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingClassifier.html (accessed 2026-11-27). | Page opened |
| [5] | Efron, B., & Tibshirani, R. J. (1993). *An Introduction to the Bootstrap*. Chapman & Hall. | **Not web-verified in this project**; verify before submission |
| [6] | Nadeau, C., & Bengio, Y. (2003). Inference for the generalization error. *Machine Learning*, 52(3), 239–281. https://doi.org/10.1023/A:1024068626366 | DOI confirmed via Springer; volume, issue and pages not seen in the retrieved text: verify |
| [7] | Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. *Journal of the American Statistical Association*, 22(158), 209–212. | Confirmed via JSTOR listing (start page); end page 212 not seen: verify |
| [8] | Fleiss, J. L., Levin, B., & Paik, M. C. (2003). *Statistical Methods for Rates and Proportions* (3rd ed.). Wiley. | Confirmed via Wiley product page |
| [9] | AI assistance (GitHub Copilot in VS Code): chat history URL **[to be supplied by the author; do not invent]**. | Pending (P5) |

Do **not** cite the World Bank, ITU DataHub or U.S. Census pages (consulted for licence terms only; their data were not used), nor OECD, CRTC or FCC pages (not opened; HTTP 403). The supplied README and *Practical Guide* are course materials; cite them only if their content is quoted (it is not in this blueprint). Do not cite the sample decks.

Pending submission items (P5, not part of this blueprint): final file name `<OmnicampusAccountName>.pdf`; the AI chat URL in the references field.

---

## 10. Quality validation (performed when this blueprint was written)

| Check | Result |
|---|---|
| 1. 15-slide limit | 15 slides (1 title, 13 content, 1 references); no divider or agenda slides |
| 2. Assignment requirement coverage | R1–R14 mapped in Section 1; R5 only partially (gap G1) |
| 3. Numerical claims | A script confirmed that all 90+ distinct numeric tokens of Sections 5 and 8 occur in the notebook text and outputs (hash re-checked, 180 cells); the 9 break-even/save values were matched as whole numbers. Token presence does not prove the right context, so the register in Section 8 gives the exact cell for each value. Derived values are marked (about 20% reach; revenue ratio "about twice") |
| 4. Notebook section references | All cited sections exist in the notebook (§1.1–§11, §7.5.x, §7.6) and cell indices were taken from the notebook at the stated hash |
| 5. Citations | Every on-slide tag [1]–[8] appears in Section 9; [9] pending; verification status listed; [5], [6] and [7] need a final check |
| 6. Narrative coherence | Arc in Section 4: problem → market → data → EDA → features → model → experiments → selection → test → segmentation → scenarios → pilot; each slide states one message |
| 7. Visual consistency | One palette, one font family, one tag system, one table style; figure re-rendering rules in Section 3.5 and 6 |
| 8. Missing evidence | See below |
| 9. Beamer feasibility | All elements use standard Beamer, TikZ, booktabs and graphicx; no exotic packages. **Compilation not tested here (no LaTeX installed)** |

**Missing evidence and gaps (state honestly on slides or in notes):**
- **G1 market analysis:** the README suggests market size, growth and risks; only the BLS wireless price index was obtained. No market size, growth, competition or Company A geography is available, and the notebook rightly avoids inventing them. Options for the user: accept the illustrative scope (recommended given the deadline), or authorize additional verified public sources (the World Bank and ITU terms were verified but no indicator was used).
- **G2 source documents:** `README.docx` and the Dataset Overview could not be re-read this session; requirements and definitions rely on earlier reads. Re-verify.
- **G3 identity items:** Omnicampus account name and AI chat URL unknown (P5).
- **G4 figures:** notebook figures need slide-size re-rendering (Section 3.5) with user approval.
- **G5 data validity:** feature timing, observation date and sample representativeness are UNVERIFIED and must stay visible (slides 2, 6, 9, 14).
- **G6 fairness:** no demographic fairness audit exists; say so (slide 14).
- **G7 validation of the deck:** no PDF exists yet; page count, file size and rendering must be checked after the build.

---

## 11. Build checklist for the implementing agent

1. Confirm the notebook hash; if changed, re-verify Section 8.
2. Ask the user to approve: figure re-rendering (Section 6), creating `presentation/figures/` and `presentation/main.tex`, and any change to the placeholders.
3. Export figures with identical data; record the equality checks.
4. Write `main.tex` using Section 3; one `\begin{frame}` per slide in Section 5; slide titles exactly as written; evidence tags and footers on every slide.
5. Compile with pdfLaTeX (or Overleaf); fix overfull boxes; ensure at most 15 pages and at most 10 MB; no text below 8 pt.
6. Check every number on the slides against Section 8; check every citation tag against Section 9; check that no slide calls B or C "rejected" or "inferior" and that no slide states a causal effect or realized savings.
7. Update `audit/project_state.md`, `audit/decision_log.md` and `audit/validation_report.md`; keep P5 items marked pending until the user supplies the account name and chat URL.
8. Do not modify the notebook, datasets, models or earlier audit entries.
