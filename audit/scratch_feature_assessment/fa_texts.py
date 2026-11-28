"""Markdown sources for the feature-assessment build. Result-dependent entries are filled after the first execution."""

T = {}

T["intro_repro"] = (
    "**Reproducibility:** run all cells from a fresh Python kernel; no internet connection is needed. "
    "**Required inputs:** `telecom/Client.csv` and `telecom/Record.csv` (the supplied course data), located relative to the "
    "current directory or its parent folders. **Optional input:** the BLS price-index snapshot "
    "`data/external/bls_CUUR0000SEED03_2016-01_2026-10.csv`, used only by Section 1.2; if it is missing or its checksum differs, "
    "that section prints a notice and is skipped, no substitute data are created, and no other section depends on it. "
    "**Packages:** `pandas`, `numpy`, `matplotlib`, `scipy` (clustering in Section 6.3) and `scikit-learn`."
)

T["intro_story"] = (
    "**Analytical story.** Section 1 frames the business problem, why churn is the target, and the market context. "
    "Sections 4–6 establish what the data can and cannot support: data quality, feature redundancy, missing-value patterns, and a "
    "training-only assessment of all available features. Section 7 develops the validated models and runs a controlled, pre-specified "
    "comparison of additional feature groups against them (Sections 7.1–7.4); Section 8 evaluates the validated model on the held-out "
    "test set. Sections 9–11 translate predictive risk into a retention-prioritization recommendation while keeping four things "
    "distinct: predictive risk, customer value, treatment effectiveness, and expected business impact."
)

T["bls_optional_note"] = (
    "**Optional section.** The next cell reads only the local snapshot. If the snapshot is missing or its checksum differs from the "
    "recorded value, the cell prints a notice and skips the chart and statistics (no substitute data are created); the "
    "interpretation below then refers to a chart that is not displayed, and no other section depends on it.\n\n"
)

T["s13"] = """### 1.3 Why retention, and why churn is the target

**Working problem definition.** Company A cannot act on every customer, so the practical question is *which customers should a retention team prioritize*. The notebook tests whether a model can rank customers so that a limited contact list (a hypothetical 10% of customers) reaches substantially more eventual churners than random selection.

**Evidence from the supplied data.** (1) The Dataset Overview defines `churn` as an instance of churn 31–60 days after the observation date, so the label describes a concrete, near-term event. (2) 49.56% of the 100,000 customers in the extract carry the label; because the sampling design is unknown, this is a descriptive property of the extract, not a measured company churn rate. (3) Risk is concentrated rather than uniform: observed churn on the validation partition rises from 22.2% in the lowest predicted-risk decile to 76.5% in the highest (Section 9.1), and equipment age is the clearest single signal (Section 4.7). A ranked list can therefore act on a distinguishable high-risk tail.

**Why churn rather than another target.** Churn is the only outcome in the supplied tables that is documented, binary, and tied to a time window. The data contain no acquisition records, offers, contact history, responses, complaints, or margins, so they cannot support a model of offer response (uplift), campaign revenue, or customer lifetime value; revenue is available only as an observed monthly proxy (`rev_Mean`, undocumented units). Churn prediction is therefore the best-supported target, and it is used here for *prioritization*, not for deciding who is persuadable.

**Market context and its limit.** Section 1.2 shows how US wireless-service price levels moved over a decade. It is illustrative market background; it is not joined to any customer and does not show that market prices caused any customer's churn.

**What this section does not claim.** No company-level financial loss, churn cost, or intervention benefit is asserted: none is observed. The 10% outreach capacity, the margin, duration, and cost figures in Section 9 are hypothetical planning assumptions, and the effect of any retention offer can be established only by a controlled pilot (Sections 9.4 and 10).
"""

T["s6_head"] = """## 6. Feature Assessment and Selection

**Objective.** Decide, from evidence, whether the 19-feature validated set is a defensible starting point and whether any additional feature gives meaningful incremental value. The working assumption is that more features do not necessarily help.

**Structure.** Section 6.1 reviews the documented definition of `change_mou` and an earlier exploratory feature (kept below). Sections 6.2–6.7 screen all available columns on the **training partition only**: missingness, redundancy, univariate signal, categorical relationships, candidate data quality, and equipment lifecycle. Section 6.8 fixes the experimental protocol. The experiments themselves run in Sections 7.2–7.4, because they reuse the models and metrics defined in Section 7.

**Boundaries.** Validation and held-out test labels are not used for screening. Twenty-three demographic, household, geographic, and credit-related columns are treated as sensitive or proxy attributes: they remain excluded from every model, and no churn association is computed for them. The complete column-by-column inventory is documented in `audit/feature_inventory.md`.

**Earlier exploratory candidate: `usage_decline_flag`.**
"""

T["s62_q"] = """### 6.2 Feature inventory and missingness screening

**Analytical question.** Which columns are usable as predictors, and where is information missing *together* (a sign of a structural rather than random gap)?

**Method.** Take all predictor columns (everything except `churn` and the `Customer_ID` join key), remove the 23 sensitive or proxy columns, and compute on the training partition the share of missing values per column. Columns whose missing-value pattern is identical are merged into one block; for each block the churn rate among customers with the block missing is shown with a Wilson 95% interval and compared with the training average. The sensitive columns are not examined against churn."""

T["s63_q"] = """### 6.3 Numerical redundancy

**Analytical question.** How much of the numeric information is duplicated, and does the validated feature set contain near-copies?

**Method.** Compute Spearman rank correlations among all screened numeric columns on the training partition, cluster columns by 1 − |ρ| (average linkage) so that related columns sit together, and group columns connected by |ρ| ≥ 0.90. Ranks are used because many fields are heavily skewed. Redundancy is reported, not acted on: a correlated column is not removed on that basis alone."""

T["s64_q"] = """### 6.4 Univariate predictive signals

**Analytical question.** Which individual numeric columns separate churners from stayers, and are any of the unused columns stronger than the features in the validated set?

**Method.** For each screened numeric column compute, on training customers with a value, the ROC AUC of the raw column against churn (0.5 means no association; values below 0.5 mean higher values go with less churn). The grey band marks about ±1.96 standard errors around 0.5 under no association. A univariate AUC ignores interactions and redundancy, so it screens but does not select."""

T["s65_q"] = """### 6.5 Categorical feature relationships

**Analytical question.** Do the four approved categorical candidates show differences in churn that are large relative to their sampling uncertainty, and is missingness itself informative?

**Method.** For each candidate, compute the training churn rate by level with a Wilson 95% interval, keeping missing values as their own level and showing each level's size. `asl_flag` (account spending limit) is flagged for proxy review because spending limits may reflect credit standing."""

T["s66_q"] = """### 6.6 Candidate definitions and data-quality gates

**Analytical question.** Are the twelve approved candidates (four numeric, four categorical, four engineered) clean enough to test, and how much new information could they carry beyond the validated features?

**Engineered candidates.** Each is a fixed rule with no parameters learned from data, so it cannot leak information across partitions; where the denominator is zero, negative, or missing the value is left missing (no imputation of our own). The rules use only documented fields and are not derived from `change_mou`.

| Feature | Definition | Hypothesis |
|---|---|---|
| `eqp_age_to_tenure` | `eqpdays / (30.4 × months)` | A handset that is old relative to the account may indicate a replacement gap. |
| `usage_trend_ratio` | `avg3mou / avg6mou`, where `avg6mou > 0` | Recent usage relative to the longer baseline. |
| `recurring_charge_share` | `totmrc_Mean / rev_Mean`, where `rev_Mean > 0` | Plan-driven versus overage-driven billing. |
| `revenue_instability` | `\\|avg3rev − avg6rev\\| / avg6rev`, where `avg6rev > 0` | Billing volatility. |

**Pre-specified quality gate.** A numeric candidate passes if at most 20% of training values are missing and it is not constant; a categorical candidate passes if at least two levels each hold at least 1% of customers (missing is kept as a level). **Temporal availability is unverified for every candidate** (the files give no feature windows), so no candidate can be called production-safe; and `hnd_price` and `asl_flag` carry additional proxy concern."""

T["s67_q"] = """### 6.7 Equipment lifecycle

**Analytical question.** Equipment age is the strongest single signal. Does its relationship with churn depend on how long the customer has been with the company, and does the engineered ratio `eqp_age_to_tenure` capture that interaction?

**Method.** Cross tenure quintiles (`months`) with equipment-age quintiles (`eqpdays`) on the training partition and show the churn rate where a cell holds at least 150 customers; then show churn by decile of `eqp_age_to_tenure` with Wilson 95% intervals."""

T["s68"] = """### 6.8 Pre-specified experimental protocol

The following rules were fixed before any candidate experiment was run. They are exploratory selection rules, not guarantees of generalization.

- **Design.** Configuration A is the validated 19-feature baseline. B adds the four numeric candidates, C the four categorical candidates, and D the four engineered candidates. E combines successful groups and is run **only if at least two groups succeed**. The estimator is histogram gradient boosting with the validated settings (the model selected on validation); the same split, preprocessing, and metrics are used throughout. Logistic regression is not re-run: it was not selected, and its linear fit would be sensitive to the heavy-tailed ratios.
- **Seeds.** Each configuration is fitted with five model seeds (42–46) on the same training partition and scored on the same validation partition. Histogram gradient boosting uses internal early stopping above 10,000 rows (default `early_stopping='auto'` with a 10% internal validation split, so the seed changes which rows are held out), so seeds measure training-procedure variability. They are **not** independent tests: all five share one validation set.
- **Primary metric.** Validation precision@10% (top 2,000 of 20,000 customers). Secondary: average precision, ROC AUC, recall@10%, fit time, model inputs and boosting iterations.
- **Statistical criteria (all required).** (1) Precision@10% gain of at least 0.010 at the validated seed; (2) paired-bootstrap 95% interval (500 resamples of the validation customers) excluding zero; (3) a gain of at least 0.010 in at least 4 of 5 seeds; (4) average precision not lower by more than 0.002, and (5) ROC AUC not lower by more than 0.002, judged at seed 42 and on the five-seed mean.
- **Additional requirements.** Acceptable data quality (Section 6.6); no confirmed leakage; temporal uncertainty documented; acceptable privacy and fairness risk. No fairness audit across customer groups is authorized, so any group containing `hnd_price` or `asl_flag` cannot be adopted on statistics alone.
- **Ablation.** Only for groups that meet all statistical criteria: remove one feature at a time, over the same five seeds, and retain a feature only if its removal lowers mean precision@10% by at least 0.005.
- **Budget.** At most 70 model fits in total, enforced in code.
- **Headline policy.** The validated model remains the headline model. A feature or group that passes is labeled **EXPERIMENTAL CANDIDATE**; replacing the headline model requires explicit approval. The held-out test set is not used in any of these steps."""

T["s72_q"] = """### 7.2 Controlled feature-group experiments

**Analytical question.** Does adding any of the approved candidate groups improve validation precision@10% beyond sampling noise, under the pre-specified rules of Section 6.8?

**Method.** Fit configurations A–D with five seeds each, check that A at seed 42 reproduces the validated results, and compare each group with A seed by seed. The standard error of precision@10% on 2,000 contacts is about 0.0095, so small differences are expected to be indistinguishable from noise."""

T["s73_q"] = """### 7.3 Feature ablation

**Analytical question.** If a group meets the criteria, which of its features carry the gain?

**Method.** For each successful group, remove one feature at a time, refit over the same five seeds, and compare with the full group (paired by seed); a feature is retained only if its removal lowers mean precision@10% by at least 0.005. If no group meets the criteria, the ablation is not run, by design."""

T["s74_q"] = """### 7.4 Feature-selection decisions

Each approved candidate is classified by the pre-specified rules: the data-quality gate, the group's statistical outcome, the ablation (if run), and the proxy review. No candidate is promoted to the headline model."""

