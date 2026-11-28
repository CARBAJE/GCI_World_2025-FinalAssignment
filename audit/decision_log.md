# Decision log

Preserve earlier entries. Add the date, decision, concise rationale, evidence, and any approval or uncertainty for future material decisions.

## 2026-11-27 - Retention prioritization

- **Decision:** Frame the analysis around churn 31-60 days after observation and prioritize the top 10% for outreach.
- **Rationale:** Align the prediction task with a fixed contact budget; precision at the budget is directly interpretable as observed churners per contact.
- **Evidence:** `Final Assignment/ENG_Company _A_ Dataset Overview.docx`, `Final Assignment/retention_analysis.py`, and `Final Assignment/retention_analysis_outputs/analysis_summary.txt`. The 10% capacity is an analytical assumption, not a confirmed operating constraint.
- **Limits:** Prediction is not a treatment effect; actual feature timing and population prevalence require confirmation.

## 2026-11-27 - Select model using validation data

- **Decision:** Compare logistic regression and histogram gradient boosting on validation precision at 10%, refit the winner on train plus validation, then evaluate on the held-out test split. Validation ROC AUC is the tie-breaker.
- **Rationale:** Choose the model against the outreach objective while keeping a final evaluation set.
- **Evidence:** Script and saved summary above; the recorded winner is histogram gradient boosting. Random splits do not establish temporal generalization.

## 2026-11-27 - Persistent audit documentation

- **Decision:** Use `AGENTS.md` for project-wide guidance, `.github/copilot-instructions.md` as the Copilot bootstrap, and `audit/` for the state and append-preserving logs.
- **Rationale:** Make verified state and evidence available across sessions without altering analysis artifacts.
- **Evidence:** Current user request and the files created in this documentation task. There was no pre-existing root instruction or audit file at these paths.

## 2026-11-27 - Notebook as primary analysis deliverable

- **Decision:** Create `Final Assignment/retention_analysis.ipynb` as a self-contained implementation, leaving `retention_analysis.py`, source datasets, and earlier result artifacts in place.
- **Rationale:** The assignment accepts a reproducible notebook, and the user requested the notebook as the primary deliverable. Keeping its code in cells makes the analytical narrative reviewable without an import/exec wrapper.
- **Implementation:** Retain the established 19-feature, 60/20/20 stratified split, seed 42, median imputation with missing indicators, logistic-regression and histogram-gradient-boosting candidates, validation selection by precision at 10%, and one held-out test evaluation. Add training-only numeric/categorical EDA and rendered evaluation charts. Do not write trained-model or chart files from notebook cells.
- **Evidence:** `Final Assignment/retention_analysis.ipynb` was executed top-to-bottom in a fresh kernel; results match `retention_analysis_outputs/analysis_summary.txt`. See `audit/validation_report.md`.
- **Limits:** Notebook performance remains based on the same random split; this conversion does not establish temporal validity, representativeness, or causal effect.

## 2026-11-27 - Phase B scope and reference copy

- **Decision:** Proceed with the user-approved Phase B scope: focused training-only data understanding, one exploratory engineered feature, and expanded marketing/business interpretation, while preserving the validated models, partitions, seed, and evaluation methodology. SQL, time series, clustering, additional algorithms, and extensive tuning are excluded.
- **Rationale:** The Phase A curriculum assessment found these gaps to be the most valuable and the other techniques unjustified by the data (single cross-sectional snapshot; one local source pair).
- **Evidence:** User approval message of 2026-11-27 (Phase B); `audit/reference/retention_analysis_validated_2026-11-27.ipynb` preserves the validated notebook (SHA-256 `C3A56AD58EC59168BDF231C49D270B3711F1D2AFD6FDF6156D3CA9F1C6CB6575`).

## 2026-11-27 - Holdout-protection correction to EDA

- **Decision:** Plot the Section 4.1 target distribution from the training partition only and label the supplied-extract prevalence in Section 3 as descriptive.
- **Rationale:** The pre-Phase-B chart used all rows including held-out test labels. No model selection used the test set, but outcome-informed exploration should not touch held-out labels.
- **Evidence:** Phase A review of the validated notebook; training prevalence is 49.56%, identical to the full-sample 49.562% at the displayed precision. No metric or conclusion changed.

## 2026-11-27 - `usage_decline_flag` rejected

- **Decision:** Do not add `usage_decline_flag` to the headline model.
- **Rationale and evidence:** (1) Decision rules were fixed before the experiment: validation precision@10% gain >= 0.010, paired-bootstrap 95% interval above zero, and no drop above 0.002 in average precision or ROC AUC. (2) The flag changed no histogram-gradient-boosting validation score; for logistic regression precision@10% changed by -0.0015 (interval -0.0115 to +0.0080). (3) Its source `change_mou` has an undocumented window and behaves like a signed minute difference rather than the documented percentage, so temporal availability cannot be verified and the feature is not production-safe. Results: `experiment_log.md`.
- **Limits:** One validation split and seed; a negative result for this feature does not rule out other engineered features, which were not tested.

## 2026-11-27 - Value-aware targeting presented as pilot arms, not a settled choice

- **Decision:** Present risk-only and risk x monthly revenue as two candidate outreach strategies and recommend testing both in a randomized pilot with no-contact controls.
- **Rationale:** They optimize different objectives (validation: 76.5% churn rate among contacted and 39.9 revenue of churners per contact versus 57.1% and 82.8). Treatment effectiveness and calibration of probabilities are unmeasured, and revenue is only a proxy for customer value. Break-even prevented fractions are shown instead of assuming an effect size.
- **Evidence:** Executed notebook Sections 9.1-9.4; strategy selection used validation only, with test results as confirmation.
- **Pending user decision:** which objective to feature in the proposal.

## 2026-11-27 - Notebook edits made directly; temporary files retained

- **Decision:** The conclusions, limitations, and two chart-layout fixes were written directly into the notebook rather than into the temporary builder script, after an attempted builder edit was declined by a permission review. The temporary draft and scratch folder were not deleted because the deletion request was denied.
- **Consequence:** `audit/scratch_phase_b/build_phase_b.py` does not reproduce the final notebook and must not be treated as source of truth. The notebook is the source of truth. Deletion of `Final Assignment/_phase_b_draft.ipynb` and `audit/scratch_phase_b/` requires user approval.

## 2026-11-27 - Phase D: external sources limited to unverified market-context candidates

- **Decision:** Use no external data. Name seven public sources in Section 1.1 as unverified candidates, class context only, and do not merge any into the customer table.
- **Rationale:** Official pages could not be opened (denied by the environment; not retried or worked around), so licences and definitions are unverified, and search excerpts alone are not relied upon. Customer-level integration would be invalid: the customer table has no country, date, ZIP, or standard-geography key, and the roughly 20 market labels map to no administrative geography.
- **Evidence:** `audit/external_data_register.md`; notebook Section 1.1.
- **Limits:** The notebook contains no quantitative market analysis. External figures must be verified before use in the slides.

## 2026-11-27 - Phase D: risk-value segmentation with provisional thresholds

- **Decision:** Segment customers into four groups using the user-approved provisional thresholds: high risk is the top 30% of validation predicted risk from the training-fit model; high value is revenue proxy above the training median (non-negative `rev_Mean`, missing as zero, cutoff 48.19). Thresholds were fixed before results were inspected; the test partition was scored with the fixed cutoffs and used only for confirmation.
- **Alternatives examined:** sensitivity over high-risk share 20/30/40% and value percentile 40/50/60 (validation only); billing-field alternatives for the value proxy.
- **Outcome:** Keep `rev_Mean` as the transparent baseline; do not build a composite value score because no evidence supports weights. Both existing strategies (risk-only; risk x revenue) are preserved and neither is selected.
- **Rationale for presenting risk x revenue with caution:** about half of its contacts come from the Low risk / High value segment (churn about 42%); it is not a high-risk, high-value list and is not an incremental-profit estimate.
- **Rejected/not done:** composite value score; fairness audit (demographic fields not accessed); external features.

## 2026-11-27 - Phase D: backup and in-place execution

- **Decision:** Back up the notebook before editing, edit it in place, and execute it in place with `nbconvert --execute --inplace`.
- **Rationale:** The user explicitly authorized the backup and development scope; the backup preserves the pre-edit state and the validated Phase B reference remains intact.
- **Evidence:** Backup hash equals the source hash at copy time; see `validation_report.md` for the explanation of the changed byte hash.

## 2026-11-27 - P3: use only verified, citation-level external evidence

- **Decision:** After the user directed P3, official pages were opened read-only. Keep all external sources as context only. Quote three BLS wireless-services CPI values (CUUR0000SEED03) in notebook Section 1.1 as illustrative US market context, with attribution; store no BLS data file; do not use the World Bank mobile-subscription indicator; run no external feature experiment.
- **Rationale:** The BLS series definition and table were verified from the official data page, but BLS reuse terms returned HTTP 403 and Company A's geography is undocumented, so storing or redistributing the data and any quantitative integration were not justified. The World Bank terms (verified) say third-party indicators can carry different terms in indicator metadata, and the indicator metadata page returned HTTP 403. No valid matching key, geography, or time period exists for customer-level integration.
- **Evidence:** `audit/external_data_register.md` (update dated 2026-11-27). The year labels in the BLS table were inferred from the page's graph file name and row count; a third-party summary's reported 12-month changes were reproduced but are not an official source.
- **Alternatives not taken:** storing the BLS series locally and charting it (licence unverified); retrieving World Bank or ITU indicator data (metadata unverified; ITU is non-commercial share-alike; separate approval needed for downloads).
- **Priority scope recorded:** P1-P3 current; P4 (presentation) and P5 (final references, chat-history URL, submission filename) deferred, per user instruction.

## 2026-11-27 - P3: store a validated BLS snapshot and add a two-panel market chart

- **Decision:** After the user's approval, store the original BLS API responses and a normalized CSV under `data/external/`, and add notebook Section 1.2 with a two-panel chart (monthly index level; 12-month percentage change) computed only from the local snapshot. External values are not customer-level features and are not joined to any customer record.
- **Rationale:** The official API provides explicit `year`/`period` fields, removing the earlier reliance on row positions, and all 130 values also match the official series web page. A local snapshot makes the notebook reproducible offline.
- **Evidence:** `audit/external_data_register.md` (update dated 2026-11-27, evening); `audit/validation_report.md`.
- **Alternatives not taken:** live API call at run time (breaks offline reproducibility); hard-coding values in the notebook (same redistribution question without provenance); World Bank or ITU indicator data (metadata unverified).
- **Constraint accepted:** BLS reuse conditions remain unverified (pages returned HTTP 403). The snapshot is kept inside the project and is not to be redistributed until they are resolved; the register states that the licence is not confirmed.
- **Correction recorded:** the earlier statement in notebook Section 1.1 that years were inferred from row positions was replaced, since dates are now taken from explicit API fields.
- **Not done (scope):** no change to the model, segmentation, algorithms, or scenarios; no slides; no renaming; no deletion of temporary files.

## 2026-11-27 (feature assessment) - Controlled feature assessment: protocol and scope

- **Decision:** After the user's Phase C approval, assess whether any of 12 approved candidates (4 numeric: `hnd_price`, `uniqsubs`, `actvsubs`, `totrev`; 4 categorical: `hnd_webcap`, `dualband`, `refurb_new`, `asl_flag`; 4 engineered: `eqp_age_to_tenure`, `usage_trend_ratio`, `recurring_charge_share`, `revenue_instability`) adds value beyond the validated 19-feature model, under rules fixed in notebook Section 6.8 before any candidate experiment was run.
- **Protocol (as implemented):** configurations A (baseline) and B/C/D (adding one group), E (combination) only if at least two groups succeed; histogram gradient boosting with the validated settings; five model seeds (42-46) on the validated train/validation split; primary metric validation precision@10%; criteria: gain >= 0.010 at seed 42, paired-bootstrap 95% interval (500 resamples) above zero, gain >= 0.010 in at least 4 of 5 seeds, and average precision and ROC AUC each not lower by more than 0.002 (checked at seed 42 and on the five-seed mean); data-quality gate; no confirmed leakage; proxy/fairness gate. Budget cap 70 model fits, enforced in code. Held-out test labels not used.
- **Interpretations made by the agent (flag for review):** (1) "improvement holds across at least four of five seeds" was read as a gain of at least 0.010 in 4 of 5 seeds (the stricter reading; "positive in 4 of 5" would be weaker and is reported alongside); (2) logistic regression was not re-run for the feature groups (it was not the selected model and is sensitive to heavy-tailed ratios); (3) the average-precision and ROC AUC criteria were applied at seed 42 and on the five-seed mean.
- **Evidence:** notebook Sections 6.2-7.4; `audit/experiment_log.md` (feature assessment entry); `audit/validation_report.md`.
- **Constraint:** the five seeds share one validation set and are not independent tests; HGB's default early stopping (`early_stopping='auto'`, 10% internal validation split above 10,000 rows) was verified at runtime (fitted iterations 119, 200 and 147 for seeds 42-44 in a pre-check), so seed changes training behavior.

## 2026-11-27 (feature assessment) - Outcome: no candidate adopted; engineered group is a near miss

- **Decision:** Adopt no candidate; keep the validated 19-feature histogram gradient boosting model as the headline model. No feature is labeled EXPERIMENTAL CANDIDATE.
- **Rationale and evidence (validation, five seeds):** mean precision@10% 0.7673 (A), 0.7688 (B numeric), 0.7693 (C categorical), 0.7773 (D engineered). Seed-42 change versus A: B +0.0080 (interval -0.0058 to +0.0230), C -0.0035 (-0.0175 to +0.0093), D +0.0175 (+0.0032 to +0.0293). Gain of at least 0.010 in 0, 1 and 3 of 5 seeds (B, C, D). D satisfied the gain, interval, average-precision and ROC AUC criteria at seed 42 and was positive in all five seeds, but missed the seed-stability rule; E was therefore not run.
- **Post-hoc diagnostic (labeled):** because D missed only the stability rule, a leave-one-feature-out ablation was added after seeing results (20 fits; 40 of 70 in total). It cannot change any decision. Mean precision@10% drop on removal: `usage_trend_ratio` 0.0091, `revenue_instability` 0.0044, `eqp_age_to_tenure` 0.0033, `recurring_charge_share` 0.0019; only `usage_trend_ratio` meets the pre-set retention threshold (0.005). Per-seed standard deviations (0.005-0.009) are as large as the effects.
- **Selection risk:** D was the best of three groups compared on the same 20,000 validation customers, so its estimate is optimistic. A confirmatory test on data not used for this selection would be needed before any claim; it was not run (needs approval).
- **Approval needed (open):** whether to run a pre-specified confirmatory test of `usage_trend_ratio` (alone and with `eqp_age_to_tenure`) and how (for example repeated cross-validation within train plus validation; held-out test used once, only after approval).

## 2026-11-27 (feature assessment) - Sensitive and proxy variables stay excluded; no fairness analysis

- **Decision:** Keep 23 sensitive or proxy columns out of every model and compute no outcome statistic for them (`ethnic`, `marital`, `kid0_2`, `kid3_5`, `kid6_10`, `kid11_15`, `kid16_17`, `income`, `ownrent`, `dwlltype`, `dwllsize`, `HHstatin`, `numbcars`, `adults`, `lor`, `forgntvl`, `truck`, `rv`, `infobase`, `creditcd`, `crclscod`, `area`, `prizm_social_one`). Treat `hnd_price` and `asl_flag` as proxy-review candidates: they were tested as approved, but any group containing them could not have been adopted on statistics alone.
- **Rationale:** the user's Responsible AI instruction; no demographic fairness analysis was authorized. Excluding sensitive fields does not remove proxy risk through retained fields (equipment age, revenue), which is documented as a limitation.
- **Outcome:** neither proxy-review candidate reached the fairness gate because their groups did not meet the statistical criteria.

## 2026-11-27 (feature assessment) - Notebook reproducibility and terminology corrections

- **BLS dependency (finding F1):** the BLS cell now skips with a printed notice when the optional snapshot is missing or its SHA-256 differs from the recorded value; no substitute data are created and no other cell depends on it. The intro cell lists required inputs (`telecom/Client.csv`, `telecom/Record.csv`), the optional snapshot, and packages (now including `scipy`, used for clustering in Section 6.3).
- **Business problem (F2):** new Section 1.3 states why retention and why churn is the target using observed evidence only; no company-level loss or intervention benefit is asserted.
- **Terminology (F5, review items):** `change_mou` is described as inconsistent with its documented definition with an unknown true definition; `totrev` is described as documented only as "Total revenue" (window unstated); Section 4.9 no longer says the 19-feature set is "appropriate" but a workable, not demonstrated-optimal, starting set.
- **Citations (F6):** added the tutorial notebook, Wilson (1927), Mann-Whitney (1947), Pedregosa et al. (2011) with the scikit-learn `HistGradientBoostingClassifier` page, and Fleiss, Levin and Paik (2003) for the normal-approximation planning arithmetic; the Efron-Tibshirani entry now covers Sections 7.1-7.3. Bibliographic details were checked against web sources on 2026-11-27 (Wiley product page for Fleiss et al., 3rd ed., September 2003; JSTOR listing for Wilson, JASA 22(158), June 1927, pp. 209-; Project Euclid for Mann-Whitney, Ann. Math. Statist. 18(1), 50-60; JMLR for Pedregosa et al., 12, 2825-2830). The end page of Wilson (212) was not visible in the retrieved snippet, so the user should confirm that detail before submission; the scikit-learn class page was opened and shows the `early_stopping='auto'` default.
- **Section 6:** renamed "Feature Assessment and Selection"; the earlier `usage_decline_flag` specification and Section 7.1 experiment are preserved unchanged.

## 2026-11-27 (feature assessment) - Source-document limitation

- **Issue:** `ENG_Company _A_ Dataset Overview.docx` could not be opened by a script in this session (operating-system `PermissionError`, not retried). Official definitions in `audit/feature_inventory.md` come from the complete read of that document earlier in the same session (text kept in the session log and `audit/scratch_phase_b/_overview_defs.txt`). Re-verify against the document if it becomes readable.

## 2026-11-27 (usage-trend CV) - Approved protocol for evaluating `usage_trend_ratio`

- **Decision:** After the user's Phase C approval, evaluate four options on the training partition only: A (validated 19 features), B (A + `usage_trend_ratio`, primary), C (A + the four engineered features, secondary) and N (A + a permuted placebo of the ratio, negative control). Protocol and decision criteria were written into notebook Section 7.5 before any model of that section was fitted and were not changed afterwards.
- **Protocol:** `RepeatedStratifiedKFold(n_splits=5, n_repeats=5, random_state=42)` on the 60,000 training customers (25 folds; 48,000 train / 12,000 test per fold); identical folds, validated HGB settings, model seed 42 (paired early-stopping split), preprocessing fitted inside each fold; no tuning. Placebo: ratio values shuffled separately among each fold's training rows and held-out rows (`numpy.random.default_rng([42, fold_id])`), labels never used in construction. Budget: 100 fits of the 110 permitted; the optional validation-set experiments were not run. Validation and test partitions unused.
- **Uncertainty:** paired customer bootstrap (500 draws; decision interval), Nadeau-Bengio corrected resampled interval (variance factor 1/25 + 12,000/48,000; conservative), per-repeat summaries. The 25 folds are not independent samples; no independent confirmation is claimed.
- **Criteria for B (all required for PROMISING EXPERIMENTAL CANDIDATE):** mean precision@10% gain >= 0.010; bootstrap lower bound > 0; positive in >= 4 of 5 repeats; positive in >= 60% of folds; average precision and ROC AUC not lower by more than 0.002; positive pooled gain after excluding potentially inactive or undefined customers (avg3mou == 0 or undefined ratio); quality gate passed and no confirmed leakage. Mean gain > 0 with failed criteria gives REQUIRES INDEPENDENT VALIDATION; otherwise REJECT. C is preferred over B only if C - B >= 0.005 with the bootstrap interval excluding zero. A is always RETAIN BASELINE as the headline model.
- **Agent interpretations (flag for review):** criterion 6 operationalized as a positive pooled point estimate on the stratum (weak test; also passed by the placebo); the placebo's result is interpretive only; the decision interval is the pooled bootstrap, not the corrected interval.
- **Evidence:** notebook Section 7.5; `experiment_log.md`; `validation_report.md`.

## 2026-11-27 (usage-trend CV) - Outcome: validation-set gain not reproduced; baseline retained

- **Decision:** Retain the validated 19-feature model as the headline model. Designate no EXPERIMENTAL CANDIDATE. Do not pursue `usage_trend_ratio` or the four-feature engineered group further unless new independent data become available.
- **Evidence (out-of-fold, paired against A, 25 folds):** B +0.0003 (bootstrap 95% interval -0.0044 to +0.0051; corrected -0.0081 to +0.0087); C +0.0028 (-0.0019 to +0.0079; -0.0066 to +0.0123); placebo N -0.0005 (-0.0030 to +0.0027; -0.0082 to +0.0072). C - B +0.0025 (-0.0013 to +0.0058), so C is not preferred. B met criteria 5-7 and failed 1-4; C met 4-7 and failed 1-3; N failed 1-4. B - N +0.0008 (-0.0049 to +0.0054).
- **Labels produced by the pre-specified rule:** A RETAIN BASELINE; B and C REQUIRES INDEPENDENT VALIDATION (mechanical: the rule gives this label to any positive mean change that fails a criterion; B's change of +0.0003 equals placebo noise); N reference only. Substantively: H1 (B >= 0.010) not supported, H0 retained; H2 (C beats B by >= 0.005) not supported; H3 (placebo has no effect) consistent with the data.
- **Interpretation:** a column with no information produces per-repeat changes of -0.0085 to +0.0057, so gains of 0.005-0.010 in one comparison can arise from chance; the earlier validation result for group D (+0.0175 at seed 42; mean +0.0100) is consistent with chance plus selection of the best of three groups (an inference, not proven). The ratio has a clear univariate association with churn (AUC 0.477; 75.5% churn at ratio 0; 61.7% for (0, 0.5]) but appears to add little beyond `avg3mou`, `avg6mou`, `mou_Mean` and `change_mou` already in the model (a hypothesis, not tested).
- **Remaining uncertainty:** resolution is about +/-0.005 (effects below roughly +0.005 cannot be detected); timing unverified (zero-usage customers may already be inactive); same sample and split; one estimator and hyperparameter setting by design; no fairness analysis.
- **Next action options (need approval):** (1) stop feature work and use the validated model; (2) if Company A can provide a later cohort or verified feature windows, re-test B with this protocol; (3) one report-only comparison on the held-out test set is possible but is not recommended because it cannot change the outcome of the criteria and would use the reserved set.

## 2026-11-27 (consolidation) - Final model-selection decision for the feature work

- **Decision:** The validated 19-feature histogram gradient boosting model (Option A) is the final headline model for the feature-assessment work. No experimental candidate is designated. No new experiment was run for this entry; it consolidates the results recorded above and in the notebook (Sections 7.2-7.5).
- **Option A, retained:** additional features did not demonstrate sufficient incremental value; none met the pre-specified criteria. This describes the available evidence and does not claim the model is production-ready.
- **Option B (+ `usage_trend_ratio`), not adopted:** the improvement was negligible (+0.0003; bootstrap 95% interval -0.0044 to +0.0051; corrected -0.0081 to +0.0087) and statistically uncertain, indistinguishable from the placebo (B - N +0.0008, -0.0049 to +0.0054); criteria 1-4 failed. Not shown to be inferior: effects below about +0.005 cannot be detected with this design.
- **Option C (+ four engineered features), not adopted:** the improvement was small (+0.0028; -0.0019 to +0.0079) and criteria 1-3 failed; not preferred over B (C - B +0.0025, -0.0013 to +0.0058). Not shown to be inferior: the conservative corrected interval (-0.0066 to +0.0123) does not exclude +0.010.
- **Option N (permuted placebo), retained as an experimental negative control:** no gain, failed criteria 1-4; calibrates the size of apparent changes from an uninformative column (per-repeat -0.0085 to +0.0057). Not a deployment candidate.
- **Clarification of earlier wording (history preserved):** the phrase "Do not pursue `usage_trend_ratio` or the four-feature engineered group further unless new independent data become available" in the entry "Outcome: validation-set gain not reproduced; baseline retained", and the later recommendation to "stop the feature search", mean that no further work on these features is planned in this project. They do not state that B or C were shown to be inferior. The labels REQUIRES INDEPENDENT VALIDATION for B and C are the mechanical output of the pre-specified rule and mean "not demonstrated".
- **Business rationale (notebook Section 7.5.9, "Final decision summary and business interpretation"):** no demonstrated performance gain (+0.0028 is about 6 contacts per 2,000, far below the fold standard deviation of about 0.011); fewer features and model inputs (32 versus 34 and 40); fewer derived fields to document, recompute and monitor, with no zero-denominator rules; uncertainty that includes zero; no added dependence on fields whose windows are undocumented.
- **Remaining risks:** feature timing unverified (zero-usage customers may already be inactive); random split; no fairness analysis; the CV is a robustness check on the same sample and not independent confirmation.
- **Future validation requirements (if the question is reopened):** an independent labeled cohort or documented feature windows from Company A; a pre-specified re-test of `usage_trend_ratio` under the same protocol (training-only repeated CV with placebo, then an approved single confirmatory comparison); an explicit decision by the user before any change of headline model.
- **Evidence:** notebook Section 7.5; `experiment_log.md` (usage-trend CV entry); `validation_report.md` (2026-11-27 consolidation entry).

## 2026-11-27 (academic refactor) - Structural and narrative refactoring of the notebook

- **Decision:** After the user's approval, refactor `Final Assignment/retention_analysis.ipynb` for academic and educational clarity without any new modeling: improve the narrative flow, split long code cells into single-responsibility cells, group imports in one setup cell, define shared helpers once, and make experiment protocols precede results. No new algorithm, feature, hyperparameter or assumption was introduced; section numbering was preserved and only Section 7.6 was added.
- **Backup:** `audit/reference/retention_analysis_preAcademicRefactor_2026-11-27.ipynb`, SHA-256 `65AC7A42FE42F0BE6393C9DB1057A3AB581A610FF6DE1A62217F591FEEC02B85` (equal to the notebook immediately before the edit; new file). **Installed notebook SHA-256 `04CDD0593C9C1F80CD329A33BD10D45530C8A1CFABCA61133F86D81BB0E46429`.**
- **Narrative changes:** a short analytical roadmap and the OBSERVED / VALIDATED / ASSUMED / UNVERIFIED evidence labels in the introduction; a problem-development paragraph in Section 1; Section 1.1 condensed (the full source audit stays in `audit/external_data_register.md`); a "what the data contain and what they do not" paragraph in Section 3; evidence-based interpretations (observed finding, quantitative evidence, implication, business relevance) after Sections 4.1-4.5; the Section 4.4 historical values ("prior verified run") replaced by values generated by the notebook itself (new display of group means and medians); outdated Section 4.5 text corrected (the field is evaluated as a candidate in Section 7.2); duplicate Section 4.4/4.7 titles resolved; a rationale paragraph for the 19 features in Section 5; the case for evaluating both models and an interpretation of their validation comparison in Section 7; new Section 7.6 "Model Selection Summary" (evidence-type table, selection path, a table generated from the computed Section 7.2 and 7.5 results, the moved decision and business-interpretation text); an interpretation of the held-out test results in Section 8; a bridge paragraph in Section 9; an evidence-chain table in Section 10 and a tidied feature-selection paragraph.
- **Code restructuring:** 43 to 87 code cells (124 to 180 cells in total); longest code cell 123 to 57 lines. Imports grouped in one setup cell after the title (specialized SciPy clustering imports kept in Section 6.3); duplicates removed; the BLS cell split into three guarded cells (optional dependency preserved); configuration, environment report and data loading, validation, cleaning, partitioning and summary separated; shared helpers (`wilson_interval`, `top_capacity_metrics`, `validation_summary`) defined once after the Section 5 partitions; the validation-bootstrap constants, bootstrap indices and `paired_precision_differences` moved into the Section 6.8 protocol so that the protocol precedes the results; the Sections 7.1, 7.2, 7.5 and 9 cells split along configuration / helpers / execution / aggregation / uncertainty / figure lines; one figure per cell in Section 7.5.7; docstrings unified. No function signature, calculation, return value, seed, fold definition, model setting or random-number sequence was changed (verified; see `validation_report.md`).
- **Visual changes (presentation only):** Section 4.1 bar-label overlap fixed (y-axis headroom); Section 8 fonts enlarged. No plotted value changed.
- **Not done:** no variable renames (decided with the user); no new analysis; no presentation files.
- **Remaining issues:** the notebook has more, smaller code cells (87), which is a trade-off for single-responsibility cells; the Section 4.4/4.5 and Section 10 interpretations are written from computed outputs but remain descriptive; the earlier open items (fairness audit, BLS reuse terms, temporary files, unverified feature timing) are unchanged.
- **Evidence:** `validation_report.md` (2026-11-27 academic-refactor entry); `project_state.md`.

## 2026-11-27 - Beamer presentation blueprint (P4)
- **Decision:** Specify the presentation as a 15-slide deck (no divider or agenda slides; a footer tracker gives orientation), 16:9 Beamer, navy/steel-blue/muted-orange palette on white, hand-written reference list, three native TikZ diagrams, booktabs tables, evidence tags OBSERVED / VALIDATED / ASSUMED / UNVERIFIED. Option A retained; Options B and C described as "not demonstrated", never as inferior.
- **Rationale:** README limit of 15 slides including references; the sample decks were used only as design inspiration (their density, stock imagery, mixed fonts and dataframe screenshots are to be avoided).
- **Evidence:** `presentation/beamer_presentation_blueprint.md`; every number cross-checked against the notebook (hash 04CDD059...6429).
- **Pending approval:** figure re-rendering at slide size; market-analysis scope; P5 items.

## 2026-11-27 - Beamer presentation source (P4 build; not compiled)

- **Decision:** Implement the blueprint as `presentation/main.tex` (pdfLaTeX, exactly 15 frames, no agenda, divider or appendix frames) with `references.bib`, `figures/`, `export_figures.py`, `static_checks.py` and `README.md`. Do not compile and do not install LaTeX (user instruction). Option A remains the headline model; B and C are "not demonstrated", never "rejected" or "inferior".
- **Design decisions and rationale:** (1) body text 9-10 pt, tables 8.5-9 pt, TikZ nodes 8.5 pt, titles 15 pt (blueprint 13-14 pt body and 11 pt nodes cannot fit a 160 mm frame with the required content; 9 pt on 160 mm is about 19 pt on a 13.33 in slide; nothing below 8 pt); (2) slide titles shortened to two lines, central messages unchanged; (3) titles, evidence tags, strip and footer set by macros (`\slidemeta`, `\slidehead`, footline) so that frames stay uniform; (4) reference list written by hand and mirrored in `references.bib`, citation keys mapped to numbers by `\citeset`; (5) presenter notes as hidden `\note` blocks; (6) held-out segment churn rates stated in text on slide 12 because the notebook figure shows validation only; (7) scenario table on slide 13 labelled as the risk-only list on the held-out test (as notebook Section 9.3), ASSUMED.
- **Figure preparation (approved nine figures):** the notebook was executed as an in-memory copy from a fresh kernel (network blocked, notebook file untouched, nothing written to the project) with a hook that pickles each figure at `plt.show()`; 24 figures captured; the 9 selected figures were verified pixel-identical to the stored notebook PNGs; each was then restyled (size, fonts, label wording, panel selection, palette) with an assertion that every plotted array and axis limit is unchanged; saved as vector PDF. Relabelling (documented in `presentation/README.md`): F16 B/C/D to Numerical/Categorical/Engineered; F19 and F23 short option labels; notebook green recoloured navy/slate; F21 ROC and top-10% bar only; F24 churn panel only; F01 source line moved to a slide footnote.
- **Interpretation to confirm:** replaying the notebook code refits the models (same seeds, no change, nothing saved). This was judged consistent with "do not retrain models" and with the instruction to re-render figures from the validated results; it is flagged here in case the user intended a stricter reading.
- **Placeholders (not invented):** author name, Omnicampus account name, AI chat-history URL.
- **Remaining risks:** layout never rendered; references [2], [6], [7] and the Dataset Overview wording need verification; market analysis is a single US BLS series; feature timing, observation date, representativeness unverified; no fairness audit.
- **Evidence:** `presentation/README.md` (static validation results); `validation_report.md` (2026-11-27 Beamer source entry); `project_state.md`.

## 2026-11-28 - Beamer layout QA and compilation fixes (P4)

- **Decision:** Resolve all vertical/horizontal overflow, table justification, and footer-collision defects in `presentation/main.tex` through structural Beamer layout adjustments while preserving all analytical numbers, citations, evidence tags, 15-slide count, 16:9 palette, and 8 pt minimum font floor. Compile the verified output to `presentation/build/main.pdf`.
- **Key layout changes and rationale:**
  - Header/footer geometry: switched `\slidehead` from a fixed `11.5mm` `\parbox` and paragraph-mode `\rule` to a natural-height `13.5pt/15pt` title block with `\nointerlineskip\hbox{\rule...}` and a conditional evidence-tag row (omitted on Slide 15), plus a `6.4mm` single-line footer with a `49mm` source column. Recovers ~8–14 mm of usable vertical space per slide without shrinking content below 8 pt.
  - Figure height constraints: extended `\figfile` to pass `height=\figmaxh,keepaspectratio` (preserving `width=#2` compatibility with `static_checks.py`) and set slide-specific `\figmaxh` caps on Slides 3, 5, 6, 8, 9, 11, 12, and 13 (`33mm`–`46mm`).
  - TikZ and column hygiene: tightened TikZ vertical node height (`8.8mm`) and row offsets (`-12.5mm`/`-11.8mm`), wrapped diagrams on Slides 2, 4, 7, and 14 in `\resizebox`, fixed Slide 14's `UNVERIFIED` callout line break, and ensured explicit `[T]` column gutters totaling `<= 0.97\textwidth`.
  - Tables and references: replaced justified narrow `p{...}` columns on Slides 8 and 10 with clean `lrr` / `clrlp{46mm}` (`\raggedright` + `\tabularnewline`) layouts inside `\resizebox` where needed; removed unintended `\resizebox` upscaling on Slides 13–14 tables; applied `\urlstyle{same}` on Slide 15 so long URLs wrap cleanly in proportional sans-serif.
- **Evidence:** `presentation/build/main.log` (zero `Overfull`/`Underfull`/warning/error messages), `presentation/build/qa_before/` vs `presentation/build/qa_after/` (all 15 slides visually inspected), `presentation/static_checks.py` (all hard checks passed), and `audit/validation_report.md` (2026-11-28 entry).
- **Limits:** Pre-fix `presentation/main.pdf` remains untouched in `presentation/`; P5 placeholders (author name, Omnicampus account, AI chat-history URL) remain unresolved pending user input.
