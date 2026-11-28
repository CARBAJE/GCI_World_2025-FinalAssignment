"""Markdown for Section 7.5. Static entries are final; result-dependent entries (R) are filled after the first execution."""

T = {}

T["head"] = """### 7.5 Confirmatory Assessment of Usage Trend Features

**Naming note.** "Confirmatory" names the intent, not the strength of the evidence. No independent labeled data exist: the supplied extract is one random sample, the validation partition was used to find `usage_trend_ratio` (Sections 7.2–7.4), and the held-out test partition is reserved and is not used here. This section is therefore a **training-only robustness check**, not independent confirmation. Its evaluation customers (the training partition) took no part in the validation-based discovery, but they come from the same sample and the same random split.

#### 7.5.1 Experimental objective

Test whether `usage_trend_ratio` *alone* improves out-of-fold precision@10% over the validated 19-feature baseline; whether the other three engineered features add anything beyond it; and whether the observed changes exceed what a column unrelated to churn produces under the same procedure. The 19-feature model remains the headline model whatever the outcome.

#### 7.5.2 Hypotheses

- **H0 (Option B):** adding `usage_trend_ratio` does not change out-of-fold precision@10% (mean paired change ≤ 0). **H1 (B):** it improves precision@10% by at least 0.010 and satisfies the stability, secondary-metric, and inactive-customer criteria below.
- **H2 (Option C versus B):** the three additional engineered features (`eqp_age_to_tenure`, `recurring_charge_share`, `revenue_instability`) add at least 0.005 beyond B, with an interval excluding zero. Otherwise B is preferred as simpler.
- **H3 (negative control, Option N):** a permuted copy of the ratio has no effect. If the placebo satisfies the adoption criteria, the procedure produces false positives and the corresponding gains must be discounted."""

T["feature_intro"] = """#### 7.5.3 Feature definition and validation (training partition only)

**Definition.** `usage_trend_ratio = avg3mou / avg6mou`, the average monthly minutes of use over the previous three months relative to the previous six months (documented definitions of the two fields), computed only where `avg6mou > 0`; otherwise the value is left missing. It is a fixed row-wise rule with no fitted parameters. **Business interpretation:** a value below 1 means recent usage is below the longer baseline (possible disengagement); a value of 0 means no usage in the recent window. The dataset does not state the end date of either window relative to the observation date, so no timestamp is assumed.

**Checks run on the training partition:** missing values and zero denominators, extreme ratios, the distribution, the relationship with churn (overall, by band, and within levels of `avg6mou`), redundancy with the validated features, and a flag for *potentially inactive* customers (no usage in the last three months, or an undefined ratio), used later as a stratum diagnostic. These descriptive outcome checks use training labels only and did not change the feature definition."""

T["method"] = """#### 7.5.4 Validation methodology (fixed before any model in this section was fitted)

- **Data and folds.** Training partition only (60,000 customers). `RepeatedStratifiedKFold(n_splits=5, n_repeats=5, random_state=42)` gives 25 folds; each fold trains on 48,000 customers and scores 12,000, and every customer is held out once per repeat. All options use identical folds. The validation and held-out test partitions are not used.
- **Options.** A: validated 19 features. B: A + `usage_trend_ratio`. C: A + four engineered features. N: A + a permuted copy of the ratio (negative control).
- **Model.** Same estimator and hyperparameters as the validated model (`HistGradientBoostingClassifier`, `max_iter=200`, `max_leaf_nodes=15`, `l2_regularization=1.0`, `random_state=42`); no tuning. Median imputation with missingness indicators is fitted inside each fold. Using the same seed and training-set size means the internal early-stopping split holds out the same rows in every option, so comparisons are paired.
- **Placebo.** For each fold, the ratio values are shuffled separately among that fold's training rows and among its held-out rows, with a fixed documented seed (`numpy.random.default_rng([42, fold_id])`). This preserves the value distribution and the number of missing values exactly, breaks the link with churn and with the customer's other features, never accesses the labels, and cannot move held-out values into the training column. The labels are used only afterwards to verify that the placebo has no relation to churn (AUC close to 0.5). It is a negative control, not a deployable feature.
- **Budget.** 4 options × 25 folds = 100 model fits, within the 110-fit limit enforced in code. No hyperparameter search; the optional validation-set experiments were not run.
- **Metrics.** Primary: precision@10% per fold (top 1,200 of 12,000). Secondary: average precision, ROC AUC, recall@10%, fit time, model inputs, and boosting iterations (early stopping). All differences are paired against the baseline.
- **Uncertainty methods and their assumptions.** (1) *Paired customer bootstrap* (500 resamples of the 60,000 customers, identical resamples for all options and repeats, pooled out-of-fold precision@10% averaged over the five repeats): it reflects sampling variability of the evaluation customers only and ignores variability from retraining. This is the decision interval. (2) *Corrected resampled interval* (Nadeau and Bengio, 2003; variance factor 1/25 + 12,000/48,000 instead of 1/25, with a t distribution on 24 degrees of freedom): it accounts for the overlap among training sets and is more conservative; it is approximate and assumes roughly exchangeable folds. (3) *Per-repeat summaries*: five means of five folds each, to show stability. The 25 folds are **not** independent samples: they reuse the same 60,000 customers and heavily overlapping training sets.

**Decision criteria (pre-specified and unchanged by the results).** Option B is a **PROMISING EXPERIMENTAL CANDIDATE** only if all of the following hold:
1. mean paired precision@10% improvement ≥ 0.010;
2. paired-bootstrap 95% lower bound > 0;
3. positive mean improvement in at least four of the five repeats;
4. positive improvement in at least 60% of the 25 folds;
5. average precision and ROC AUC each not lower by more than 0.002 (25-fold means);
6. the pooled improvement remains positive after excluding potentially inactive or undefined customers from the evaluation (the models are still trained on everyone);
7. the data-quality gate is passed and no leakage is confirmed (timing remains documented as unverified).

If B fails but its mean improvement is positive, the label is **REQUIRES INDEPENDENT VALIDATION**; if the mean improvement is not positive, **REJECT**. Option C is judged against A by the same criteria and is preferred over B only if its additional improvement over B is at least 0.005 and the bootstrap interval for C − B excludes zero; otherwise C is rejected as unnecessary complexity. The placebo is reference only: its result is used to interpret, not to change, the decisions. Option A is labeled **RETAIN BASELINE** as the headline model throughout; no option is promoted without explicit approval, and any improved option remains an **EXPERIMENTAL CANDIDATE**."""

T["unc_intro"] = """#### 7.5.6 Statistical uncertainty

The next cell computes the paired customer bootstrap, the corrected resampled interval, per-repeat summaries, the inactive-customer stratum diagnostic, and the pre-specified criteria. Neither interval is an independent-sample confidence interval for generalization: the bootstrap ignores retraining variability, and the corrected interval is an approximation that depends on the overlap structure of the folds."""

T["vis_intro"] = """#### 7.5.7 Visual comparisons

Four figures follow: fold-level precision@10% by option; paired differences with both intervals and the inactive-customer stratum; stability across repeats; and secondary-metric changes. The feature's own distribution and relationship with churn were shown in Section 7.5.3."""

T["decision_intro"] = """#### 7.5.9 Model-selection decision

The cell below applies the pre-specified rules and assembles the decision table."""

R = {}
for key in ["feature_result", "results", "unc_result", "vis_result", "negcontrol", "decision_result", "limitations"]:
    R[key] = "TBD-" + key
