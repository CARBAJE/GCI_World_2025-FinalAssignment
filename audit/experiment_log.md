# Experiment log

Preserve earlier entries. For future authorized experiments record purpose, dataset, code and configuration, split, environment, metrics, results, failures, and artifact paths. Unknown historical results must remain unknown.

## 2026-11-27 - Churn model comparison and held-out evaluation

- **Status:** Completed in the preceding session; exact run start time was not recorded.
- **Data:** `Final Assignment/telecom/Client.csv` and `Record.csv`; 100,000 matched customers, 49.56% churn. Target is churn 31-60 days after observation.
- **Method:** `Final Assignment/retention_analysis.py`; stratified random 60/20/20 train/validation/test split, seed 42, 19 operational features, median imputation with missing indicators. Negative equipment ages are set to missing before modeling.
- **Candidates:** Logistic regression with scaling versus histogram gradient boosting (`max_iter=200`, `max_leaf_nodes=15`, `l2_regularization=1.0`); selection on validation precision at top 10%, with ROC AUC tie-breaker. Winner refit on train plus validation.
- **Validation:** Logistic precision@10% 0.622, ROC AUC 0.596, average precision 0.575; boosting precision@10% 0.765, ROC AUC 0.675, average precision 0.662.
- **Test:** Boosting precision@10% 0.784 (1,568/2,000), recall@10% 0.158, ROC AUC 0.671, average precision 0.664, accuracy 0.617. Majority-class accuracy 0.504; random expected precision 0.496.
- **Environment observed in that session:** Python 3.14.6; pandas 3.0.3; scikit-learn 1.9.0; matplotlib 3.11.0.
- **Artifacts:** `Final Assignment/retention_analysis_outputs/analysis_summary.txt`, two PNG charts, and `retention_model.joblib`. Running the script again overwrites these artifacts.
- **Limitations:** No temporal holdout or confirmed feature-availability audit; population representativeness and treatment effect are unknown. No failed model experiment is recorded in the available evidence; this is not proof that none occurred.

## 2026-11-27 - Notebook reproduction and expanded EDA

- **Status:** Completed; fresh-kernel `nbconvert --execute` run, with all 13 code cells completing and six PNG figures rendered.
- **Purpose and implementation:** Make the existing analysis the primary notebook deliverable and improve its analytical narrative. `Final Assignment/retention_analysis.ipynb` independently loads the same local CSVs and contains the code; it does not call the Python script or save/overwrite a model or charts.
- **Reused configuration:** Same 100,000-customer one-to-one join, 19 features, 133 negative equipment ages converted to missing, stratified 60/20/20 split (seed 42), median imputation with missing indicators, logistic regression and histogram gradient boosting, validation precision@10% selection, and test procedure.
- **Added EDA:** Table structure/dtypes, target distribution, missingness, training numeric distributions, equipment-age and usage-change quartile churn rates, and a descriptive training `dualband` segment view. Plot-only numeric cap is the training 99th percentile; underlying values are unchanged. Categorical view does not add fields to the existing model.
- **Environment:** Python 3.14.6; pandas 3.0.3; NumPy 2.4.6; scikit-learn 1.9.0; matplotlib 3.11.0.
- **Results:** Validation candidate precision@10% and ROC AUC remained 0.622/0.596 for logistic regression and 0.765/0.675 for histogram gradient boosting. Held-out values reproduced: ROC AUC 0.670798, average precision 0.664146, accuracy 0.61695, precision@10% 0.784 (1,568/2,000), recall@10% 0.158192, random expected precision 0.4956, and lift 1.581921. The 5% prevention scenario remained 16,425 billing units net before offer costs; it is hypothetical.
- **Artifacts:** Executed notebook `Final Assignment/retention_analysis.ipynb`. Existing script, dataset files, saved model, and previous charts/summary were not overwritten.
- **Limits:** Same random holdout as the reference run; no new model experiment, temporal validation, treatment experiment, or market research was conducted. Notebook run emitted a Windows ZeroMQ/Proactor event-loop `RuntimeWarning`, but all cells completed successfully.

## 2026-11-27 - Phase B: exploratory `usage_decline_flag` experiment

- **Status:** Completed (fresh-kernel notebook execution). Held-out test data were not used.
- **Hypothesis and criteria (fixed before execution):** Adding the flag improves ranking at 10% capacity. Evidence of value requires validation precision@10% gain >= 0.010 (about one binomial standard error at 2,000 contacts), a paired-bootstrap 95% interval above zero, and no drop larger than 0.002 in average precision or ROC AUC. Even if met, the flag would remain exploratory while temporal availability is unverified.
- **Configuration:** Same 60/20/20 stratified partitions and seed 42; feature set A = 19 validated features; B = A + `usage_decline_flag` (1 if `change_mou` < 0, 0 if >= 0, missing if missing; fixed rule, no learned parameters). Both candidate pipelines unchanged and refit on the training partition; selection rule unchanged. Paired bootstrap: 500 resamples of the validation partition, seed 42. Control: set A reproduced the validated validation precision@10% for both models (assertion in the notebook).
- **Results (validation):**

| Feature set | Model | Precision@10% | Recall@10% | Average precision | ROC AUC |
|---|---|---:|---:|---:|---:|
| A | Logistic regression | 0.6215 | 0.1254 | 0.5746 | 0.5963 |
| A | Histogram gradient boosting | 0.7650 | 0.1543 | 0.6624 | 0.6747 |
| B | Logistic regression | 0.6200 | 0.1251 | 0.5752 | 0.5970 |
| B | Histogram gradient boosting | 0.7650 | 0.1543 | 0.6624 | 0.6747 |

  Paired bootstrap for precision@10% (B minus A): logistic regression -0.0015 (95% interval -0.0115 to +0.0080); histogram gradient boosting 0.0000 (interval 0 to 0; no validation score changed, 0 of 20,000). The selected model was histogram gradient boosting under both feature sets.
- **Decision:** Criteria not met; temporal availability unverified; flag rejected. Headline model unchanged.
- **Failed/negative result:** the engineered feature produced no benefit. Interpretation (technical, untested): the tree ensemble already splits on `change_mou`, and the gap between logistic regression and gradient boosting is not explained by a missing zero threshold.
- **Environment:** Python 3.14.6; pandas 3.0.3; NumPy 2.4.6; scikit-learn 1.9.0; matplotlib 3.11.0.
- **Exploration prior to the experiment (disclosure):** Scratch computations on the training partition (correlations, univariate AUC, missingness, `change_mou` definition) and on the validation partition (profile of the highest-risk decile using a training-fit model) informed the narrative. The held-out test partition was not scored or examined before the notebook's pre-existing final evaluation. The notebook was executed several times during development (an initial draft, an updated draft, and a final execution after chart-layout fixes); all produced identical metrics.

## 2026-11-27 - Phase B: targeting strategies and break-even analysis

- **Status:** Completed analysis (not a model experiment); strategy comparison on validation, test as confirmation.
- **Method:** Selected model fitted on the training partition scored the validation partition. Strategies at 10% capacity: random contact (expected), risk only, and predicted probability x non-negative monthly revenue (missing revenue treated as zero). Break-even prevented fraction = total cost per contact / (revenue of churners reached per contact x 30% margin x 6 months), using the held-out test strategy results.
- **Validation results:** random 49.6% churn rate among contacted, 10% of churners, 28.7 revenue of churners per contact; risk-only 76.5%, 15.4%, 39.9; risk x revenue 57.1%, 11.5%, 82.8 (median contact revenue 131 versus 44 for risk-only; list overlap 19.4%). **Test (confirmation):** 49.6%/28.5, 78.4%/39.8, 55.0%/80.4.
- **Break-even (test):** 2 / 5 / 10 billing units per contact: random 3.9% / 9.7% / 19.5%; risk-only 2.8% / 7.0% / 13.9%; risk x revenue 1.4% / 3.5% / 6.9%. The 2.8% differs slightly from the 2.75% in the existing scenario because missing revenue is treated as zero here.
- **Limits:** One random split; revenue (undocumented units) is a proxy for value; probability calibration untested; treatment effectiveness unknown; offer costs are assumptions.

## 2026-11-27 - Phase D: customer-value review, risk-value segmentation, and pilot sizing

- **Status:** Completed analysis, no new model fitted. Segmentation and strategy comparisons use the validation partition; the held-out test partition was scored with the training-fit model and fixed cutoffs for confirmation only. No external data were used.
- **Configuration:** Same partitions and seed 42. Risk scores from the selected model fitted on the training partition only (histogram gradient boosting). High risk = top 30% of validation scores (cutoff 0.571). High value = revenue proxy above the training median of non-negative `rev_Mean` with missing treated as zero (cutoff 48.19). Environment as before (Python 3.14.6; pandas 3.0.3; NumPy 2.4.6; scikit-learn 1.9.0; matplotlib 3.11.0).
- **Customer-value review (training):** Spearman correlation with `rev_Mean`: `avg6rev` 0.906, `totmrc_Mean` 0.751, `totrev` 0.546, `months` -0.049, revenue-instability ratio 0.264. Replacing `rev_Mean` in the risk x value ranking gave list overlap with the `rev_Mean` list of 71.9% (`avg6rev`), 44.8% (`totmrc_Mean`), 39.0% (`totrev`); churn among contacted 0.563-0.576; mean `rev_Mean` of contacted 149.9 (baseline) versus 135.8, 110.6, 106.3.
- **Segments (validation):**

| Segment | Customers | Share | Mean predicted risk | Observed churn | Mean revenue proxy |
|---|---:|---:|---:|---:|---:|
| High risk / High value | 2,765 | 13.8% | 0.647 | 67.2% | 84.8 |
| High risk / Low value | 3,235 | 16.2% | 0.655 | 67.0% | 31.2 |
| Low risk / High value | 7,171 | 35.9% | 0.426 | 41.7% | 85.5 |
| Low risk / Low value | 6,829 | 34.1% | 0.439 | 42.4% | 32.0 |

  Test confirmation: observed churn 64.8%, 67.2%, 42.2%, 42.8% in the same order.
- **Sensitivity (validation, nine cutoff combinations):** High risk / High value share 7.5-22.2% with observed churn 64.9-69.7%; High risk / Low value share 8.2-25.6% with churn 63.7-73.0%.
- **Contact-list composition (validation, 10% capacity):** risk-only = 45.1% High risk / High value and 54.9% High risk / Low value; risk x revenue = 49.0% High risk / High value and 50.9% Low risk / High value. Share of each segment contacted: risk-only 32.6% and 33.9% (high-risk segments); risk x revenue 35.5% (High risk / High value) and 14.2% (Low risk / High value).
- **Pilot sizing (normal approximation, 5% significance, 80% power; planning arithmetic):** customers per arm for a 2 / 3 / 5-point absolute churn reduction: High risk / High value 8,785 / 3,932 / 1,434; High risk / Low value 8,808 / 3,942 / 1,437.
- **Interpretation:** Churn tracks predicted risk, not revenue; the risk x revenue list is dominated by lower-risk, high-value customers; the choice of value field changes who is contacted but barely changes how many contacted customers churn; single-segment pilots are underpowered for small effects.
- **Failed/negative results:** none experienced in execution. The composite value score and fairness audit were not attempted.
- **Limits:** One random split; cutoffs are provisional; probabilities may be uncalibrated; revenue is not margin or lifetime value; the pilot calculation assumes the segment churn rate and hypothetical effects.

## 2026-11-27 (feature assessment) - Training-only screening and controlled feature-group experiments

- **Purpose:** determine whether 12 approved candidate features add meaningful incremental value over the validated 19-feature histogram gradient boosting model, without assuming that more features help. Exploratory; no production-readiness claim.
- **Data and split:** `Client.csv` joined to `Record.csv` (100,000 customers); negative `eqpdays` set to missing; stratified 60/20/20 split, seed 42 (60,000 / 20,000 / 20,000). Screening statistics use the training partition only; experiments fit on training and score on validation. Held-out test labels were not used. 23 sensitive/proxy columns: no outcome statistic computed.
- **Code and configuration:** notebook Sections 6.2-6.8 and 7.2-7.4 in `Final Assignment/retention_analysis.ipynb` (built from `audit/reference/retention_analysis_preFeatureAssessment_2026-11-27.ipynb` by the scratch scripts in `audit/scratch_feature_assessment/`). Estimator: `HistGradientBoostingClassifier(max_iter=200, max_leaf_nodes=15, l2_regularization=1.0)` with `random_state` in {42, 43, 44, 45, 46}; median imputation with missingness indicators; categorical candidates one-hot encoded with an explicit "Missing" level (`handle_unknown="ignore"`); engineered features are fixed rules with undefined denominators left missing. Pre-specified protocol and criteria: decision log, same date.
- **Environment:** Python 3.14.6, pandas 3.0.3, NumPy 2.4.6, scikit-learn 1.9.0, SciPy 1.18.0, matplotlib 3.11.0 (Windows).
- **Training-only screening results (aggregates):**
  - 98 predictor columns (77 numeric, 21 categorical); 23 sensitive/proxy set aside; 75 screened (70 numeric, 5 categorical). 21 screened columns have missing values in 7 patterns. Churn when missing: `hnd_webcap` 59.0% (n = 6,097); `change_mou` block 75.5% (548); `rev_Mean` block 68.6% (223); six-month averages 41.3% (1,720); `hnd_price` 38.5% (538); `eqpdays` 34.6% (81); training average 49.6%.
  - 60 numeric pairs with |Spearman rho| >= 0.90 in 14 groups; 12 of the 19 validated features lie in such groups.
  - Univariate AUC: `eqpdays` 0.575 (largest |AUC - 0.5| = 0.075), `hnd_price` 0.439, `uniqsubs` 0.526, `totrev` 0.520, `actvsubs` 0.513; approximate no-association band +/-0.005.
  - Categorical churn by level (training): `hnd_webcap` missing 59.0%, WC 56.4%, WCMB 47.1%; `dualband` N 54.2%, Y 48.5%, T 42.6%; `refurb_new` R 53.4%, N 48.9%; `asl_flag` Y 41.6%, N 50.9%.
  - Data quality: all 12 candidates pass the gate (<= 20% missing; not constant; categorical with at least two levels of >= 1%). Engineered: `eqp_age_to_tenure` median 0.95, >1 for 14.0%; `usage_trend_ratio` undefined for 3.6%; `recurring_charge_share` > 1 for 32.4%, 14 negatives; `revenue_instability` undefined 2.9%, zero 19.3%. About 0.05% of customers have `avg3mou` more than twice `avg6mou` (windows undocumented).
  - Equipment lifecycle: tenure vs equipment-age Spearman rho 0.45; churn by `eqp_age_to_tenure` decile from 38.0% (D1) to 55.2% (D7), 51.2% (D10).
- **Experiment results (validation, 20,000 customers; precision@10% = top 2,000):**

| Configuration | Mean precision@10% (5 seeds) | Seeds 42-46 | Mean AP | Mean ROC AUC | Model inputs |
|---|---|---|---|---|---|
| A baseline (19) | 0.7673 (sd 0.0064) | 0.7650, 0.7680, 0.7620, 0.7635, 0.7780 | 0.6606 | 0.6728 | 32 |
| B + numeric (4) | 0.7688 | 0.7730, 0.7675, 0.7680, 0.7595, 0.7760 | 0.6642 | 0.6798 | 37 |
| C + categorical (4) | 0.7693 | 0.7615, 0.7725, 0.7635, 0.7745, 0.7745 | 0.6646 | 0.6792 | 46 |
| D + engineered (4) | 0.7773 | 0.7825, 0.7700, 0.7765, 0.7750, 0.7825 | 0.6636 | 0.6750 | 40 |

  Control: A at seed 42 reproduces the validated validation metrics (precision@10% 0.765, ROC AUC 0.675). Change versus A (seed 42, paired-bootstrap 95% interval): B +0.0080 (-0.0058, +0.0230); C -0.0035 (-0.0175, +0.0093); D +0.0175 (+0.0032, +0.0293). Five-seed mean change: B +0.0015, C +0.0020, D +0.0100; seeds with a gain >= 0.010: 0, 1, 3; seeds positive: 2, 3, 5. Recall@10% changes at seed 42: +0.0016, -0.0007, +0.0035. Average precision and ROC AUC never declined (seed-42 AP +0.0035/+0.0039/+0.0010; AUC +0.0063/+0.0059/+0.0003). Fit time about 0.8-0.9 s per model; mean fitted boosting iterations 144.0 (A), 156.0 (B), 108.6 (C), 148.8 (D).
- **Outcome:** no group met all criteria; D failed only the seed-stability rule (3 of 5 seeds >= 0.010). E not run. All 12 candidates not adopted.
- **Post-hoc ablation (diagnostic only, group D; 20 fits):** mean precision@10% drop when a feature is removed: `usage_trend_ratio` 0.0091 (sd 0.0086), `revenue_instability` 0.0044 (0.0049), `eqp_age_to_tenure` 0.0033 (0.0079), `recurring_charge_share` 0.0019 (0.0069). Seed-42 bootstrap intervals of the drop: (+0.0022, +0.0290), (-0.0008, +0.0190), (+0.0045, +0.0260), (-0.0010, +0.0220).
- **Budget:** 40 of 70 permitted model fits (20 for A-D, 20 for the ablation).
- **Failed or negative results:** B, C, D (and therefore E and the pre-specified ablation) did not meet the criteria; no execution failures in the final run. During development, a first execution produced figures with uninformative single-customer levels and a no-association band drawn over the bars; both were corrected before the notebook was installed. A separate attempt to read the Dataset Overview .docx failed with an operating-system `PermissionError` (not retried).
- **Limits:** one validation split shared by all comparisons and seeds; the best of three groups was selected on the same data (optimistic); bootstrap reflects validation sampling only; feature timing unverified for every candidate; no fairness analysis; logistic regression not re-run for feature groups; no significance test for secondary metrics.

## 2026-11-27 (usage-trend CV) - Training-only repeated cross-validation of `usage_trend_ratio` with placebo control

- **Purpose:** test whether the validation-set lead for `usage_trend_ratio` (found post hoc in group D) holds on training customers outside the discovery, alone (B) and with the other three engineered features (C), against a permuted placebo (N). Exploratory robustness check, not independent confirmation.
- **Data and split:** training partition only (60,000 customers; seed-42 stratified 60/20/20 split unchanged). `RepeatedStratifiedKFold(5, 5, random_state=42)` = 25 folds, 48,000 train / 12,000 held-out each; every customer held out once per repeat. Validation and test partitions not used.
- **Code and configuration:** notebook Section 7.5 (built from `audit/reference/retention_analysis_preUsageTrendCV_2026-11-27.ipynb`, SHA-256 `D42CF0DB6E9BAC7E8B696E77F10F639A5493707FDED5D1D8BFB92BC9B20FE0D5`, by `audit/scratch_feature_assessment/build_usage_trend.py`). `HistGradientBoostingClassifier(max_iter=200, max_leaf_nodes=15, l2_regularization=1.0, random_state=42)` with median imputation and missingness indicators fitted inside each fold. Feature sets: A 19; B + `usage_trend_ratio`; C + `eqp_age_to_tenure`, `usage_trend_ratio`, `recurring_charge_share`, `revenue_instability`; N + permuted ratio (separate shuffles within each fold's training rows and held-out rows; seed `[42, fold_id]`; labels unused). Placebo verification passed in all 25 folds and both parts: identical sorted values and missing counts, AUC against churn 0.493-0.513, |Spearman| with the original ratio <= 0.024. Environment: Python 3.14.6, pandas 3.0.3, NumPy 2.4.6, scikit-learn 1.9.0, SciPy 1.18.0, matplotlib 3.11.0.
- **Budget:** 100 model fits (4 options x 25 folds) of 110 permitted (asserted in code).
- **Feature validation (training only):** ratio undefined for 3.55% (avg6mou missing 2.87%, zero 0.68%); 604 customers (1.01%) exactly 0; median 1.013, 99th percentile 1.75, maximum 3.0; 29 customers (0.048%) above 2; univariate AUC 0.477 (0.461-0.485 within avg6mou quintiles); churn 75.5% at ratio 0, 61.7% for (0, 0.5], 53.6% for (0.5, 0.8], 47-48% for 0.8-1.25, 50.0% for (1.25, 2]; max |rho| with validated features 0.31; potentially inactive or undefined customers 4.56% (churn 53.4% vs 49.4%).
- **Results (25-fold means; SD over folds):** precision@10% A 0.7512 (0.0108), B 0.7515 (0.0124), C 0.7540 (0.0116), N 0.7507 (0.0104); average precision 0.6529 / 0.6535 / 0.6546 / 0.6519; ROC AUC 0.6661 / 0.6665 / 0.6675 / 0.6653; recall@10% 0.1516 / 0.1516 / 0.1521 / 0.1515; model inputs 32 / 34 / 40 / 34; mean boosting iterations 128 / 127 / 121 / 114; fit time 1.7-1.9 s (machine-load dependent).
- **Paired changes versus A:** B +0.0003 (bootstrap -0.0044 to +0.0051; corrected -0.0081 to +0.0087; repeats +0.0010, +0.0057, +0.0010, -0.0045, -0.0017; 56% of folds positive); C +0.0028 (-0.0019 to +0.0079; -0.0066 to +0.0123; repeats +0.0097, +0.0037, -0.0007, -0.0007, +0.0022; 64%); N -0.0005 (-0.0030 to +0.0027; -0.0082 to +0.0072; repeats +0.0057, +0.0020, -0.0050, +0.0033, -0.0085; 52%). Secondary (B / C / N): average precision +0.0006 / +0.0017 / -0.0010; ROC AUC +0.0004 / +0.0014 / -0.0009; recall +0.0001 / +0.0006 / -0.0001. Stratum (excluding 2,734 potentially inactive or undefined customers): B +0.0010, C +0.0002, N +0.0003.
- **Outcome:** no option met the pre-specified criteria (B: 5-7 met, 1-4 failed; C: 4-7 met, 1-3 failed; placebo failed 1-4). C not preferred over B (+0.0025; interval -0.0013 to +0.0058). Validation-set lead not reproduced.
- **Failed or negative results:** B and C did not confirm; no execution failures in the installed run. During development a first execution stopped on a display bug (a pivot on duplicate repeat indices) after the fits had completed; it was fixed and the notebook re-executed. A later full run printed a transient scikit-learn `UserWarning` about `delayed` during model fits; it did not recur in the next run, results were identical, and the clean run was installed (cause not identified).
- **Limits:** folds not independent; resolution about +/-0.005; same sample and split; one estimator and setting; timing unverified; no fairness analysis; held-out test set untouched.
