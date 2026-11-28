# Prioritizing Customer Retention at Company A

**A Risk-Based Outreach Proposal — GCI World Final Assignment**

- **Author:** Jose Emiliano Carrillo Barreiro
- **Omnicampus Account:** `CARBAJE0`
- **Primary Deliverables:**
  - Reproducible analytical notebook: [`Final Assignment/retention_analysis.ipynb`](Final%20Assignment/retention_analysis.ipynb)
  - Executive LaTeX Beamer presentation (15 slides, 16:9): [`presentation/build/main.pdf`](presentation/build/main.pdf) (source: [`presentation/main.tex`](presentation/main.tex))

---

## 1. Project Overview

A retention team can only contact a limited fraction of Company A's customer base (working assumption: **10%** contact capacity). This project builds and evaluates a churn-prioritization pipeline on 100,000 telecom customers to concentrate likely churners (`churn` 31–60 days after the observation date) inside the top-decile outreach list, compares risk-only and revenue-weighted targeting strategies, and defines a randomized pilot to test whether outreach actually retains customers.

All claims follow explicit evidence tiers (`OBSERVED`, `VALIDATED`, `ASSUMED`, `UNVERIFIED`): observational risk associations are not causal treatment effects, and financial scenarios are break-even calculations rather than forecasts.

---

## 2. Key Verified Results

### Model Selection (Validation Partition: 20,000 customers)
Stratified split: **60,000 train / 20,000 validation / 20,000 held-out test** (`random_state=42`, 49.56% churn prevalence in every partition). Preprocessing (median imputation + missingness indicators, negative `eqpdays` treated as missing) is fitted on training data only. Twenty-three demographic, household, geographic, and credit-related columns are excluded and not analysed.

| Model (19 operational features) | Precision@10% | ROC AUC | Average Precision | Status |
|---|---:|---:|---:|---|
| Logistic regression | 0.622 | 0.596 | 0.575 | Benchmark |
| **Histogram gradient boosting** (`max_iter=200`, `max_leaf_nodes=15`, `l2_regularization=1.0`, `random_state=42`) | **0.765** | **0.675** | **0.662** | **Selected** |

### Feature Assessment & Repeated Cross-Validation Robustness (Training-Only 5×5 CV)
Twelve candidate features (4 numerical, 4 categorical, 4 engineered) were tested under pre-specified criteria; no group met all criteria. A post-hoc lead (`usage_trend_ratio = avg3mou / avg6mou`) and the 4-feature engineered set were evaluated against a permuted negative-control placebo across 25 stratified folds on the 60,000 training customers:

| Option | Added Features (Model Inputs) | Out-of-Fold Precision@10% | Paired Change vs. A (95% Bootstrap) | Decision |
|---|---|---:|---|---|
| **A** | None — 19 baseline features (32) | 0.7512 | — | **Retained as headline model** |
| **B** | `usage_trend_ratio` (34) | 0.7515 | `+0.0003` (`-0.0044` to `+0.0051`) | Not adopted: benefit not demonstrated |
| **C** | Four engineered features (40) | 0.7540 | `+0.0028` (`-0.0019` to `+0.0079`) | Not adopted: small gain, criteria not met |
| **N** | Permuted placebo (34) | 0.7507 | `-0.0005` (`-0.0030` to `+0.0027`) | Experimental negative control |

*Options B and C are not shown to be inferior; their incremental benefit is not demonstrated. Held-out test data played no role in feature or model selection.*

### Held-Out Test Performance (20,000 customers, used once)
Refitted on train + validation (80,000 customers) and evaluated once on the held-out test set:

| Metric | Score | Reference / Context |
|---|---:|---|
| **Precision@10%** | **0.784** | 1,568 of 2,000 contacted customers churned vs. `0.496` random expectation (**1.58× lift**) |
| Recall@10% | 0.158 | Capacity-capped (~20% theoretical maximum at 10% budget) |
| ROC AUC | 0.671 | Modest overall ranking discrimination |
| Average precision | 0.664 | Baseline prevalence `0.496` |
| Accuracy (0.5 threshold) | 0.617 | Majority-class ("always stays") baseline `0.504` |

### Business Targeting & Pilot Design
- **Risk deciles (validation):** Observed churn increases monotonically from **22.2%** (lowest decile) to **76.5%** (highest decile).
- **Risk–value segmentation:** Across provisional cutoffs (top 30% predicted risk `>= 0.571`; training-median revenue proxy `48.19`), churn tracks predicted risk (**67.2% / 67.0%** validation; **64.8% / 67.2%** test) rather than customer revenue (**41.7% / 42.4%** validation; **42.2% / 42.8%** test).
- **Targeting trade-off at 10% capacity (validation):** Risk-only reaches **76.5%** churn rate and **39.9** monthly churner revenue per contact, whereas risk × revenue reaches **57.1%** churn rate and **82.8** monthly churner revenue per contact (`19.4%` customer overlap).
- **Break-even prevented fraction (ASSUMED: 30% margin, 6 retained months):** At 2 vs. 10 billing units per contact — risk-only **2.8% / 13.9%**, risk × revenue **1.4% / 6.9%**, random **3.9% / 19.5%**.
- **Recommendation:** Run a randomized controlled pilot (risk-only, risk × revenue, and optionally High risk / High value arms, each paired with a no-contact control) before scaling. Detecting a 2 / 3 / 5 percentage-point absolute churn reduction in High risk / High value requires **8,785 / 3,932 / 1,434** customers per arm (5% significance, 80% power).

---

## 3. Repository Structure

```text
.
├── Final Assignment/
│   ├── retention_analysis.ipynb        # Primary self-contained analysis notebook (180 cells, 24 figures)
│   ├── retention_analysis.py           # Reference standalone Python implementation
│   ├── retention_analysis_outputs/     # Saved reference summary, charts, and model artifact
│   ├── telecom/                        # Source tables (Client.csv, Record.csv)
│   └── ...                             # Course materials and tutorial notebook
├── presentation/
│   ├── main.tex                        # 15-slide 16:9 LaTeX Beamer presentation source
│   ├── build/main.pdf                  # Compiled, visually QA-verified 15-page PDF (~0.70 MB)
│   ├── build/qa_before/ & qa_after/    # Rendered slide PNGs from layout QA audit
│   ├── figures/                        # 10 vector PDFs exported from validated notebook outputs
│   ├── references.bib                  # Reference entries mirroring Slide 15
│   ├── export_figures.py               # Reproducible figure-export script with data-equality assertions
│   ├── static_checks.py                # Automated static, citation, wording, and numeric-parity checks
│   ├── beamer_presentation_blueprint.md
│   └── README.md                       # Presentation-specific build and figure documentation
├── data/external/                      # Local BLS wireless CPI-U snapshot (CUUR0000SEED03, 2016–2026)
├── audit/
│   ├── project_state.md                # Living project snapshot and verified hashes
│   ├── decision_log.md                 # Chronological log of methodological and design decisions
│   ├── experiment_log.md               # Recorded experiments, metrics, and negative controls
│   ├── validation_report.md            # Reproducibility, integrity, and visual QA checks
│   ├── feature_inventory.md            # 100-column feature inventory (aggregates only)
│   ├── external_data_register.md       # External-source provenance and licence verification log
│   └── reference/                      # Hashed pre-edit notebook backups
└── AGENTS.md                           # Project governance, data-protection, and audit rules
```

---

## 4. Reproducibility

### Running the Analysis Notebook
Requires Python 3 with `numpy`, `pandas`, `scikit-learn`, `scipy`, `matplotlib`, and `jupyter`/`nbconvert`.
- Execute [`Final Assignment/retention_analysis.ipynb`](Final%20Assignment/retention_analysis.ipynb) from `Final Assignment/` as the working directory.
- The notebook runs fully offline; if the optional BLS snapshot under `data/external/` is absent or altered, Section 1.2 skips gracefully with a notice and all core modeling sections remain unaffected.
- Note: Do not run `Final Assignment/retention_analysis.py` without backing up `Final Assignment/retention_analysis_outputs/`, as the script overwrites its output files.

### Compiling the Beamer Presentation
Requires pdfLaTeX (TeX Live 2022+ with standard packages: `beamer`, `lmodern`, `microtype`, `graphicx`, `booktabs`, `amsmath`, `xcolor`, `textcomp`, `tikz`, `hyperref`):

```bash
cd presentation
pdflatex -interaction=nonstopmode -output-directory=build main.tex
pdflatex -interaction=nonstopmode -output-directory=build main.tex
```

Run static, citation, wording, and numeric-parity checks from the repository root:

```bash
python3 presentation/static_checks.py
```

---

## 5. Key Limitations & Data Governance Notice

- **Methodological limits:** Random (non-chronological) split; observation date, feature windows, and the true definition of `change_mou` are undocumented; sample prevalence (`49.56%`) may reflect sampling rather than live population rates; no demographic fairness audit was conducted (proxy effects may remain despite excluding 23 sensitive/proxy columns); external market context relies on a single illustrative U.S. BLS wireless CPI-U series (`CUUR0000SEED03`); treatment effectiveness is unmeasured until a controlled pilot is executed.
- **Confidentiality & reuse notice:** Course materials and Company A data are subject to course non-disclosure terms, and BLS reuse terms remain unverified (`audit/external_data_register.md`). Keep this repository private and do not redistribute course datasets, course documents, or external snapshots to third parties without authorization.
