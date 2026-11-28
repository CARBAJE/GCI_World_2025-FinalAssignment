from pathlib import Path
import re

import nbformat as nbf

ROOT = Path.cwd()
BASE = ROOT / "audit" / "reference" / "retention_analysis_validated_2026-11-27.ipynb"
DRAFT = ROOT / "Final Assignment" / "_phase_b_draft.ipynb"

nb = nbf.read(BASE, as_version=4)
for cell in nb.cells:
    if cell.cell_type == "code":
        cell.outputs = []
        cell.execution_count = None
        cell.metadata.pop("execution", None)


def src(cell):
    return cell.source


def find(fragment):
    matches = [i for i, c in enumerate(nb.cells) if fragment in src(c)]
    if len(matches) != 1:
        raise LookupError(f"Expected exactly one cell containing {fragment!r}, found {len(matches)}")
    return matches[0]


def md(text):
    return nbf.v4.new_markdown_cell(text)


def code(text):
    return nbf.v4.new_code_cell(text)


def insert_after(index, cells):
    nb.cells[index + 1:index + 1] = cells


# ---------------------------------------------------------------- title and setup text
i = find("# Company A: prioritizing customer retention")
nb.cells[i].source = src(nb.cells[i]) + """

**Analytical story.** Sections 4–6 establish what the data can and cannot support: data quality, feature redundancy, missing-value patterns, and a review of one exploratory engineered feature. Sections 7–8 develop and evaluate the validated models. Sections 9–11 translate predictive risk into a retention-prioritization recommendation while keeping four things distinct: predictive risk, customer value, treatment effectiveness, and expected business impact."""

i = find('print(f"Churn prevalence: ')
nb.cells[i].source = src(nb.cells[i]).replace(
    'print(f"Churn prevalence: ',
    'print(f"Churn prevalence in the supplied extract (descriptive; outcome-informed analysis below uses training data only): ',
)

# ---------------------------------------------------------------- 4.1 training-only target view
i = find("### 4.1 Structure and target distribution")
nb.cells[i].source = """### 4.1 Structure and target distribution

**Analytical question.** How large is the joined table, what data types does it contain, and how balanced is the outcome?

**Method.** Describe the table structure and plot the target distribution for the **training partition only**, so held-out labels stay unexamined until final evaluation. Near-balanced labels make accuracy more interpretable than it would be under severe class imbalance, but ranking and contact-capacity metrics remain closer to the business decision."""

i = find('target_counts = df["churn"]')
nb.cells[i].source = '''dtype_summary = (
    df.dtypes.astype(str).value_counts()
    .rename_axis("dtype").rename("column_count").to_frame()
)
display(dtype_summary)

target_counts = train["churn"].value_counts().reindex([0, 1], fill_value=0)
target_rates = target_counts / len(train)
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
axes[0].bar(["Client", "Record", "Merged"], [len(client), len(record), len(df)],
            color=["#7b9eae", "#7b9eae", "#477d95"])
axes[0].set_title("Rows in linked source tables")
axes[0].set_ylabel("Customer records")
axes[0].ticklabel_format(axis="y", style="plain")
axes[1].bar(["Stayed (0)", "Churned (1)"], target_counts.values,
            color=["#477d95", "#db8850"])
axes[1].set_title("Target distribution: training partition")
axes[1].set_ylabel("Customers")
for position, (count, rate) in enumerate(zip(target_counts.values, target_rates.values)):
    axes[1].text(position, count, f"{count:,}\\n{rate:.1%}", ha="center", va="bottom")
fig.tight_layout()
plt.show()

print(f"Numeric columns: {int(df.select_dtypes(include=np.number).shape[1])}; "
      f"non-numeric columns: {int(df.select_dtypes(exclude=np.number).shape[1])}")
print("Interpretation: the source files contain 100,000 rows each and the verified "
      "one-to-one join retained all 100,000 customers. The training target is close to "
      f"balanced ({target_rates[1]:.1%} churn); confirm that this prevalence reflects "
      "the intended deployment population.")'''

# ---------------------------------------------------------------- 4.6 - 4.9 data understanding
i = find('categorical_feature = "dualband"')
new_cells = [
    md("""### 4.6 Feature relationships and redundancy

**Analytical question.** Do the 19 selected predictors carry overlapping information, and does that change how the models should be built or interpreted?

**Method.** Compute Spearman rank correlations on the training partition (robust to the skewed, outlier-prone usage and revenue variables) and rank the feature pairs. No feature is removed here; the aim is to judge whether redundancy is large enough to affect model choice or interpretation."""),
    code('''spearman = train[FEATURES].corr(method="spearman")
pair_table = pd.DataFrame(
    [(a, b, spearman.loc[a, b]) for k, a in enumerate(FEATURES) for b in FEATURES[k + 1:]],
    columns=["feature_a", "feature_b", "spearman_rho"],
)
pair_table = pair_table.reindex(pair_table["spearman_rho"].abs().sort_values(ascending=False).index)
display(pair_table.head(10).round(3).reset_index(drop=True))
print(f"Feature pairs: {len(pair_table)} | |rho| >= 0.80: {int((pair_table['spearman_rho'].abs() >= 0.80).sum())} "
      f"| |rho| >= 0.90: {int((pair_table['spearman_rho'].abs() >= 0.90).sum())}")

fig, ax = plt.subplots(figsize=(9, 7.5))
image = ax.imshow(spearman.values, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(len(FEATURES)), FEATURES, rotation=90)
ax.set_yticks(range(len(FEATURES)), FEATURES)
fig.colorbar(image, ax=ax, label="Spearman correlation")
ax.set_title("Training-set Spearman correlations among model features")
fig.tight_layout()
plt.show()'''),
    md("""**Observed pattern.** Eight of the 171 feature pairs have |ρ| ≥ 0.90, in three groups: overage minutes and overage revenue (`ovrmou_Mean`/`ovrrev_Mean`, ρ ≈ 0.998); current, three-month and six-month averages of minutes and of revenue (for example `mou_Mean`/`avg3mou` 0.983 and `rev_Mean`/`avg3rev` 0.957); and handsets issued versus models issued (0.905). Call-attempt volume forms a looser cluster with dropped/blocked calls and minutes (about 0.77–0.85).

**Business relevance.** A customer's usage and billing *level* is persistent across the 3- and 6-month windows, so level-type variables largely repeat one another. Any additional signal is therefore more likely to come from departures from a customer's own history (for example declining usage) or from other attributes such as equipment age.

**Modeling implication.** Redundancy does not harm the ranking quality of tree ensembles and is tolerated by regularized logistic regression, so no feature is dropped. Individual coefficients or importances of correlated features must not be read as separate effects; explanations should refer to groups of related features."""),
    md("""### 4.7 Feature–target relationships

**Analytical question.** Which individual features show any rank-order association with churn, and how strong is it?

**Method.** For each feature, compute the ROC AUC that results from using its raw value as a churn score (training data; missing values excluded). An AUC of 0.5 means no association; below 0.5 means higher values go with *lower* churn. These univariate descriptions are not feature importances and say nothing about causes."""),
    code('''univariate_rows = []
for feature in FEATURES:
    observed = train[feature].notna()
    univariate_rows.append({
        "feature": feature,
        "auc": roc_auc_score(train.loc[observed, "churn"], train.loc[observed, feature]),
        "coverage": observed.mean(),
    })
univariate = (
    pd.DataFrame(univariate_rows)
    .assign(strength=lambda d: (d["auc"] - 0.5).abs())
    .sort_values("strength", ascending=False)
    .reset_index(drop=True)
)
display(univariate[["feature", "auc", "coverage"]].round(3))

fig, ax = plt.subplots(figsize=(8, 6))
colors = np.where(univariate["auc"] >= 0.5, "#db8850", "#477d95")
ax.barh(univariate["feature"], univariate["auc"] - 0.5, color=colors)
ax.invert_yaxis()
ax.axvline(0, color="#444444", linewidth=0.8)
ax.set_xlabel("Univariate AUC minus 0.5 (orange: higher value, more churn; blue: higher value, less churn)")
ax.set_title("Single-feature association with churn (training data)")
fig.tight_layout()
plt.show()'''),
    md("""**Observed pattern.** Equipment age is the strongest single signal (AUC 0.575; older equipment, more churn). Every other feature lies between about 0.456 and 0.525, and lower usage or spending goes with slightly higher churn (for example `totmrc_Mean` 0.456 and `mou_Mean` 0.462).

**Business relevance.** No single behavior separates churners from stayers; equipment age is the clearest individual lever that the business can observe, but its association is modest and not evidence that handset replacement reduces churn.

**Modeling implication.** No feature approaches the near-perfect single-variable separation that would suggest an outcome proxy. The gap between the best single feature (0.575) and the gradient-boosting model (validation ROC AUC 0.675, versus 0.596 for logistic regression) indicates that useful information lies in combinations and non-linear thresholds, which supports retaining the tree ensemble. Overall discrimination remains modest, so the business value is concentrated in the top-ranked tail rather than in classifying every customer (Section 9)."""),
    md("""### 4.8 Missing-value patterns and data-quality concerns

**Analytical question.** Are missing values random noise, or do they identify customer subgroups with different churn? Which values are implausible or extreme?

**Method.** Group the model features into blocks that are missing together, measure each block's training prevalence and churn rate, and count implausible or extreme values. All checks use the training partition; no rows are removed."""),
    code('''missing_blocks = {
    "Current-period usage and billing (6 fields)": [
        "rev_Mean", "mou_Mean", "totmrc_Mean", "ovrmou_Mean", "ovrrev_Mean", "roam_Mean"],
    "Recent change measures (change_mou, change_rev)": ["change_mou", "change_rev"],
    "Six-month averages (avg6mou, avg6rev)": ["avg6mou", "avg6rev"],
    "Equipment age (invalid negatives set to missing)": ["eqpdays"],
}
block_rows = []
for block_name, columns in missing_blocks.items():
    block_missing = train[columns].isna().any(axis=1)
    block_rows.append({
        "block": block_name,
        "customers": int(block_missing.sum()),
        "share_of_training": block_missing.mean(),
        "fields_missing_together": train.loc[block_missing, columns].isna().all(axis=1).mean(),
        "churn_rate": train.loc[block_missing, "churn"].mean(),
    })
block_table = pd.DataFrame(block_rows).set_index("block")
display(block_table.round(4))
any_feature_missing = train[FEATURES].isna().any(axis=1)
print(f"Training customers with any missing model feature: {int(any_feature_missing.sum()):,} "
      f"({any_feature_missing.mean():.1%}); churn rate {train.loc[any_feature_missing, 'churn'].mean():.1%} "
      f"versus {train.loc[~any_feature_missing, 'churn'].mean():.1%} for complete rows.")

fig, ax = plt.subplots(figsize=(9, 3.8))
ordered = block_table.sort_values("churn_rate")
ax.barh(ordered.index, ordered["churn_rate"] * 100, color="#477d95")
ax.axvline(train["churn"].mean() * 100, color="#db8850", linestyle="--",
           label=f"Training churn rate ({train['churn'].mean():.1%})")
for position, (_, row) in enumerate(ordered.iterrows()):
    ax.text(row["churn_rate"] * 100 + 1, position, f"n={int(row['customers']):,}", va="center", fontsize=8)
ax.set_xlim(0, 100)
ax.set_xlabel("Observed churn rate among customers missing the block (%)")
ax.set_title("Churn rate by missing-value block (training data)")
ax.legend(loc="lower right")
fig.tight_layout()
plt.show()

upper_revenue = train["rev_Mean"].quantile(0.999)
quality_checks = pd.Series({
    "rev_Mean < 0": int((train["rev_Mean"] < 0).sum()),
    "totmrc_Mean < 0": int((train["totmrc_Mean"] < 0).sum()),
    "change_mou < -100 (impossible as a percentage drop)": int((train["change_mou"] < -100).sum()),
    "change_mou > 1,000": int((train["change_mou"] > 1000).sum()),
    f"rev_Mean above the training 99.9th percentile ({upper_revenue:.0f})": int((train["rev_Mean"] > upper_revenue).sum()),
    "eqpdays missing after invalid negatives were set to missing": int(train["eqpdays"].isna().sum()),
}, name="training_rows")
display(quality_checks.to_frame())
print(f"Maximum training rev_Mean: {train['rev_Mean'].max():,.0f} (median {train['rev_Mean'].median():.1f})")'''),
    md("""**Observed pattern.** Missingness is informative. Customers missing the recent-change measures churn at about 75.5% (548 training customers), and those missing the current-period usage and billing block at about 68.6% (223 customers), against a 49.6% training average. Customers missing six-month averages churn at about 41.3% (1,720 customers). The invalid equipment-age rows (81 in the training partition) are too few to interpret. Fields inside each block are missing together. Customers with *any* missing model feature (3.8% of the training partition) churn at 48.2%, close to the 49.6% of complete rows, so the signal is specific to particular blocks rather than a general missingness effect. Data-quality issues are otherwise limited: negative revenue or recurring charge occurs in a few rows only, but `change_mou` has extreme values on both sides and `rev_Mean` has a long upper tail (maximum 3,843 against a median of about 48).

**Business relevance.** A customer with no current-period billing or usage record may already be inactive or in the process of leaving, which would make missingness a *symptom* rather than an early-warning signal.

**Modeling implication.** The median imputation with missingness indicators already in the pipeline preserves this signal; imputation alone would erase it. These indicators carry a deployment risk: they are valuable only if Company A would score customers *before* the records go missing, which must be confirmed. Extreme values are not clipped because the tree ensemble is insensitive to them; the standardized logistic regression is more exposed, which may contribute to its weaker ranking (not tested here)."""),
    md("""### 4.9 Assessment: is the current feature set appropriate?

**Conclusion from Sections 4.6–4.8.** For the ranking objective, the validated 19-feature set is appropriate: it contains no single outcome-proxy-like variable, redundancy is tolerated by the chosen models, and missing values are handled in a way that preserves their signal.

**Caveats carried forward.** (1) The definition of `change_mou` is inconsistent with its documentation (Section 6). (2) Missing current-period fields may reflect lines that are already inactive. (3) Equipment age is the only clearly interpretable single driver, and its relationship is associational. (4) Whether every feature was available *before* the churn window cannot be established from the supplied files, so all performance estimates remain conditional on that assumption."""),
]
insert_after(i, new_cells)

# ---------------------------------------------------------------- section 6 feature engineering
i = find("## 6. Feature Engineering")
nb.cells[i].source = """## 6. Feature Engineering

**Objective.** Test whether one business-interpretable transformation adds predictive information beyond the validated 19-feature set, without assuming that it will.

**Methodology.** Feature engineering is deliberately limited to one candidate carried over from the analysis plan. The transformation is a fixed rule with no parameters learned from data, so it cannot leak information from validation or test rows. The comparison itself runs in Section 7.1 using the same partitions, seed, preprocessing, models, and metrics as the baseline.

| Item | Specification |
|---|---|
| Feature name | `usage_decline_flag` |
| Source variable | `change_mou` |
| Business hypothesis | Customers whose recent minutes of use fall below their own recent history are disengaging and are more likely to leave. |
| Definition | 1 if `change_mou` < 0; 0 if `change_mou` ≥ 0; missing if `change_mou` is missing |
| Expected relationship | Positive association with churn |
| Data availability | **Unverified.** The data overview describes `change_mou` as the change versus the previous three-month average but does not state the calculation date relative to the observation date or to the churn window. |
| Leakage risk | Moderate and unresolved. If the measure includes activity after the observation date it would encode part of the outcome period. The "previous three months" wording suggests a historical reference, but the files cannot confirm this. |
| Validation method | Validated features (A) versus validated features plus the flag (B) on identical train and validation partitions; precision@10%, recall@10%, average precision, ROC AUC; paired bootstrap on validation. The held-out test set is not used. |

**Decision rules, fixed before the experiment was run.** The flag shows *evidence of value* only if, relative to the baseline feature set under the same model-selection rule: precision@10% improves by at least 0.010 (about one binomial standard error at 2,000 contacts); the paired-bootstrap 95% interval for that improvement excludes zero; and neither average precision nor ROC AUC falls by more than 0.002. Even then, while temporal availability is unverified the flag is an exploratory finding and is **not** part of the headline model."""
insert_after(i, [
    md("""### 6.1 Reviewing the documented definition of `change_mou`

**Purpose.** Check on training data whether the variable behaves as documented ("percentage change in monthly minutes of use vs previous three month average") before engineering a feature from it.

**Method.** Compare `change_mou` with the signed difference `mou_Mean − avg3mou` and with the corresponding percentage gap, and count values that a percentage change in non-negative usage cannot take. Then define the flag and tabulate churn by flag group."""),
    code('''def usage_decline_flag(change_mou):
    # Fixed rule: 1 if usage declined, 0 otherwise; missing values stay missing.
    return (change_mou < 0).astype(float).where(change_mou.notna())


reference = train[["change_mou", "mou_Mean", "avg3mou"]].dropna()
absolute_gap = reference["mou_Mean"] - reference["avg3mou"]
percent_gap = absolute_gap / reference["avg3mou"].where(reference["avg3mou"] > 0) * 100
definition_check = pd.Series({
    "Training rows with all three fields": len(reference),
    "Pearson r with (mou_Mean - avg3mou)": reference["change_mou"].corr(absolute_gap),
    "Spearman rho with (mou_Mean - avg3mou)": reference["change_mou"].corr(absolute_gap, method="spearman"),
    "Pearson r with percentage gap": reference["change_mou"].corr(percent_gap),
    "Spearman rho with percentage gap": reference["change_mou"].corr(percent_gap, method="spearman"),
    "Share of values below -100": (train["change_mou"] < -100).sum() / train["change_mou"].notna().sum(),
    "Share within 0.01 of (mou_Mean - avg3mou)": np.isclose(reference["change_mou"], absolute_gap, atol=0.01).mean(),
}, name="value")
display(definition_check.to_frame().round(3))

flag_group = np.select(
    [train["change_mou"].isna(), train["change_mou"] < 0],
    ["Missing change_mou", "Usage decline (flag = 1)"],
    default="No decline (flag = 0)",
)
group_table = train.groupby(flag_group)["churn"].agg(customers="size", churn_rate="mean")
display(group_table.assign(churn_rate_percent=group_table["churn_rate"].mul(100).round(1)))'''),
    md("""**Findings.**

1. **Documentation versus data.** The variable is described as a percentage change, yet 22.8% of non-missing training values are below −100, which a percentage change in non-negative minutes cannot produce. Its values track the signed minute difference `mou_Mean − avg3mou` closely (Spearman ρ ≈ 0.99, Pearson r ≈ 0.92) and the percentage gap only weakly (Pearson r ≈ 0.11), but equality holds for only about 2% of rows, so the exact formula cannot be reproduced. It should be treated as a signed change measure with undocumented scale and reference window.
2. **Observation window and temporal availability.** The window relative to the observation date and the churn period is not documented and cannot be verified from the files; the flag is therefore **not production-safe**, and any experiment with it is exploratory.
3. **Incremental information.** The flag is a deterministic function of `change_mou`, which is already a model feature, so it can add information only through functional form. A tree ensemble can learn a split at zero on its own; logistic regression is linear in `change_mou` and could benefit. Descriptively, churn is 51.4% with a decline versus 46.9% without; missing values (75.5%) are already captured by the pipeline's missingness indicators.

These observations are hypotheses for the experiment, not evidence of value."""),
])

# ---------------------------------------------------------------- section 7.1 experiment
i = find("final_model = clone(candidate_models[selected_model_name])")
insert_after(i, [
    md("""### 7.1 Exploratory experiment: validated features versus validated features plus `usage_decline_flag`

**Hypothesis.** Adding the flag improves how well the model ranks future churners at 10% contact capacity, most plausibly for logistic regression.

**Design.** Refit both candidate pipelines, unchanged, on the same training partition with feature set A (19 validated features) and feature set B (A plus the flag); score the same validation partition; apply the same selection rule (validation precision@10%, ROC AUC as tie-breaker). A control check confirms that set A reproduces the validated validation results above. The paired bootstrap resamples validation customers (500 draws, seed 42) and recomputes precision@10% for both feature sets on every draw; it measures validation-sampling variability only. The decision rules from Section 6 are implemented below. The held-out test set is not used, and the headline model and its final fit remain the validated baseline."""),
    code('''EXPLORATORY_FEATURE = "usage_decline_flag"
EXPLORATORY_FEATURES = FEATURES + [EXPLORATORY_FEATURE]
MIN_PRECISION_GAIN = 0.010     # about one binomial standard error at 2,000 contacts
MAX_RANKING_LOSS = 0.002       # tolerated drop in average precision or ROC AUC
N_BOOTSTRAP = 500
TEMPORAL_AVAILABILITY_VERIFIED = False  # cannot be confirmed from the supplied files

train_experiment = train.assign(**{EXPLORATORY_FEATURE: usage_decline_flag(train["change_mou"])})
validation_experiment = validation.assign(**{EXPLORATORY_FEATURE: usage_decline_flag(validation["change_mou"])})


def validation_summary(scores):
    capacity = top_capacity_metrics(y_validation, scores)
    return {
        "precision_at_10_percent": capacity["precision"],
        "recall_at_10_percent": capacity["recall"],
        "average_precision": average_precision_score(y_validation, scores),
        "roc_auc": roc_auc_score(y_validation, scores),
    }


experiment_scores, experiment_rows = {}, []
for feature_set_name, feature_list in (("A: validated features", FEATURES),
                                       ("B: + usage_decline_flag", EXPLORATORY_FEATURES)):
    for model_name, template in candidate_models.items():
        pipeline = clone(template).fit(train_experiment[feature_list], y_train)
        scores = pipeline.predict_proba(validation_experiment[feature_list])[:, 1]
        experiment_scores[(feature_set_name, model_name)] = scores
        experiment_rows.append({"feature_set": feature_set_name, "model": model_name,
                                **validation_summary(scores)})
experiment_table = pd.DataFrame(experiment_rows).set_index(["feature_set", "model"])
display(experiment_table.round(4))

# Control: feature set A must reproduce the validated validation results.
for model_name in candidate_models:
    reproduced = experiment_table.loc[("A: validated features", model_name), "precision_at_10_percent"]
    assert np.isclose(reproduced, validation_results[model_name]["precision_at_10_percent"]), model_name
print("Control passed: feature set A reproduces the validated validation precision@10% for both models.")


def selected_model_for(feature_set_name):
    subset = experiment_table.loc[feature_set_name]
    return max(subset.index, key=lambda m: (subset.loc[m, "precision_at_10_percent"], subset.loc[m, "roc_auc"]))


selected_a = selected_model_for("A: validated features")
selected_b = selected_model_for("B: + usage_decline_flag")

rng = np.random.default_rng(SEED)
y_validation_array = y_validation.to_numpy()
bootstrap_indices = rng.integers(0, len(y_validation_array), size=(N_BOOTSTRAP, len(y_validation_array)), dtype=np.int32)


def paired_precision_differences(scores_a, scores_b):
    differences = np.empty(N_BOOTSTRAP)
    for draw, indices in enumerate(bootstrap_indices):
        resampled_y = y_validation_array[indices]
        differences[draw] = (top_capacity_metrics(resampled_y, scores_b[indices])["precision"]
                             - top_capacity_metrics(resampled_y, scores_a[indices])["precision"])
    return differences


comparisons = [(model_name, model_name) for model_name in candidate_models]
comparisons.append((selected_a, selected_b))
comparison_labels = [f"{a} (same model, B vs A)" for a, _ in comparisons[:-1]]
comparison_labels.append(f"Selected A ({selected_a}) vs selected B ({selected_b})")
comparison_rows = []
for label, (model_a, model_b) in zip(comparison_labels, comparisons):
    row_a = experiment_table.loc[("A: validated features", model_a)]
    row_b = experiment_table.loc[("B: + usage_decline_flag", model_b)]
    differences = paired_precision_differences(
        experiment_scores[("A: validated features", model_a)],
        experiment_scores[("B: + usage_decline_flag", model_b)],
    )
    comparison_rows.append({
        "comparison": label,
        "delta_precision_at_10": row_b["precision_at_10_percent"] - row_a["precision_at_10_percent"],
        "ci95_low": np.percentile(differences, 2.5),
        "ci95_high": np.percentile(differences, 97.5),
        "delta_recall_at_10": row_b["recall_at_10_percent"] - row_a["recall_at_10_percent"],
        "delta_average_precision": row_b["average_precision"] - row_a["average_precision"],
        "delta_roc_auc": row_b["roc_auc"] - row_a["roc_auc"],
    })
comparison_table = pd.DataFrame(comparison_rows).set_index("comparison")
display(comparison_table.round(4))

fig, ax = plt.subplots(figsize=(9, 3.2))
positions = np.arange(len(comparison_table))
ax.errorbar(
    comparison_table["delta_precision_at_10"], positions,
    xerr=[comparison_table["delta_precision_at_10"] - comparison_table["ci95_low"],
          comparison_table["ci95_high"] - comparison_table["delta_precision_at_10"]],
    fmt="o", color="#477d95", capsize=4,
)
ax.axvline(0, color="#444444", linewidth=0.8)
ax.axvline(MIN_PRECISION_GAIN, color="#db8850", linestyle="--", label="Pre-specified minimum gain (0.010)")
ax.set_yticks(positions, comparison_table.index)
ax.set_xlabel("Change in validation precision@10% from adding the flag (paired bootstrap 95% interval)")
ax.set_title("Exploratory feature experiment")
ax.legend(loc="lower right", fontsize=8)
fig.tight_layout()
plt.show()

for model_name in candidate_models:
    score_difference = np.abs(experiment_scores[("B: + usage_decline_flag", model_name)]
                              - experiment_scores[("A: validated features", model_name)])
    print(f"{model_name}: largest validation score change from adding the flag = {score_difference.max():.6f}; "
          f"customers whose score changed = {int((score_difference > 0).sum()):,}")

primary = comparison_table.iloc[-1]
meets_statistical_criteria = bool(
    primary["delta_precision_at_10"] >= MIN_PRECISION_GAIN
    and primary["ci95_low"] > 0
    and primary["delta_average_precision"] >= -MAX_RANKING_LOSS
    and primary["delta_roc_auc"] >= -MAX_RANKING_LOSS
)
adopt_for_headline_model = meets_statistical_criteria and TEMPORAL_AVAILABILITY_VERIFIED
print(f"Primary comparison: {comparison_table.index[-1]}")
print(f"Meets pre-specified statistical criteria: {meets_statistical_criteria}")
print(f"Temporal availability verified: {TEMPORAL_AVAILABILITY_VERIFIED}")
print(f"Adopt usage_decline_flag in the headline model: {adopt_for_headline_model}")
print("Headline model and final fit are unchanged (validated 19-feature set).")'''),
    md("""**Results.** Histogram gradient boosting is unaffected by the flag: adding it changed none of the 20,000 validation scores (largest change 0.000000), so every metric is identical under feature sets A and B (precision@10% 0.765, recall@10% 0.154, average precision 0.662, ROC AUC 0.675). The model already splits on `change_mou` itself and never used the extra column. Logistic regression's scores all shifted (largest change about 0.06), but the effects are negligible and within sampling noise: precision@10% changed by −0.0015 (paired-bootstrap 95% interval −0.0115 to +0.0080), average precision by +0.0006, and ROC AUC by +0.0008. The selected model is histogram gradient boosting under both feature sets, so the primary comparison shows a difference of exactly zero.

**Decision.** The pre-specified criteria (gain of at least 0.010 with a bootstrap interval above zero) are not met, and temporal availability remains unverified, so `usage_decline_flag` is **rejected**. The headline model keeps the validated 19 features.

**Interpretation.** The hypothesis that a binary usage-decline indicator adds information beyond what the models already capture is not supported: `change_mou` already carries the signal, and thresholding it at zero discards its magnitude. The gap between logistic regression (0.622) and histogram gradient boosting (0.765) therefore does not appear to come from a missing zero threshold; it more plausibly reflects interactions and non-linear effects (a technical interpretation that was not tested here). **Limitations:** a single validation split and seed; the bootstrap reflects validation sampling variability only, not variability from model training; and a negative result for this one feature says nothing about other engineered features (for example usage ratios), which were not tested."""),
])

# ---------------------------------------------------------------- section 9 business analysis
old_scenario_md_index = find("## 9. Business Impact Analysis")
old_scenario_text = src(nb.cells[old_scenario_md_index])
scenario_md = old_scenario_text.replace(
    "## 9. Business Impact Analysis",
    "### 9.3 Illustrative financial scenario (risk-only targeting, held-out test top 10%)",
)
nb.cells[old_scenario_md_index].source = """## 9. Business Impact Analysis

**Objective.** Convert predictive ranking into a retention-prioritization recommendation without over-claiming. Four concepts are kept separate throughout this section.

| Concept | Question | Evidence in this notebook | Status |
|---|---|---|---|
| Predictive risk | Which customers are most likely to churn? | Model scores; validation risk deciles; held-out test results | Measured on a random split |
| Customer value | How much revenue is at stake if a customer leaves? | Observed monthly revenue (`rev_Mean`) as a proxy; not margin or lifetime value | Partial proxy |
| Treatment effectiveness | Would outreach actually prevent a customer from leaving? | None. It requires a randomized outreach/control pilot | Unknown; handled by scenarios and break-even analysis |
| Expected business impact | What is the net financial effect? | Scenario arithmetic from stated assumptions | Hypothetical |

**What the model predicts and how it would be used.** The model estimates, for each customer, the probability of churning 31–60 days after the observation date. The proposed operating procedure is to score all eligible customers, rank them, and contact the highest-ranked customers up to the available outreach capacity (assumed here to be 10%). The ranking is a *prioritization* tool: a high score identifies likely churners, not customers who would respond to an offer.

Subsections 9.1–9.2 use the validation partition and a model trained on the training partition only; the held-out test results in Section 8 and in 9.2–9.4 are confirmatory and are not used to choose among strategies."""
insert_after(old_scenario_md_index, [
    md("""### 9.1 Customer risk prioritization (descriptive and predictive insights)

**Analytical question.** How steeply does observed churn rise with predicted risk, and what do the highest-risk customers look like?

**Method.** Score the validation customers with the selected model fitted on the training partition only, split them into ten equal-sized risk groups, and compare the top 10% with the other customers on business-relevant variables. This is descriptive: it profiles who is predicted at risk, not why they churn."""),
    code('''risk_model_dev = candidate_models[selected_model_name]  # fitted on the training partition only
validation_risk = risk_model_dev.predict_proba(X_validation)[:, 1]
risk_decile = pd.qcut(pd.Series(validation_risk).rank(method="first"), 10, labels=False) + 1
decile_table = (
    validation.assign(risk_decile=risk_decile.to_numpy())
    .groupby("risk_decile")["churn"].agg(customers="size", churn_rate="mean")
)
display(decile_table.assign(churn_rate_percent=decile_table["churn_rate"].mul(100).round(1)))

fig, ax = plt.subplots(figsize=(8, 4))
ax.bar(decile_table.index, decile_table["churn_rate"] * 100, color="#477d95")
ax.axhline(validation["churn"].mean() * 100, color="#db8850", linestyle="--",
           label=f"Validation churn rate ({validation['churn'].mean():.1%})")
ax.set_xticks(decile_table.index)
ax.set_xlabel("Predicted-risk decile (10 = highest risk)")
ax.set_ylabel("Observed churn rate (%)")
ax.set_ylim(0, 100)
ax.set_title("Observed churn by predicted-risk decile (validation partition)")
ax.legend()
fig.tight_layout()
plt.show()

top_count = int(len(validation) * OUTREACH_CAPACITY)
in_top = np.zeros(len(validation), dtype=bool)
in_top[np.argsort(-validation_risk, kind="stable")[:top_count]] = True
equipment_age_cut = train["eqpdays"].quantile(0.75)
validation_revenue = validation["rev_Mean"].clip(lower=0)
profile = pd.DataFrame({
    "top 10% (highest risk)": [
        validation.loc[in_top, "eqpdays"].median(), validation.loc[in_top, "mou_Mean"].median(),
        validation.loc[in_top, "change_mou"].median(), validation_revenue[in_top].mean(),
        (validation.loc[in_top, "change_mou"] < 0).mean(), validation.loc[in_top, "change_mou"].isna().mean(),
        (validation.loc[in_top, "eqpdays"] > equipment_age_cut).mean()],
    "other 90%": [
        validation.loc[~in_top, "eqpdays"].median(), validation.loc[~in_top, "mou_Mean"].median(),
        validation.loc[~in_top, "change_mou"].median(), validation_revenue[~in_top].mean(),
        (validation.loc[~in_top, "change_mou"] < 0).mean(), validation.loc[~in_top, "change_mou"].isna().mean(),
        (validation.loc[~in_top, "eqpdays"] > equipment_age_cut).mean()],
}, index=["Median equipment age (days)", "Median monthly minutes of use", "Median change_mou",
          "Mean monthly revenue (negatives clipped)", "Share with change_mou < 0",
          "Share missing change_mou", "Share with equipment older than training 75th percentile"])
display(profile.round(3))'''),
    md("""**Observed pattern.** Observed churn rises steadily from 22.2% in the lowest-risk decile to 76.5% in the highest, against a validation average of about 49.6%. The highest-risk 10% have lower and falling usage (median 209 monthly minutes versus 371; median `change_mou` −91 versus −2.5), older equipment (median 405 versus 334 days; 33% beyond the training 75th percentile versus 24%), a much higher share with missing recent-change measures (6.8% versus 0.2%), and slightly lower monthly revenue (about 53.8 versus 59.0).

**Business relevance.** The queue concentrates customers who are already using the service less — a pattern consistent with disengagement — and a small group lacking recent records, whom Section 4.8 flags as possibly already inactive.

**Implication.** These are *descriptive* characteristics of predicted risk and do not show that usage decline or equipment age *causes* churn. The profile also hints at a tension that Section 9.2 examines: risk-based ranking favors customers with lower revenue."""),
    md("""### 9.2 Targeting strategies under limited outreach capacity

**Analytical question.** If only 10% of customers can be contacted, does ranking by risk alone reach the most valuable churners, or should predicted risk be weighted by customer value?

**Strategies compared (same capacity, same model).**
1. *Random contact* (expected value): the baseline for any prioritization.
2. *Risk score only*: contact the 10% with the highest predicted churn probability.
3. *Risk × monthly revenue*: contact the 10% with the highest expected monthly revenue at risk, using the predicted probability multiplied by observed monthly revenue (negative or missing revenue treated as zero). This assumes the probabilities are reasonably calibrated, which was not tested.

**Metrics.** Churn rate among contacted customers (precision), share of all churners reached (recall), and monthly revenue of the churners reached per contact. Revenue is billing revenue in undocumented units, not margin or lifetime value. Strategy comparison uses the validation partition; held-out test results are reported only as confirmation."""),
    code('''def clipped_revenue(frame):
    return frame["rev_Mean"].clip(lower=0).fillna(0).to_numpy()


def top_positions(strategy_score, contacts):
    return np.argsort(-strategy_score, kind="stable")[:contacts]


def targeting_summary(frame, risk_scores):
    outcomes = frame["churn"].to_numpy()
    revenue = clipped_revenue(frame)
    contacts = max(1, int(len(frame) * OUTREACH_CAPACITY))
    rows = [{
        "strategy": "Random contact (expected)",
        "contacts": contacts,
        "churn_rate_among_contacted": outcomes.mean(),
        "share_of_churners_reached": OUTREACH_CAPACITY,
        "mean_revenue_contacted": revenue.mean(),
        "median_revenue_contacted": np.median(revenue),
        "churner_revenue_per_contact": (outcomes * revenue).mean(),
    }]
    for name, strategy_score in (("Risk score only", risk_scores),
                                 ("Risk x monthly revenue", risk_scores * revenue)):
        chosen = top_positions(strategy_score, contacts)
        rows.append({
            "strategy": name,
            "contacts": contacts,
            "churn_rate_among_contacted": outcomes[chosen].mean(),
            "share_of_churners_reached": outcomes[chosen].sum() / outcomes.sum(),
            "mean_revenue_contacted": revenue[chosen].mean(),
            "median_revenue_contacted": np.median(revenue[chosen]),
            "churner_revenue_per_contact": (outcomes[chosen] * revenue[chosen]).mean(),
        })
    return pd.DataFrame(rows).set_index("strategy")


validation_targeting = targeting_summary(validation, validation_risk)
print("Validation partition (model fitted on training data); used to compare strategies")
display(validation_targeting.round(3))
validation_contacts = int(len(validation) * OUTREACH_CAPACITY)
overlap = len(np.intersect1d(
    top_positions(validation_risk, validation_contacts),
    top_positions(validation_risk * clipped_revenue(validation), validation_contacts),
)) / validation_contacts
print(f"Share of the risk-only contact list that is also in the risk x revenue list: {overlap:.1%}")

fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
strategy_colors = ["#9ba7ae", "#477d95", "#db8850"]
axes[0].bar(validation_targeting.index, validation_targeting["churn_rate_among_contacted"] * 100, color=strategy_colors)
axes[0].set(title="Churners reached per contact", ylabel="Churn rate among contacted (%)", ylim=(0, 100))
axes[1].bar(validation_targeting.index, validation_targeting["churner_revenue_per_contact"], color=strategy_colors)
axes[1].set(title="Monthly revenue of churners reached, per contact", ylabel="Billing units per contact")
for ax in axes:
    ax.tick_params(axis="x", labelrotation=15)
fig.tight_layout()
plt.show()

test_targeting = targeting_summary(test, test_scores)
print("Held-out test partition (final model); confirmation only, not used to choose a strategy")
display(test_targeting.round(3))'''),
    md("""**Observed pattern.** On the validation partition both targeted strategies beat random contact, but they optimize different things.

- *Risk score only:* 76.5% of contacted customers churn (random: 49.6%) and 15.4% of all churners are reached. The monthly revenue of the churners reached is 39.9 per contact, 1.4 times the random figure (28.7).
- *Risk × monthly revenue:* 57.1% of contacted customers churn and 11.5% of churners are reached, so fewer churners, but they are much higher-revenue customers (median monthly revenue on the contact list 131 versus 44). The monthly revenue of churners reached is 82.8 per contact: 2.9 times random and 2.1 times risk-only. The two contact lists share only 19.4% of customers.
- The held-out test confirms the same ordering (risk-only: 78.4% churn rate, 39.8 revenue per contact; risk × revenue: 55.0% and 80.4).

**Business relevance.** The better strategy depends on the objective: *reach the most churners* favors risk-only; *protect the most monthly revenue under a fixed contact budget* favors risk × revenue. The revenue-weighted list is not driven by a few extreme accounts (its median contact revenue, 131, is close to its mean, 150).

**Caveats.** Observed monthly revenue stands in for customer value and ignores margin, tenure, and future value. The product of probability and revenue assumes that predicted probabilities are calibrated, which was not tested. Neither strategy says who would *respond* to an offer; higher-value customers could be more or less persuadable. Treatment effectiveness remains unknown.

**Implication for the proposal.** Treat the two lists as candidate arms of a pilot, each with a randomized no-contact control group, rather than as a settled choice."""),
    md(scenario_md.replace("## 9. Business Impact Analysis", "")),
])

scenario_code_index = find("selected_churner_revenue = selected_test.loc[")
insert_after(scenario_code_index, [
    md("""### 9.4 Break-even treatment effect

**Analytical question.** Because the effectiveness of outreach is unknown, how large would it have to be for contacting each strategy's customers to pay for itself?

**Method.** The break-even prevented fraction is the share of would-be churners among the contacted customers that outreach must retain for contribution to equal total cost per contact, using the scenario assumptions in 9.3 (30% contribution margin, six retained months) and the held-out test strategies in 9.2. Total cost per contact (including any offer) is varied over 2, 5 and 10 billing units; the offer cost is an assumption, not an estimate. A value above 100% means that the strategy cannot pay for itself at that cost."""),
    code('''value_factor = contribution_margin_assumption * retained_months_assumption
cost_grid = [2.0, 5.0, 10.0]
break_even = pd.DataFrame(
    {cost: test_targeting["churner_revenue_per_contact"].rdiv(cost / value_factor)
     for cost in cost_grid}
)
break_even.columns = [f"cost {cost:.0f} per contact" for cost in cost_grid]
display(break_even.apply(lambda column: column.map("{:.1%}".format)))'''),
    md("""**Observed result.** At 2 billing units per contact (the scenario's outreach cost, with no offer cost) the break-even prevented fraction is 3.9% for random contact, 2.8% for risk-only, and 1.4% for risk × monthly revenue. At 10 units per contact, which stands in for a costlier offer, the thresholds rise to 19.5%, 13.9%, and 6.9%. The 2.8% for risk-only differs slightly from the 2.75% in 9.3 because this table treats missing revenue as zero.

**Interpretation.** Because each contact on the revenue-weighted list protects roughly twice as much monthly revenue, outreach there needs to retain about half as large a share of would-be churners to pay for itself. This is a statement about economics, not feasibility: nothing in this analysis estimates how many churners outreach can retain, so even the lower thresholds may be unattainable. The thresholds also exclude other costs such as discounts or margin loss. The key output of a pilot is the *measured incremental retention* compared with these break-even levels."""),
])

# ---------------------------------------------------------------- sections 10 and 11
i = find("## 10. Conclusions and Recommendations")
nb.cells[i].source = """@@CONCLUSIONS@@"""
i = find("## 11. Limitations and Next Steps")
nb.cells[i].source = """@@LIMITATIONS@@"""

for cell in nb.cells:
    if cell.cell_type == "code":
        cell.outputs = []
        cell.execution_count = None
nbf.write(nb, DRAFT)
remaining = sorted({m for c in nb.cells for m in re.findall(r"@@[A-Z_]+@@", c.source)})
print(f"Wrote {DRAFT.name}: {len(nb.cells)} cells; unresolved placeholders: {remaining}")
