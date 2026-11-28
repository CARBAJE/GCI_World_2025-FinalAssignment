"""Narrative text and small new code cells for the academic refactoring (structure and prose only)."""

INTRO_STORY = """**Analytical progression.** (1) Section 1 states the business problem, why churn is the target, and the market context. (2) Section 3 describes the data and Section 4 explores them. (3) Section 5 prepares the model inputs. (4) Sections 6–7 assess the available features, develop two candidate models, compare additional feature groups under pre-specified rules, and consolidate the model-selection decision (Section 7.6). (5) Section 8 evaluates the selected model once on the held-out test partition. (6) Section 9 turns predicted risk into outreach prioritization, customer segmentation and illustrative financial scenarios. (7) Sections 10–11 give recommendations and limitations.

**Evidence labels.** Conclusions are labelled by the strength of their support: **OBSERVED** (directly measured in the data), **VALIDATED** (supported by model evaluation on partitions not used for fitting), **ASSUMED** (input to a hypothetical scenario) and **UNVERIFIED** (requires additional evidence). Predictive risk, customer value, treatment effectiveness and financial impact are kept distinct throughout."""

SETUP_MD = """**Setup.** Shared imports are grouped below by purpose (standard library, data manipulation, visualization, machine learning, statistical utilities). Specialized imports stay beside the section that needs them (hierarchical clustering in Section 6.3). No dependency beyond pandas, NumPy, matplotlib, SciPy and scikit-learn is used."""

SETUP_CODE = """# A. Standard library
import hashlib
import platform
import time
from pathlib import Path
from statistics import NormalDist

# B. Data manipulation
import numpy as np
import pandas as pd

# C. Visualization
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

# D. Machine learning (scikit-learn)
import sklearn
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    precision_recall_curve,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import RepeatedStratifiedKFold, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

# E. Statistical utilities
from scipy import stats"""

S1_FLOW = """**How the problem is developed.** Section 1.1 explains what external market data can and cannot contribute; Section 1.2 presents the one verified external series as illustrative market context; Section 1.3 explains why churn is the most defensible target given the supplied data. The remainder of the notebook tests whether a model can rank customers well enough to guide a capacity-limited retention effort, and keeps that predictive question separate from the question of whether outreach would actually retain customers."""

S11_CONDENSED = """### 1.1 Market context and external-data methodology

**Objective.** Place the retention problem in its market setting and decide, with documented evidence, how external public data may be used. Three levels were considered, none mandatory: (1) market context, (2) quantitative enrichment with compatible data, and (3) predictive enrichment of the model.

**Geography and period.** The supplied documentation does not state Company A's country or the observation period. The customer table contains about 20 metropolitan-style market labels (for example New York City, Los Angeles and Chicago areas), but these do not establish a country or years. Any market comparison is therefore *illustrative*, and no external statistic is assigned to any customer.

**Sources and verification status.** Official pages were opened read-only on 2026-11-27. *Verified:* the World Bank dataset terms (CC BY 4.0 with additional terms; third-party indicators may carry different terms), the ITU DataHub terms (Creative Commons Attribution-NonCommercial-ShareAlike 3.0 IGO, non-commercial use only), the US Census Bureau citation guidance, and the definition and data table of US BLS series CUUR0000SEED03. *Not verified because the sites returned HTTP 403:* the OECD terms, the CRTC and FCC market reports, the World Bank indicator metadata page, and the BLS reuse terms. The full source audit is kept in the project's audit record.

**Market evidence used.** The only external data are the 130 monthly observations of BLS series CUUR0000SEED03 (Consumer Price Index for wireless telephone services, US city average, all urban consumers, not seasonally adjusted, December 1997 = 100), read from a local snapshot and analyzed in Section 1.2. Observation dates come from the explicit year and period fields of the official BLS API responses. The series is national and describes a US market, so it is illustrative given Company A's undocumented geography; it does not show how prices relate to Company A's churn. Because the BLS reuse terms could not be verified, the snapshot is kept inside the project and is not redistributed.

**Decision.** Levels 2 and 3 are not pursued. No external dataset is merged into the customer table and no external feature is proposed: the customer table has no country, date, ZIP code or standard-geography key; the market labels map to no census or administrative geography; and attaching a national or regional statistic to individual customers would conflate aggregate and customer-level observations. The validated model is unchanged."""

S2_MD = """## 2. Environment Setup

**Objective and method.** State the modelling configuration once and report the software environment, so that every later section uses the same seed, outreach capacity and feature list. The seed (42) fixes the data partitions and every model fit. The outreach capacity of 10% is a hypothetical planning assumption, not a confirmed Company A constraint. The 19 operational features are the validated baseline set (Sections 4.9 and 5). Shared imports are grouped in the setup cell at the top of the notebook."""

S3_LIMITS = """**What the data contain and what they do not.** The extract has two tables joined on `Customer_ID`: `Client.csv` (customer and handset attributes, including household and geographic fields) and `Record.csv` (usage and billing history and the `churn` label), each with 100,000 rows. According to the Dataset Overview, `churn` marks customers who left 31–60 days after an observation date. Several limits follow from the documentation and are carried through the notebook: the observation date and the aggregation windows of the usage features are not stated; three columns (`recv_sms_Mean`, `iwylis_vce_Mean` and `Customer_ID`) are documented only as "NaN"; Company A is anonymous and its country is not stated; the observed churn prevalence (about 49.6%) is unusually high, so the sampling design is unknown; and the documentation states that no further details will be disclosed. These limits bound what the analysis can claim."""

S4_BRIDGE = """Sections 4.1–4.5 describe the data and show first outcome relationships; Sections 4.6–4.9 examine the 19 baseline features in more depth; Section 6 later extends the screening to all 98 predictors. All outcome-informed analysis in this section uses the training partition only."""

S41_AFTER = """**Observed finding.** The linked table is complete and the training target is nearly balanced. **Evidence.** Both source tables hold 100,000 rows and the one-to-one join retained all 100,000 customers; the table has 79 numeric and 21 non-numeric columns. Churn prevalence is 49.6% in the training partition (49.56% in each of the three partitions; Section 5). **Implication.** With near-balanced classes accuracy is interpretable, but the decision of interest is ranking under limited capacity, so precision and recall among the top 10% (Section 7) are the primary metrics. **Business relevance.** A churn prevalence near one half is unusual for a live telecom base; whether the extract represents Company A's customers is unknown, so absolute rates should not be extrapolated to its full customer base (UNVERIFIED)."""

S42_PRE = """### 4.2 Missingness and data quality

**Analytical question.** Which fields are incomplete or malformed, and does this affect preprocessing?

**Method.** Compute the share of missing values per field for the whole table and for the 19 selected features, and count the rows with any missing selected feature. Negative equipment ages (invalid for an age in days) were set to missing in Section 3 and are counted there."""

S42_AFTER = """**Observed finding.** Missingness is concentrated in household and demographic fields that the model does not use, and is small among the selected features. **Evidence.** The most incomplete fields are `numbcars` (49.4%), `dwllsize` (38.3%) and `HHstatin` (37.9%). Among the 19 selected features, the six-month averages are missing for 2.8%, the recent-change measures for 0.9% and the current-period usage and billing fields for 0.4%; in total 3,783 customers (3.8%) have at least one missing selected feature. The 133 negative equipment ages reported in Section 3 are treated as missing. **Implication.** Dropping rows would discard about 3.8% of customers; the pipeline instead imputes medians and adds missingness indicators, fitted on training data only. Section 4.8 shows that missingness itself is related to churn. **Business relevance.** Missing usage records may signal lines that are already inactive rather than random gaps, which affects whether such customers could be scored before they leave."""

S43_AFTER = """**Observed finding.** The three variables are skewed with long right tails (and, for `change_mou`, extreme values on both sides). **Evidence.** Median equipment age is 342 days against a mean of 392 and a 99th percentile of 1,165 days (maximum 1,823). Median monthly revenue is 48.4 against a mean of 58.8 and a 99th percentile of 226.2 (maximum 3,843; minimum −6.2). `change_mou` has a median of −6.5, a mean of −14.4 and a standard deviation of 288.6, ranging from −3,406 to 31,219. **Implication.** Means alone are misleading, which argues for medians in descriptions and for models that tolerate skew; the plots cap the upper tail at the 99th percentile for readability only. **Business relevance.** A typical customer pays about 48 billing units per month and a small group pays several times more, so revenue-weighted prioritization (Section 9) will be sensitive to a few high-revenue accounts."""

S44_PRE = """### 4.4 Feature–target relationships

**Analytical question.** Do equipment age and recent usage change show descriptive churn-rate gradients that could support them as model features?

**Method.** Form quartiles using training data only and report each bin's count and churn rate; then report the mean and median of each feature among stayers and churners. Missing values are excluded from these descriptive bins but retained for model preprocessing."""

S44_GROUP_MEANS = """group_means = train.groupby("churn")[relationship_features].agg(["mean", "median"]).round(1)
group_means.index = group_means.index.map({0: "Stayed (0)", 1: "Churned (1)"})
display(group_means)"""

S44_AFTER = """**Observed finding.** Churn rises with equipment age and falls as usage change increases. **Evidence.** Training churn rates by equipment-age quartile are 40.8%, 46.6%, 54.8% and 56.2% (lowest to highest); mean equipment age is 421.7 days among churners against 363.1 among stayers (medians 367 and 309). Across `change_mou` quartiles churn falls from 53.7% in the lowest quartile (the largest declines in usage) to 46.3% in the highest; the mean change is −24.6 for churners against −4.5 for stayers (medians −10.5 and −2.8). **Implication.** Both variables show monotone descriptive gradients, with equipment age the stronger; this supports keeping them as predictors. Section 4.7 gives the univariate AUCs, and Section 6.1 shows that the documented definition of `change_mou` is inconsistent with the data. **Business relevance.** Customers with older equipment and declining usage are over-represented among churners, which suggests handset-age and engagement-based segments when designing outreach; these are associations, not evidence that replacing a handset or raising usage would reduce churn (UNVERIFIED)."""

S45_PRE = """### 4.5 Categorical segment view

**Analytical question.** Does a client characteristic with almost no missing values show visibly different observed churn rates?

**Method and boundary.** Use `dualband` as a descriptive training-set segment; `"U"` is a source-coded unknown value, not a null. The field is not among the 19 baseline features; it is evaluated as a candidate in Section 7.2 (group C)."""

S45_AFTER = """**Observed finding.** Observed churn differs across `dualband` categories. **Evidence.** Among the two large categories, churn is 54.2% for `N` (13,928 customers) and 48.5% for `Y` (43,346); category `T` has 42.6% (2,590) and the coded-unknown category `U` 36.3% (135). One customer has a missing value, so its 0% rate is not interpretable. **Implication.** Differences of about six points between the large categories exceed what sampling noise would produce for groups of this size (Section 6.5 gives intervals), but they may reflect handset generation or customer mix rather than an independent effect. The field did not meet the adoption criteria when added to the model (Section 7.2). **Business relevance.** Handset attributes may help describe customer groups; no targeting or fairness conclusion follows from a single-variable view."""

S5_WHY = """**Why these 19 features.** The set is inherited from the reference implementation (`retention_analysis.py`) and was fixed before the broader feature review; the notebook does not claim that it is optimal. Sections 4.6–4.9 examine it, and Sections 6–7 compare it with additional candidates under pre-specified rules."""

S5_HELPERS_MD = """**Shared helper functions.** Three small functions are used in several later sections and are defined once here: `wilson_interval` (confidence interval for a proportion), `top_capacity_metrics` (precision and recall among the highest-scored customers at the outreach capacity) and `validation_summary` (the four validation metrics for a vector of scores). They hold no fitted state; `validation_summary` reads the validation labels defined above."""

S7_WHY_TWO = """**Why two models.** Logistic regression is transparent and fast: its coefficients are interpretable and it is a natural benchmark, but it is linear in the standardized features and sensitive to skew and outliers. Histogram gradient boosting builds many shallow trees, captures non-linear effects and interactions without feature scaling, and is robust to heavy-tailed inputs (here it receives the same imputed inputs and missingness indicators as the linear model, for comparability). Comparing the two shows how much predictive value lies in non-linear structure. Neither is assumed superior in advance: selection uses validation precision at the outreach capacity."""

S7_MODEL_RESULT = """**Observed result.** On the validation partition, histogram gradient boosting reaches precision@10% of 0.765 against 0.622 for logistic regression, ROC AUC 0.675 against 0.596, and average precision 0.662 against 0.575. It is therefore selected by the pre-specified rule and refitted on training plus validation data for the final evaluation (Section 8). **Interpretation.** The advantage is largest in the top-ranked tail (14.3 points of precision@10%), which is the part of the ranking the outreach decision uses. A plausible explanation is that useful signal lies in non-linear thresholds and interactions that a linear model cannot represent (not tested here). **Limits.** The comparison uses one random split and no hyperparameter search for either model, and AUC values of 0.60–0.68 indicate modest overall discrimination. The result supports this model for this task and sample; it does not show that tree ensembles are generally superior, and the linear model remains useful as a transparent benchmark."""

S76_HEAD = """### 7.6 Model Selection Summary

**Purpose.** This section consolidates how the validated 19-feature histogram gradient boosting model was selected and why the alternatives examined in Sections 6–7.5 were not adopted. It separates four kinds of evidence of different strength.

#### 7.6.1 Evidence types and selection path

| Evidence type | Where | What it can support | What it cannot support |
|---|---|---|---|
| Exploratory | Sections 6.2–6.7, 7.1, 7.3 (training-only screens, post-hoc ablation) | Generating hypotheses and candidates | Any claim of improvement: many comparisons and post-hoc choices inflate apparent gains |
| Validation | Sections 7 and 7.2 (20,000 validation customers, five seeds) | Model selection; testing pre-specified adoption criteria | Independent confirmation: the same customers were reused in every comparison |
| Cross-validation robustness | Section 7.5 (training-only 5 × 5 repeated CV with a placebo) | Checking whether a validation lead persists on other customers; calibrating noise | Independent confirmation: same sample and split, folds not independent |
| Held-out test | Section 8 (20,000 customers; used once, after selection) | An estimate of the selected model's ranking performance on this sample | Selection among alternatives; performance in another period or population |

Business assumptions (outreach capacity, margin, retention period, costs, treatment effect) are a fifth category: they are inputs to the scenarios in Section 9, not results.

**Selection path.**
1. *Baseline.* The 19 operational features were inherited from the reference implementation. Histogram gradient boosting was selected over logistic regression on validation precision@10% (0.765 versus 0.622; Section 7).
2. *Numerical candidates* (`hnd_price`, `uniqsubs`, `actvsubs`, `totrev`) were evaluated because `hnd_price` showed the strongest univariate signal among the unused numeric columns (AUC 0.439) and the other three are documented, non-sensitive fields. The mean validation change over five seeds was +0.0015, not distinguishable from noise.
3. *Categorical candidates* (`hnd_webcap`, `dualband`, `refurb_new`, `asl_flag`) were evaluated because churn differed across their levels and the missing level of `hnd_webcap` was informative. The mean change was +0.0020, not distinguishable from noise.
4. *Engineered candidates* (`eqp_age_to_tenure`, `usage_trend_ratio`, `recurring_charge_share`, `revenue_instability`) were evaluated because they express relationships that the raw features do not state directly (relative handset age, recent versus baseline usage, billing structure and volatility). The mean change was +0.0100: positive in all five seeds but at least +0.010 in only three of the required four, a near miss.
5. *`usage_trend_ratio`* was investigated on its own because a post-hoc ablation of the engineered group attributed most of that group's gain to it (removing it lowered mean precision@10% by 0.009). The ablation was added after seeing the results and cannot by itself support a conclusion.
6. *Repeated cross-validation* on training customers (5 × 5 folds) tested whether the validation lead persisted on customers outside the discovery: the change was +0.0003 for the ratio alone (Option B) and +0.0028 for the four engineered features (Option C).
7. *A permuted-ratio placebo* (Option N) was included to show how large an apparent change an uninformative column produces under the same procedure: −0.0005, with per-repeat changes between −0.0085 and +0.0057, as large as those of B and C.

The table below is generated from the results computed in Sections 7.2 and 7.5."""

S76_TABLE = """validation_rows = []
for name in comparison.index:  # Section 7.2: validation partition, five model seeds
    row = comparison.loc[name]
    validation_rows.append({
        "evidence type": "Validation (Section 7.2)",
        "comparison": f"{name} versus A",
        "mean change in precision@10%": row["delta_precision_mean"],
        "uncertainty": f"seed 42: {row['delta_precision_seed42']:+.4f} (bootstrap {row['ci95_low']:+.4f} to {row['ci95_high']:+.4f})",
        "stability": f"gain >= 0.010 in {int(row['seeds_meeting_gain'])} of 5 seeds",
    })
cv_summary_rows = []
for key in ("B - A", "C - A", "N - A"):  # Section 7.5: training-only repeated cross-validation
    row = cv_deltas.loc[key]
    cv_summary_rows.append({
        "evidence type": "Cross-validation (Section 7.5)",
        "comparison": f"{key.split(' - ')[0]}: {OPTION_LABELS[key.split(' - ')[0]][3:]} versus A",
        "mean change in precision@10%": row["mean_delta_precision"],
        "uncertainty": f"bootstrap {row['boot_low']:+.4f} to {row['boot_high']:+.4f}; corrected {row['corrected_low']:+.4f} to {row['corrected_high']:+.4f}",
        "stability": f"positive in {int(row['repeats_positive'])} of 5 repeats",
    })
model_selection_evidence = pd.DataFrame(validation_rows + cv_summary_rows).set_index(["evidence type", "comparison"])
display(model_selection_evidence.round(4))"""

S76_AFTER_TABLE = """**Reading the table.** The validation rows are exploratory-to-validation evidence: they reuse one set of customers, and the best of three groups (the engineered group) is the one that looked promising. The cross-validation rows test the same ideas on other customers: the engineered group's lead shrinks from +0.0100 to +0.0028 and the single ratio shows no measurable change (+0.0003), within the range produced by the placebo (−0.0005). This pattern is what chance combined with selection would produce, although these data cannot prove that explanation. None of the options met the pre-specified criteria, and held-out test data played no part in any of these comparisons."""

S76_REOPEN = """**Link to the next section.** The held-out test partition has not been used in any comparison in Sections 6–7. Section 8 reports the selected model's performance on it once, so that the test estimate is not contaminated by model or feature selection. The distinction between that estimate (VALIDATED on this sample and split) and the business scenarios built on it (ASSUMED) is carried into Sections 9 and 10."""

S8_RESULT = """**Observed result.** On the 20,000 held-out customers, the selected model's top 10% (2,000 customers) contains 1,568 churners: precision@10% is 0.784 against 0.496 expected under random selection, a lift of 1.58. Recall@10% is 0.158, ROC AUC 0.671 and average precision 0.664. Accuracy at a 0.5 threshold is 0.617 against 0.504 for always predicting the majority class. **Interpretation.** Precision@10% is the share of contacted customers who churn; recall@10% is the share of all churners that the list reaches; ROC AUC and average precision summarize ranking quality over all thresholds. Overall discrimination is modest (AUC 0.67), but the top of the ranking is far more concentrated in churners than a random list, which is where a capacity-limited campaign operates. Because only 10% of customers can be contacted, about 84% of churners lie outside the list however good the model is: even a perfect ranking could reach only about 20% of the roughly 9,900 churners with 2,000 contacts. **Implication.** The result supports using the ranking to prioritize outreach, not classifying every customer. It describes this sample and split; it does not show that outreach would prevent churn (UNVERIFIED; Section 9.4)."""

S9_BRIDGE = """**How this section follows from the earlier ones.** Section 8 showed that the model concentrates churners in its top-ranked tail. Section 9 asks how that ranking could guide a capacity-limited campaign: Sections 9.1–9.2 profile and compare the ranked contact lists (the EDA findings on equipment age and usage reappear as the profile of high-risk customers); Sections 9.3–9.4 translate the ranking into hypothetical financial scenarios and break-even conditions; Sections 9.5–9.7 add customer value and a risk-value segmentation with sensitivity and pilot-sizing analysis; Sections 9.8–9.9 give the playbook and responsible-AI considerations. Financial figures are assumption-based scenarios, not measured benefits."""

S10_CHAIN = """**Evidence chain.** The table links each step from exploration to recommendation to the strength of its support (labels as defined at the start of the notebook).

| Step | Finding | Section | Label |
|---|---|---|---|
| Exploration | Churn rises with equipment age: 40.8% in the lowest to 56.2% in the highest training quartile | 4.4 | OBSERVED |
| Exploration | Customers missing current-period or recent-change fields churn at 69–76% and may already be inactive lines | 4.8 | OBSERVED (interpretation UNVERIFIED) |
| Prediction | Histogram gradient boosting reaches validation precision@10% of 0.765 versus 0.622 for logistic regression | 7 | VALIDATED |
| Model selection | Twelve candidate features and the usage-trend cross-validation (with placebo) did not justify replacing the 19-feature model | 7.2–7.6 | VALIDATED as robustness evidence; not independent confirmation |
| Evaluation | Held-out precision@10% 0.784 versus 0.496 random, recall@10% 0.158, ROC AUC 0.671 | 8 | VALIDATED (this sample and split) |
| Prioritization | Observed churn rises from 22.2% to 76.5% across validation risk deciles | 9.1 | OBSERVED (validation partition) |
| Targeting | Risk-only list: churn 76.5%; risk × revenue list: 57.1% but about twice the monthly revenue per contact | 9.2 | OBSERVED (validation partition) |
| Segmentation | Churn about 67% in both high-risk segments and about 42% in both low-risk segments, regardless of revenue | 9.6 | OBSERVED, confirmed on the test partition; cutoffs provisional |
| Financial scenario | At 5% of would-be churners prevented, the scenario yields 16,425 net billing units; break-even is 2.75% (before offer costs) | 9.3–9.4 | ASSUMED |
| Treatment effect | Whether outreach prevents churn, and offer cost, margin and retention period | 9.4, 9.8 | UNVERIFIED (requires a randomized pilot) |
| Data validity | Feature timing, observation date and sample representativeness | 11 | UNVERIFIED |"""
