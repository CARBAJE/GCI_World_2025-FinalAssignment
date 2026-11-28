# Project state

Last updated: 2026-11-28, Beamer layout-QA and compilation session (see the final "Beamer layout QA and compilation" section at the end of this file). Earlier sections are dated historical snapshots, so counts such as "57 cells" or "12 figures" in them describe the notebook at that time, not now. Temporary working files also remain in `audit/scratch_refactor/` (deletion needs approval of exact paths).

## Objective

Develop an evidence-based business proposal and machine-learning analysis for the Company A telecom assignment. The selected question is whether a retention team contacting 10% of customers can find more observed churners than random selection. The target denotes churn 31-60 days after the observation date, according to `Final Assignment/ENG_Company _A_ Dataset Overview.docx`.

## Implementation and completed stages

- The course materials and two source CSVs are present under `Final Assignment/`. `Final Assignment/retention_analysis.ipynb` is the primary, self-contained analytical deliverable (57 cells: 36 markdown, 21 code; 12 rendered figures). It integrates the data, performs EDA, preprocessing, model comparison, evaluation, and marketing/business analysis, and does not import `retention_analysis.py` or write model/chart artifacts.
- Phase B (approved by the user on 2026-11-27) added to the notebook: training-only feature-correlation/redundancy, feature–target, missing-value, and data-quality analysis (Sections 4.6–4.9); a documentation review and exploratory experiment for `usage_decline_flag` (Sections 6 and 7.1); and an expanded business analysis (risk deciles and profile, value-aware targeting strategies, and break-even treatment effects; Sections 9.1–9.4), with updated conclusions and limitations. The Section 4.1 target chart now uses the training partition only. The validated modeling and evaluation code is unchanged; 8 of the 31 reference cells were modified (text, the 4.1 view, and Sections 6, 9, 10, and 11).
- A reference copy of the validated pre-Phase-B notebook is stored at `audit/reference/retention_analysis_validated_2026-11-27.ipynb` (SHA-256 `C3A56AD58EC59168BDF231C49D270B3711F1D2AFD6FDF6156D3CA9F1C6CB6575`).
- `Final Assignment/retention_analysis.py` remains unchanged as the reference implementation and saves outputs if run. The supplied `tutorial.ipynb` is also unchanged.
- The previous session executed the script and generated `Final Assignment/retention_analysis_outputs/analysis_summary.txt`, `01_churn_and_equipment_age.png`, `02_test_targeting_precision.png`, and `retention_model.joblib`. The saved summary records 100,000 matched rows, 49,562 churners (49.56%), and 133 negative equipment ages converted to missing.
- Phase B executed the complete notebook in a fresh kernel (`nbconvert --execute`): 21 code cells ran sequentially with no errors and 12 figures rendered. All previously validated results (model selection, validation and test metrics, 9.3 scenario, 2.75% break-even) were reproduced identically. See `validation_report.md`.
- This is a working analysis, not a finished submission: no completed assignment slide deck or external market analysis has been identified in the inspected workspace. The sample presentations and provided PDFs are course materials, not verified submissions.
- The workspace was reported and observed in the session environment as not being a Git repository; do not assume a branch, commit history, or clean worktree.

## Current model and configuration

The script selects between logistic regression and histogram gradient boosting by validation precision among the top 10%; ties are resolved by validation ROC AUC. The selected estimator is `HistGradientBoostingClassifier(max_iter=200, max_leaf_nodes=15, l2_regularization=1.0, random_state=42)`, preceded by median imputation with missing indicators. The selected model is refit on train plus validation.

The script uses 19 operational features, excludes `Customer_ID` and demographic fields, and treats negative `eqpdays` as missing before fitting or prediction. The serialized artifact contains the model, feature list, and a flag describing that external cleaning step; the saved pipeline does not itself convert negative equipment ages. Only load trusted joblib files.

The stratified random split is 60,000 train / 20,000 validation / 20,000 test, with seed 42. Preprocessing is fitted in the training pipeline. The environment used in the preceding run was Python 3.14.6, pandas 3.0.3, scikit-learn 1.9.0, and matplotlib 3.11.0; this is a historical observation, not a pinned environment.

## Latest verified results

Source: `Final Assignment/retention_analysis_outputs/analysis_summary.txt`, produced in the previous session.

| Evaluation | Logistic regression | Histogram gradient boosting |
|---|---:|---:|
| Validation precision at 10% | 0.622 | 0.765 |
| Validation ROC AUC | 0.596 | 0.675 |
| Validation average precision | 0.575 | 0.662 |

On the held-out test set, the selected model achieved ROC AUC 0.671, average precision 0.664, accuracy 0.617, precision at 10% 0.784 (1,568/2,000), and recall at 10% 0.158. Majority-class accuracy was 0.504; random selection's expected precision was 0.496, yielding 1.58x precision lift.

The training-set churn rates for the youngest and oldest equipment-age quartiles were 40.8% and 56.2%, respectively. This is an association, not evidence that an upgrade causes retention.

### Phase B results (source: executed `Final Assignment/retention_analysis.ipynb`; all values from the training or validation partitions except where labeled test)

- **Data understanding (training):** 8 of 171 feature pairs have |Spearman rho| >= 0.90 (for example `ovrmou_Mean`/`ovrrev_Mean` 0.998 and `mou_Mean`/`avg3mou` 0.983). The strongest single-feature AUC is `eqpdays` at 0.575; all other features lie between 0.456 and 0.525. Customers missing the recent-change measures (548) churn at 75.5% and those missing the current-period usage/billing block (223) at 68.6%, against 49.6% overall; those with any missing model feature churn at 48.2%.
- **`change_mou` definition (training):** documented as a percentage change, but 22.8% of non-missing values are below -100; the values track `mou_Mean - avg3mou` (Spearman 0.989) rather than a percentage gap (Pearson 0.110); exact equality holds for 1.8% of rows. Its window relative to the observation date is undocumented.
- **Exploratory `usage_decline_flag` experiment (validation, identical partitions and seed):** feature sets A (19 validated) and B (A plus the flag) gave identical histogram-gradient-boosting results (precision@10% 0.765, recall@10% 0.154, AP 0.662, ROC AUC 0.675; no validation score changed). Logistic regression: precision@10% 0.6215 (A) vs 0.6200 (B), paired-bootstrap 95% interval for the difference -0.0115 to +0.0080; AP +0.0006; ROC AUC +0.0008. The pre-specified criteria were not met, temporal availability is unverified, and the flag was **rejected**.
- **Risk deciles (validation, training-fit model):** observed churn rises from 22.2% (lowest decile) to 76.5% (highest). The highest-risk 10% have lower and falling usage, older equipment, and more missing recent-change measures than the rest (descriptive, not causal).
- **Targeting strategies at 10% capacity (validation; test shown as confirmation only):** risk-only reaches a 76.5% churn rate (test 78.4%) and 39.9 monthly revenue of churners per contact (test 39.8); risk x revenue reaches 57.1% (test 55.0%) and 82.8 (test 80.4); random contact is 49.6% and 28.7 (test 28.5). The two lists overlap on 19.4% of customers (validation).
- **Break-even prevented fraction (test, 30% margin, 6 months):** at 2 / 5 / 10 billing units per contact: random 3.9% / 9.7% / 19.5%; risk-only 2.8% / 7.0% / 13.9%; risk x revenue 1.4% / 3.5% / 6.9%. These are economics, not forecasts; treatment effectiveness is unmeasured.

## Decisions, assumptions, and risks

- Prioritize the fixed outreach capacity using precision at 10%, with random selection and majority-class baselines. Details and provenance are in `decision_log.md` and `experiment_log.md`.
- The near-balanced observed target may not represent the live population. Observation dates, population prevalence, geography, currency, and predictor availability at scoring time are not established. Temporal leakage and out-of-time performance remain unverified.
- The scenario in the saved summary is hypothetical: 100,000 eligible customers, 10,000 contacts, 30% contribution margin, six retained months, 2 billing units per contact, and no offer cost. At an assumed 5% prevented fraction of selected would-be churners, it estimates 16,425 billing units net; it is not a forecast or causal result and is not a comparison with random outreach.
- The saved model depends on preprocessing outside the serialized pipeline; consumers must turn negative `eqpdays` into missing and supply the recorded features in order. Excluding demographics does not establish fairness.
- The script overwrites the existing model, summary, and charts when rerun. Preserve the existing evidence before any authorized rerun.
- Phase B risks: (1) `change_mou` behaves like a signed minute difference of undocumented window rather than the documented percentage, and features' scoring-time availability remains unverified; (2) customers with missing current-period records churn at 69-76% and may already be inactive lines; (3) high redundancy among usage/revenue averages limits interpretation of individual importances; (4) customer value is observed monthly revenue (undocumented units, not margin or lifetime value) and value-weighted ranking assumes untested probability calibration; (5) strategies and the feature experiment were evaluated on a single random split and seed, and the bootstrap reflects validation sampling variability only.
- Accepted in Phase B: expanded training-only EDA; value-aware targeting comparison; break-even analysis. Rejected: `usage_decline_flag` (no evidence of value; availability unverifiable). Excluded by user scope: SQL, time series, clustering, additional algorithms, and extensive tuning.

## Pending work and recommended next action

1. **Decisions needing user approval (open):** (a) delete the stray, un-executed draft `Final Assignment/_phase_b_draft.ipynb`, which must not be submitted; (b) decide whether to delete or retain the temporary folder `audit/scratch_phase_b/` (see handoff); (c) choose the ranking objective to present in the proposal (churners reached versus revenue protected), or present both as pilot arms.
2. Complete the remaining assignment deliverables if authorized: cited external market analysis, the business proposal slides (maximum 15 PDF pages), the references list including the AI chat-history URL, and renaming the notebook to the Omnicampus account name (`[OmnicampusAccountName].ipynb`).
3. Verify with Company A the observation date, feature windows, the real definition of `change_mou`, treatment of customers with missing current-period records, and sample representativeness before making deployment claims. Any out-of-time evaluation or additional modeling remains a pending proposal, not a completed experiment.
4. If a pilot is pursued, design a randomized outreach/control test (risk-only and risk x revenue arms) for incremental churn reduction and margin, including eligibility, consent, fairness, offer costs, and monitoring. No treatment effect has been measured.
5. Re-verify the SHA-256 hashes of the protected files listed in `validation_report.md` (the post-change re-verification was blocked by a permission review), and obtain approval before modifying code, models, data, or submission files, or running expensive training.

## Session handoff

**Completed (Phase B):** created a hashed reference copy of the validated notebook; extended and re-executed `Final Assignment/retention_analysis.ipynb` (data understanding, the `usage_decline_flag` experiment, and expanded marketing/business analysis; updated conclusions and limitations); updated all four audit documents.

**Changed:** `Final Assignment/retention_analysis.ipynb` (final SHA-256 `4023B5BBA3EAC49D57A61A9BBF5A96A9F0F81ABC58EC66FCE8DE8A631D4EFA2D`) and the audit documents. Created `audit/reference/retention_analysis_validated_2026-11-27.ipynb`. Not changed by any recorded write operation: `retention_analysis.py`, `tutorial.ipynb`, both CSVs, the saved model, summary, and charts.

**Validated:** fresh-kernel execution (21 code cells, no errors, 12 figures); the baseline results are identical to the reference notebook; narrative numbers were cross-checked against computed outputs; six new figures were inspected and two layout defects were fixed and rechecked. Details and the check that could not be completed are in `validation_report.md`.

**Temporary files left in place (cleanup was denied by permission review, so nothing was deleted):** `Final Assignment/_phase_b_draft.ipynb` (stray unexecuted draft; remove before submission) and `audit/scratch_phase_b/` (builder script, executed intermediates, and extracted figures). The builder script is incomplete relative to the final notebook (the conclusions, limitations, and chart-layout fixes were applied directly in the notebook) and is not a reproduction recipe.

**Unresolved:** see the risks above and the open decisions in item 1. Approval is also required before major model/data/dependency changes, overwriting existing artifacts, or expensive retraining.

## Phase D update (2026-11-27T17:34:09-06:00)

**Authorization trail.** After an earlier Phase D attempt was blocked, the user explicitly requested the backup copy and defined the development scope. The backup and the notebook edits then succeeded. Official-page fetches were not available in this session and were not retried.

**Completed.**
- Backup `audit/reference/retention_analysis_phaseB_2026-11-27.ipynb` (SHA-256 `EFADC2D4088923DF092D8BD15502070BA4EDFDA626803CD59D8253A7A5E442EF`), identical to its source at copy time. That hash differs from the `4023B5BB…` recorded earlier because the notebook was re-saved by the editor at 17:28:14 before the copy; a content comparison (57 cells; identical sources, outputs, and cell types) against `audit/scratch_phase_b/final_candidate_executed.ipynb` showed no content change. The validated pre-Phase-B notebook remains at `audit/reference/retention_analysis_validated_2026-11-27.ipynb` (`C3A56AD5…`).
- `Final Assignment/retention_analysis.ipynb` extended from 57 to 69 cells (24 code cells, 13 figures) and executed from a fresh kernel without errors; final SHA-256 `A07D808C8A341F96ECBCF230EAE3D6587D4693FA6E128F12A2635D02ED2433C8`. Added: Section 1.1 (market context and external-data methodology, with the access limitation stated); 9.5 customer-value review; 9.6 risk-value segmentation (top 30% predicted risk from validation scores; training-median revenue proxy); 9.7 cutoff sensitivity, contact-list coverage, and pilot-sizing arithmetic; 9.8 retention playbook; 9.9 responsible-AI considerations; and updated Sections 10-11. The validated model, partitions, seed, evaluation, and Phase B results are unchanged.
- `audit/external_data_register.md` created.

**Verified results (validation, with test as confirmation only).** Observed churn is about 67% in both high-risk segments and about 42% in both low-risk segments, so risk, not revenue, separates churn. The risk x revenue contact list draws 50.9% of its contacts from the Low risk / High value segment, which explains its lower churn rate (57.1% versus 76.5% for risk-only). The overlap of risk x value lists across alternative billing fields is only 39-72%. A 2-point churn reduction would need more customers per arm than the High risk / High value segment contains. See `experiment_log.md` and `validation_report.md`.

**Not completed.**
- External sources: no official page could be read, so no licence or definition is verified; no external data used; no external feature considered valid. Market context in the notebook is limited to naming sources as unverified candidates.
- No fairness audit (demographic fields were not accessed).
- Temporary files `Final Assignment/_phase_b_draft.ipynb` and `audit/scratch_phase_b/` still exist and are not deleted; deletion still needs explicit approval of exact paths. `audit/scratch_phase_b/final_candidate_executed.ipynb` is content-identical to the Phase B notebook and should be kept until you are satisfied with Phase D.
- Slides (maximum 15 pages), the references list including the AI chat-history URL, and renaming the notebook to the Omnicampus account name remain outstanding. Any external statistic placed in the slides must first be verified and added to the references.

**Decisions needing your approval.** (a) Read-only fetches of official source pages, or pasted terms text; (b) exact-path deletion of the temporary files; (c) whether to run a fairness audit on demographic fields; (d) whether to add a High risk / High value-only arm to the pilot design.

**Recommended next action.** Prepare the slides and the references list from the notebook's verified results, keep external claims out of the slides until verified, and rename the notebook for submission. The deadline is 11:30 UTC on 2026-11-28.

## Priority structure and P3 update (2026-11-27T17:42:44-06:00)

**Current scope (user-directed): P1-P3 only.**
- **P1 Notebook integrity and completion:** preserve the validated Phase B notebook; authorized backup and edits resolved; maintain reproducibility; validate modifications; preserve model performance.
- **P2 Customer segmentation:** risk-value segmentation, both strategies preserved, threshold sensitivity, evidence-based recommendations, documented assumptions. Implemented in notebook Sections 9.5-9.9 (see the Phase D update above).
- **P3 External data enrichment:** research public sources; verify provenance, definitions, and licences; integrate only where methodologically justified; no predictive integration without valid keys and temporal compatibility.

**Deferred (do not implement in the current phase):**
- **P4** Executive presentation (maximum 15 slides).
- **P5** Final references, Copilot chat-history URL, and required submission filename (Omnicampus account name). The notebook is currently named `retention_analysis.ipynb`.

**P1 status.** Final notebook SHA-256 `5F3E80138AF23B99162D40A15B616535EF96A141FD1949BA4DBB8720945CEA7D` after a further fresh-kernel execution (69 cells; 24 code cells; no errors; 13 figures). Of the 21 Phase B code cells, all are unchanged in source and output (the 9.3 scenario differs only by the random styled-table id and an object address in its text repr; HTML table and printed values are identical). Test ROC AUC 0.670798, precision@10% 0.784, recall@10% 0.158192, and the segment results are unchanged. `retention_analysis.py`, both CSVs, the saved model, the validated reference notebook, and the Phase B backup match their recorded hashes.

**P3 status.** Official pages opened read-only after the user's directive; details in `external_data_register.md`.
- Verified: World Bank dataset terms (CC BY 4.0 with additional dispute terms; attribution format; third-party exceptions), ITU DataHub terms (CC BY-NC-SA 3.0 IGO), Census citation guidance, and the BLS series `CUUR0000SEED03` definition and table.
- HTTP 403 (not verified, not used): OECD terms, CRTC report, FCC report, World Bank indicator page `IT.CEL.SETS.P2`, BLS reuse terms.
- Used in the notebook: three BLS values quoted in Section 1.1 as illustrative US market context (index 55.850 in January 2016, 47.525 in October 2026, a 14.9% fall; +3.0% over the 12 months to October 2026). Year mapping was inferred from the page's graph file name and row count. No BLS file stored; reuse terms unverified.
- Predictive integration: not valid for any source (no matching key, geography, or time period in the customer table). No external feature experiment was run; the validated model is unchanged.

**Still blocked or open (P1-P3).** (a) Verified quantitative external analysis needs an accessible source with verifiable licence; the World Bank and OECD indicator pages and BLS reuse terms returned 403. (b) No fairness audit: demographic fields not accessed. (c) Temporary files `Final Assignment/_phase_b_draft.ipynb` and `audit/scratch_phase_b/` (now including `phase_d_segments.png` and `bls_chart.png`) remain; deletion needs approval of exact paths. (d) Decision pending on adding a High risk / High value-only arm to the pilot design.

## P3 market visualization update (2026-11-27, evening session)

**Completed.** User-approved BLS snapshot created under `data/external/` (two original API responses plus a normalized CSV; 130 monthly observations, January 2016 to October 2026; checksums in `external_data_register.md`) after validation (series ID, continuity, duplicates, annual M13 exclusion, missing values, and a cross-check of all 130 values against the official BLS series page). Notebook Section 1.2 added (analytical question, source and methodology, two-panel figure computed from the local snapshot, interpretation, business relevance, limitations); Section 1.1, the limitations, and the references updated; the earlier "inferred dates" wording removed.

**Results.** Wireless-services CPI fell 14.9% from January 2016 (55.850) to October 2026 (47.525), mostly by April 2017 (-13.8%); 12-month change +3.0% in October 2026 versus -2.1% a year earlier; lowest index 44.678 (June 2026). Market-level only; no claim about churn causes.

**Validation.** Fresh-kernel execution (72 cells, 25 code cells, no errors, 14 figures); all 21 earlier code cells unchanged in source and output; model metrics and segmentation unchanged; protected and snapshot files match recorded hashes; new cell run with network sockets blocked; plotted dates, bar months, and heights verified against the snapshot. Notebook SHA-256 `29B55A939E94BA1F0162963FE828AE73304D43AD99AEDEC2E99DED4A83C51B03`.

**Remaining risks and decisions.** BLS reuse conditions are unverified (terms pages returned 403): keep the snapshot inside the project and do not redistribute it; the notebook needs `data/external/bls_CUUR0000SEED03_2016-01_2026-10.csv` to run on another machine, so the user must decide how that dependency is handled when the notebook is shared. The series is US national and Company A's geography is unverified. Temporary-file cleanup still needs exact-path approval.
  *(Update, feature assessment session: the notebook now skips Section 1.2 with a notice when the snapshot is absent, so the dependency no longer blocks execution; whether to ship the snapshot remains the user's decision.)*

## Feature assessment update (2026-11-27, controlled feature assessment session)

**Status (verified in this session).** Priorities P1-P3 remain current; **P4 (executive presentation, at most 15 slides) and P5 (final references, Copilot chat-history URL, submission filename) remain deferred and were not worked on.**

**Completed.**
- Backup of the notebook before editing: `audit/reference/retention_analysis_preFeatureAssessment_2026-11-27.ipynb` (SHA-256 `29B55A939E94BA1F0162963FE828AE73304D43AD99AEDEC2E99DED4A83C51B03`).
- `audit/feature_inventory.md` created: all 98 predictors plus `churn` and `Customer_ID` (official definition, type, missingness, cardinality, distribution, redundancy, signal, business relevance, model/candidate status, privacy, temporal status, recommendation). Aggregates only.
- Notebook Sections 1.3, 6.2-6.8 and 7.2-7.4 added: training-only screening (missingness patterns, redundancy, univariate signal, categorical relationships, candidate data quality, equipment lifecycle), a pre-specified protocol, five-seed feature-group experiments A-D, a post-hoc ablation, and a decision table. Reproducibility and terminology corrections made (optional BLS cell, dependency list, `change_mou` and `totrev` wording, Section 4.9, citations).

**Changed.** `Final Assignment/retention_analysis.ipynb` (now 104 cells: 37 code, 20 figures; SHA-256 `D42CF0DB6E9BAC7E8B696E77F10F639A5493707FDED5D1D8BFB92BC9B20FE0D5`); `audit/feature_inventory.md` (new); this file and the decision, experiment and validation logs. Scratch scripts and intermediates are in `audit/scratch_feature_assessment/`.

**Current model and configuration (unchanged).** Headline model: validated 19-feature histogram gradient boosting (`max_iter=200, max_leaf_nodes=15, l2_regularization=1.0, random_state=42`, median imputation with missingness indicators), selected by validation precision@10%. Validation: 0.765 precision@10%, ROC AUC 0.675, AP 0.662. Held-out test: ROC AUC 0.670798, AP 0.664146, precision@10% 0.784, recall@10% 0.158192, lift 1.58. No candidate feature was promoted; there is no EXPERIMENTAL CANDIDATE.

**Feature-assessment results (validation, exploratory).**
- Mean precision@10% over five seeds: A baseline 0.7673; B +numeric 0.7688; C +categorical 0.7693; D +engineered 0.7773. Seed-42 change versus A: B +0.008 (interval -0.006 to +0.023), C -0.004 (-0.018 to +0.009), D +0.018 (+0.003 to +0.029). Gain >= 0.010 in 0, 1 and 3 of 5 seeds.
- No group met all pre-specified criteria. D is a **near miss** (met gain, interval, AP and AUC criteria at seed 42; positive in all five seeds; missed the 4-of-5 stability rule). E was not run.
- Post-hoc ablation of D (diagnostic only): removing `usage_trend_ratio` lowers mean precision@10% by 0.009, the others by 0.002-0.004; only `usage_trend_ratio` meets the 0.005 retention threshold; per-seed noise is as large as the effects.
- Training-only screening: missingness is informative by block (e.g. `hnd_webcap` missing: 59.0% churn; recent-change block: 75.5%); 60 numeric pairs with |rho| >= 0.90 and 12 of the 19 validated features inside redundancy groups; `eqpdays` is the strongest univariate signal (AUC 0.575), `hnd_price` the strongest unused one (0.439).

**Validated.** Notebook JSON/`nbformat`; fresh-kernel execution with no errors; 24 of 25 original code cells identical in source and output (the BLS cell changed on purpose and its output is identical); baseline and test metrics unchanged; control reproduces validated metrics; determinism across repeated runs; offline execution with sockets disabled; BLS cell behavior with the snapshot absent, genuine and altered; protected-file hashes. Details: `validation_report.md`.

**Known issues and risks.**
- Feature timing is unverified for every predictor and candidate (no observation date or windows documented); no leakage is confirmed. Random split only.
- The five seeds share one validation set; D was the best of three groups on that set, so its estimate is optimistic.
- Fairness: 23 sensitive/proxy columns excluded without analysis; `hnd_price` and `asl_flag` are proxy-review candidates; no demographic fairness analysis is authorized or performed; retained fields (equipment age, revenue) may still act as proxies.
- Source-document limitation: the Dataset Overview .docx could not be opened by a script this session (OS `PermissionError`, not retried). Inventory definitions come from the earlier read of that file.
- BLS reuse conditions unverified; the snapshot must not be redistributed outside the project. US national series; Company A's geography unverified.
- Prevalence 49.56% (representativeness unknown); `change_mou` definition inconsistent with documentation; the Overview is titled "Winter" while the README says "September" (undocumented observation date).
- Temporary artifacts remain: `Final Assignment/_phase_b_draft.ipynb`, `audit/scratch_phase_b/` (now also holding extracted overview text), `audit/scratch_feature_assessment/`. Deletion needs approval of exact paths.

**Pending / recommended next action.**
1. Decide whether to run a pre-specified **confirmatory test** of `usage_trend_ratio` (alone and with `eqp_age_to_tenure`) on data not used for this selection (for example repeated cross-validation within train plus validation; the held-out test set only once and only after approval), and whether any result would change the headline model (needs your explicit approval; the headline policy is unchanged).
2. Confirm with Company A (or accept as a limitation) the observation date, feature windows (notably `avg3mou` and `avg6mou`), and the meaning of `change_mou`.
3. Decide whether to authorize an aggregate-only fairness audit (currently documented as a limitation).
4. Decide whether the BLS snapshot ships with the notebook (reuse terms unverified) or Section 1.2 is skipped in shared copies.
5. Approve deletion (exact paths) of temporary files, if desired.
6. Earlier compliance-audit findings addressed in this session: F1 (BLS cell now optional), F2 (Section 1.3 added), F5 (feature-selection rationale and Section 4.9 wording; `change_mou` and `totrev` terminology), F6 (citations), and F8 (stale top-of-file status line here). Still open: F3 (market analysis rests on a single US national index) and F4 (feature timing unverified, which cannot be resolved from the files). Findings F7 and F9-F14 were not re-reviewed in this session; re-read the earlier audit before assuming they are closed.
7. P4 and P5 stay deferred until you request them.

**Decisions requiring your approval.** Items 1, 3, 4 and 5 above. Also review three interpretations made in this session (decision log): the seed-stability rule read as "gain >= 0.010 in 4 of 5 seeds", logistic regression not re-run for the feature groups, and the post-hoc near-miss ablation.

**Handoff note for a new session.** Read `AGENTS.md`, `.github/copilot-instructions.md`, this file, and the 2026-11-27 (feature assessment) entries in the three logs; inspect `Final Assignment/retention_analysis.ipynb` and `audit/feature_inventory.md`; verify the hashes above. Do not rerun `retention_analysis.py` (it overwrites its outputs), do not promote any feature to the headline model without approval, and do not use the held-out test set for selection.

## Usage-trend validation update (2026-11-27, Section 7.5 session)

**Status (verified in this session).** P1-P3 remain current; **P4 (executive presentation) and P5 (final references, Copilot chat-history URL, submission filename) remain deferred and were not worked on.** The text above this section is a dated history; this section supersedes the "Pending / recommended next action" of the feature assessment update where they differ.

**Completed.**
- Backup created before editing: `audit/reference/retention_analysis_preUsageTrendCV_2026-11-27.ipynb` (SHA-256 `D42CF0DB6E9BAC7E8B696E77F10F639A5493707FDED5D1D8BFB92BC9B20FE0D5`).
- Notebook Section 7.5 "Confirmatory Assessment of Usage Trend Features" added (objective, hypotheses, feature definition and validation, pre-specified methodology, results, statistical uncertainty, four comparison figures, negative-control findings, decision table, limitations); pointers added to Sections 7.4, 10 and 11 and the references.
- Four options evaluated by training-only repeated stratified CV (5 x 5 folds, 60,000 training customers; 100 of 110 permitted fits): A validated 19 features, B + `usage_trend_ratio`, C + four engineered features, N + permuted-ratio placebo.

**Results (out-of-fold, paired versus A; precision@10% = top 1,200 of 12,000 per fold).** Baseline 0.7512. B +0.0003 (bootstrap 95% interval -0.0044 to +0.0051; corrected interval -0.0081 to +0.0087), C +0.0028 (-0.0019 to +0.0079; -0.0066 to +0.0123), placebo -0.0005 (-0.0030 to +0.0027). No option met the pre-specified criteria; B failed criteria 1-4 (gain, interval, repeats, folds); C is not preferred over B (+0.0025; interval includes zero). The placebo's per-repeat changes (-0.0085 to +0.0057) are as large as those of B and C, so the earlier validation-set gain (group D +0.0175 at seed 42) is consistent with chance plus selection (an inference).

**Decision.** The validated 19-feature histogram gradient boosting model remains the headline model (validation precision@10% 0.765; held-out test precision@10% 0.784, ROC AUC 0.670798). No EXPERIMENTAL CANDIDATE is designated. The pre-specified labels are A RETAIN BASELINE, B and C REQUIRES INDEPENDENT VALIDATION (a mechanical consequence of a tiny positive mean change; the substantive finding is that H1 is not supported), N reference only.

**Changed.** `Final Assignment/retention_analysis.ipynb` (123 cells, 43 code, 24 figures; SHA-256 `8CF17E2C9B05F453E2309C32D4C49F87E857785FC512E8309DF1A897F51B1EBE`); `audit/feature_inventory.md` (regenerated; statuses and update history); the four audit logs. Model artifacts and the held-out test set untouched.

**Validated.** All 37 earlier code cells have unchanged source (35 identical outputs; 2 differ only in a timing column and a pandas text width); baseline and test metrics unchanged; placebo verified in all folds; budget respected (asserted); determinism across three executions, including one with network calls blocked; protected-file hashes match. Details: `validation_report.md`.

**Known issues and risks.**
- The CV is a robustness check, not independent confirmation: same sample and split, 25 folds that are not independent samples, resolution about +/-0.005; feature timing unverified (zero-usage customers may already be inactive); no fairness analysis.
- A transient scikit-learn `UserWarning` (`sklearn.utils.parallel.delayed`) appeared in model-fit cells in some executions (not in the installed one); it changed no result; cause not identified. It may reappear when the notebook is re-run.
- Earlier open items unchanged: BLS reuse terms unverified; Dataset Overview .docx unreadable by script this session (inventory definitions from the earlier read); findings F3 and F4 open; findings F7 and F9-F14 not re-reviewed.
- Temporary artifacts remain: `Final Assignment/_phase_b_draft.ipynb`, `audit/scratch_phase_b/`, `audit/scratch_feature_assessment/` (deletion needs approval of exact paths).

**Recommended next action.** Stop the feature search and keep the validated model as the analytical basis for the deliverable. Remaining decisions for you: (1) whether to test `usage_trend_ratio` again if Company A supplies a later cohort or verified feature windows (same protocol); (2) whether to authorize an aggregate-only fairness audit; (3) whether the BLS snapshot ships with the notebook; (4) whether to delete the temporary artifacts (exact paths); (5) a report-only look at the held-out test set is possible but not recommended (it cannot change the decision rules and would spend the reserved set). P4 and P5 stay deferred until you request them.

**Handoff note for a new session.** Read `AGENTS.md`, `.github/copilot-instructions.md`, this file, and the "usage-trend CV" entries in the three logs; inspect the notebook (Section 7.5) and `audit/feature_inventory.md`; verify the hashes above. Do not run `retention_analysis.py`, do not promote any feature, and do not use the held-out test set for selection.

## Consolidation note (2026-11-27, final model-selection wording)

**Status.** The final model decision for the feature work is recorded: the validated 19-feature histogram gradient boosting model remains the headline model (Option A, retained because additional features did not demonstrate sufficient incremental value). Option B (`usage_trend_ratio`) and Option C (four engineered features) are not adopted and are not shown to be inferior; their label REQUIRES INDEPENDENT VALIDATION is the pre-specified rule's mechanical output and means "not demonstrated". Option N (permuted placebo) is retained as an experimental negative control. No experimental candidate is designated. This note supersedes the wording of the recommendation above: "stop the feature search" means no further work on these features is planned in this project, not that they were shown to be inferior. P4 and P5 remain deferred.

**Changed.** Markdown only in `Final Assignment/retention_analysis.ipynb`: the Section 7.5.9 decisions rewritten and one cell added ("Final decision summary and business interpretation"). Backup: `audit/reference/retention_analysis_preDecisionWording_2026-11-27.ipynb` (SHA-256 `8CF17E2C9B05F453E2309C32D4C49F87E857785FC512E8309DF1A897F51B1EBE`). **Current notebook SHA-256 `65AC7A42FE42F0BE6393C9DB1057A3AB581A610FF6DE1A62217F591FEEC02B85`** (124 cells, 43 code, 24 figures; all code cells and outputs identical to the backup). No experiments were run and no code, data, or model artifact was changed.

**Supporting evidence.** Out-of-fold precision@10% 0.7512 (A), 0.7515 (B, +0.0003, bootstrap -0.0044 to +0.0051), 0.7540 (C, +0.0028, -0.0019 to +0.0079), 0.7507 (N, -0.0005); criteria not met by B or C; details in the notebook (Section 7.5), `experiment_log.md` and `decision_log.md`.

**Remaining risks.** The CV is a robustness check, not independent confirmation (same sample and split; resolution about +/-0.005); feature timing unverified; no fairness analysis; random rather than chronological split; retention effect unmeasured.

**Future validation requirements (only if the question is reopened).** An independent labeled cohort or documented feature windows from Company A; a pre-specified re-test of `usage_trend_ratio` under the same protocol; an explicit decision by the user before any change of headline model.

**Open decisions for the user (unchanged).** Aggregate-only fairness audit; whether the BLS snapshot ships with the notebook; deletion of temporary artifacts (exact paths); a report-only look at the held-out test set is possible but not recommended.

## Academic refactor update (2026-11-27, structural and narrative refactoring)

**Status.** P1-P3 remain current; **P4 (executive presentation) and P5 (final references, Copilot chat-history URL, submission filename) remain deferred; no presentation file was created.** The headline model is unchanged: the validated 19-feature histogram gradient boosting model. No analysis, feature, algorithm, seed, partition or hyperparameter changed.

**Completed.**
- Backup before editing: `audit/reference/retention_analysis_preAcademicRefactor_2026-11-27.ipynb` (SHA-256 `65AC7A42FE42F0BE6393C9DB1057A3AB581A610FF6DE1A62217F591FEEC02B85`).
- Notebook refactored for an academic and educational style: coherent progression from business context to limitations; evidence labels (OBSERVED, VALIDATED, ASSUMED, UNVERIFIED); interpretations after Sections 4.1-4.5 (Section 4.4 values now generated by the notebook); model-comparison and held-out-test interpretations; new Section 7.6 "Model Selection Summary"; an evidence-chain table in Section 10; no existing section renumbered.
- Code reorganized: grouped imports in a setup cell after the title; 87 single-responsibility code cells (previously 43; longest cell 57 lines instead of 123); shared helpers defined once; experiment protocols placed before results; BLS section split into guarded cells (still optional).

**Changed.** `Final Assignment/retention_analysis.ipynb` (180 cells: 87 code, 93 Markdown; 24 figures; **SHA-256 `04CDD0593C9C1F80CD329A33BD10D45530C8A1CFABCA61133F86D81BB0E46429`**); this file and the decision and validation logs. `experiment_log.md` and `feature_inventory.md` are unchanged because no experiment or feature status changed.

**Validated.** Fresh-kernel execution without errors; 163 of 170 output items identical to the backup (every model metric, experiment, segmentation, scenario and break-even result), with the 7 differences being two intended figure changes, two new display-only tables and three fit-time columns; AST comparison shows only consolidated imports, the split BLS guard, two figure tweaks and two display cells changed; optional BLS handling tested (absent with network blocked, altered, genuine); protected-file hashes match. Details: `validation_report.md`.

**Known issues and risks.** The notebook is longer to scroll (more, smaller cells). Interpretations are descriptive and inherit the unverified feature timing, random (non-chronological) split, and the absence of a fairness analysis. `README.docx` and the Dataset Overview .docx remained unreadable by script (OS `PermissionError`); the review used the earlier complete reads. The transient scikit-learn `delayed` warning may recur in some runs without affecting results. Earlier open items are unchanged (BLS reuse terms, fairness audit, temporary files, findings F3/F4).

**Presentation-preparation inventory (for the deferred P4; the notebook remains the source of truth; no slides or presentation files created).** Constraints to respect later: at most 15 slides including references and dividers; model name, evaluation metric and score stated explicitly in text; citations on slides and in the reference list; AI chat-history URL in the submission (P5).
- *Key analytical findings:* churn rises with equipment age, 40.8% to 56.2% across training quartiles (Section 4.4); informative missingness, with customers missing current-period or recent-change fields churning at 69-76% (Section 4.8); histogram gradient boosting validation precision@10% 0.765 versus 0.622 for logistic regression (Section 7); held-out precision@10% 0.784 versus 0.496 random (lift 1.58), recall@10% 0.158, ROC AUC 0.671, average precision 0.664 (Section 8); observed churn 22.2% to 76.5% across validation risk deciles (Section 9.1); churn tracks risk, not revenue, in the risk-value segmentation (about 67% versus 42%; Section 9.6).
- *Key visualizations (notebook figures):* target distribution (Section 4.1); churn by equipment-age and usage-change quartile (4.4); missing-value blocks (4.8); feature-group forest plot (7.2); paired cross-validation differences with placebo and stability across repeats (7.5.7, figures 2 and 3); ROC, precision-recall and top-10% comparison (8.1); risk deciles (9.1); targeting strategies (9.2); risk-value segmentation (9.6); the BLS market-context chart (1.2, if the snapshot is used).
- *Methodological decisions:* training-only EDA; stratified 60/20/20 split with seed 42 and a test partition used once after selection; selection by validation precision@10%; pre-specified adoption criteria; placebo negative control; sensitive and proxy columns excluded; BLS data used as illustrative context only.
- *Model comparisons and statistical results:* logistic regression versus gradient boosting (Section 7); the validation feature-group comparison and the usage-trend cross-validation with paired-bootstrap and corrected intervals (Sections 7.2, 7.5, 7.6); B +0.0003, C +0.0028, placebo -0.0005 versus A in precision@10%.
- *Business recommendations:* rank customers and contact up to capacity; choose the ranking objective explicitly; run a randomized pilot with risk-only, risk x revenue and optional High risk / High value arms plus controls, sized per Section 9.7; confirm observation date and feature windows with Company A (Section 10).
- *Limitations to state:* random split and unverified feature timing; unusually high and possibly sampled prevalence; no treatment-effect evidence (scenarios are assumptions); no fairness analysis; one US market series that is illustrative only; the feature-selection evidence is exploratory, validation and robustness evidence, not independent confirmation (Sections 7.6, 11).

**Recommended next action.** Review the refactored notebook once end to end (Sections 1, 4, 7.6, 8 and 10 carry the main narrative additions). Then decide the open items above (fairness audit, BLS snapshot distribution, temporary-file cleanup with exact paths). P4 and P5 stay deferred until requested.

**Beamer blueprint update (2026-11-27, P4).** Created `presentation/beamer_presentation_blueprint.md` (SHA-256 A131B5A8C0CF85B343236E10B1457E3BA12C5ECF880587DC30D40EE507F0BDE0 at creation): a 15-slide, slide-by-slide specification (design system, narrative arc, figure register with export recipe, quantitative-claims register, reference list with verification status, build checklist). No `.tex` file, figure export or other presentation file was created; no LaTeX toolchain is installed here, so compilation is untested. The notebook was not modified (hash 04CDD059...6429 unchanged). Open decisions for the user: (1) approve re-rendering the nine selected notebook figures at slide size with identical data (needed for legibility; includes relabeling Figure 7.2 groups B/C/D to Numeric/Categorical/Engineered to avoid clashing with Options B/C/N); (2) market-analysis scope (only one US BLS series exists; accept as illustrative or authorize more verified sources); (3) supply the Omnicampus account name and AI chat URL (P5, placeholders only); (4) verify citations [5] Efron and Tibshirani, [6] Nadeau and Bengio (volume/pages) and [7] Wilson (end page) before submission. **Next action:** on approval, build `presentation/main.tex` and the figure export per the blueprint's Section 11.

**Beamer source implemented (2026-11-27, P4 build; NOT compiled).** After the user's approval of the build, created `presentation/main.tex` (exactly 15 frames; SHA-256 `6EA0A6E403B62E56B194F1B7534EB1504A0DD273A57B67FCCC85544F3C5226CE`), `presentation/references.bib`, `presentation/figures/` (10 vector PDFs, about 0.4 MB, from 9 notebook figures), `presentation/export_figures.py`, `presentation/static_checks.py` and `presentation/README.md`. The blueprint (SHA-256 A131B5A8...BDE0), the notebook (04CDD059...6429) and every protected file are unchanged. No LaTeX was installed or run, so **compilation, page fit and the visual appearance of every slide are unverified**.
- **Completed.** Slide-by-slide source following the blueprint (slide titles shortened to two lines); reusable macros for evidence tags, evidence strip, citations, footer tracker; native TikZ diagrams on slides 2, 4, 7 and 14; booktabs tables on slides 4, 7, 8, 10, 11, 13 and 14; hand-written reference list with keys matching `references.bib`; presenter notes as hidden `\note` blocks; figure export script with equality assertions.
- **Changed.** Only the new files under `presentation/`; the audit logs (this file, `decision_log.md`, `validation_report.md`).
- **Validated (static only).** 15 frames; all 10 figure files present and used; relative paths; figure PDF sizes equal placement widths; balanced braces and environments; packages declared; citation keys, numbering and list order consistent (9 of 9); every numeric token found in the notebook, 27 key claims checked in context; forbidden wording absent; minimum explicit font size 8 pt. Figures: the replay of the notebook code reproduced all 9 selected figures pixel-for-pixel (max difference 0) and all plotted data are identical after restyling (10 of 10 exports). Details: `validation_report.md`.
- **Remaining unresolved.** (1) Compile with pdfLaTeX and fix overflow (densest slides 2, 6, 8, 9, 11, 13, 14; body heights were budgeted by hand to about 60 mm). (2) Placeholders: author name and Omnicampus account name (slide 1, PDF file name) and the AI chat-history URL (slide 15, `references.bib`). (3) Verify references [2] BLS reuse terms, [6] Nadeau and Bengio (volume, issue, pages), [7] Wilson (end page) and the Dataset Overview wording [1]. (4) Market analysis is limited to one US BLS series (gap G1). (5) Feature timing, observation date, representativeness and fairness remain unverified.
- **Decisions requiring user approval.** Whether the BLS-only market scope is acceptable; whether body type of 9-10 pt (instead of the blueprint's 13-14 pt, which cannot fit a 160 mm frame) is acceptable; identity items for P5.
- **Interpretation recorded.** The figure export replays the notebook's own plotting code, which refits the models with the notebook's seeds in a scratch process (184 s); this was treated as consistent with "do not retrain models" because no model, parameter, feature or artifact was changed or saved and the replay was verified to be identical to the stored outputs. If the user reads the instruction more strictly, the exported PDFs can be discarded and the original notebook PNGs used instead.
- **Recommended next action.** Compile `presentation/main.tex` (Overleaf or local TeX Live), inspect all 15 pages, fix overflow, supply the P5 items, then export `<OmnicampusAccountName>.pdf`.

## Beamer layout QA and compilation update (2026-11-28, P4 visual QA)

- **Completed.** Audited baseline compiled PDF (`presentation/main.pdf`, rendered to `presentation/build/qa_before/`), which showed `Overfull \vbox` on all 15 slides (`6.3pt` to `56.2pt`), `Overfull \hbox` on Slide 14 (`5.96pt`, `8.06pt`), and `Underfull \hbox` warnings on Slides 8 and 10. Applied surgical layout fixes to `presentation/main.tex` (reclaimed header/footer vertical footprint, switched `\slidehead` to natural height with `\nointerlineskip` rule and conditional tag row, added `\figmaxh` height caps with `keepaspectratio` inside `\figfile`, tightened TikZ vertical geometry and wrapped wide diagrams in `\resizebox`, fixed table columns/padding, switched Slide 15 URLs to `\urlstyle{same}`, and replaced rigid vertical spacers with `\vfill` where appropriate). Recompiled cleanly into `presentation/build/main.pdf` via two `pdflatex` passes and visually verified all 15 pages in `presentation/build/qa_after/`.
- **Hashes.** Rollback baseline `presentation/main.tex`: `6ea0a6e403b62e56b194f1b7534eb1504a0dd273a57b67fccc85544f3c5226ce`. Updated `presentation/main.tex`: `1347658bdc01cea2f0212f54a03152c565198191ffe3884425999100cbd9faa7`. Compiled `presentation/build/main.pdf`: `1a43f7f31a85f67b7e3be2873f65a961cc45610a13125bd1f6763628ed3b3270` (15 pages, 729,759 bytes / ~0.70 MB). All protected files (`retention_analysis.ipynb`, `retention_analysis.py`, `Client.csv`, `Record.csv`, `retention_model.joblib`, `beamer_presentation_blueprint.md`) verified unchanged against recorded SHA-256 hashes.
- **Validated.** Zero `Overfull \vbox`, zero `Overfull \hbox`, zero `Underfull \hbox`, and zero errors/warnings in `presentation/build/main.log`; all hard checks in `presentation/static_checks.py` passed (15 frames, 0 unmatched numeric tokens vs notebook, 9/9 citations, 3 expected placeholders, minimum explicit font size `8.0 pt`, forbidden wording absent); all 15 rendered PNGs in `presentation/build/qa_after/` inspected with zero text overlap or clipping. Note: the pre-fix PDF at `presentation/main.pdf` was left untouched; the verified build is `presentation/build/main.pdf`.
- **Remaining open items (P5 & external checks).** (1) Supply author name, Omnicampus account name, and AI chat-history URL (3 placeholders in Slides 1 & 15 and `references.bib`), then recompile and rename final PDF/notebook to `<OmnicampusAccountName>.pdf` / `<OmnicampusAccountName>.ipynb`. (2) Verify references [2] BLS reuse terms, [6] Nadeau & Bengio volume/issue/pages, [7] Wilson end page, and [1] Dataset Overview wording. (3) Earlier open decisions remain unchanged (market scope, fairness audit, BLS snapshot distribution, temporary-file cleanup with exact paths).
- **Recommended next action.** Review `presentation/build/main.pdf`, supply the three P5 identity/URL values, recompile, and export `<OmnicampusAccountName>.pdf` before the submission deadline.
