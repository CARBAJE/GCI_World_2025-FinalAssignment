"""Code-cell sources for the controlled feature assessment (built into the notebook by build_feature_assessment.py)."""

CODE_SCOPE_MISSING = r'''SENSITIVE_PROXY_COLUMNS = [
    "ethnic", "marital", "kid0_2", "kid3_5", "kid6_10", "kid11_15", "kid16_17", "income",
    "ownrent", "dwlltype", "dwllsize", "HHstatin", "numbcars", "adults", "lor", "forgntvl",
    "truck", "rv", "infobase", "creditcd", "crclscod", "area", "prizm_social_one",
]
APPROVED_NUMERIC = ["hnd_price", "uniqsubs", "actvsubs", "totrev"]
APPROVED_CATEGORICAL = ["hnd_webcap", "dualband", "refurb_new", "asl_flag"]
PROXY_REVIEW_FEATURES = ["hnd_price", "asl_flag"]  # possible socioeconomic proxies

predictor_columns = [c for c in df.columns if c not in ("churn", "Customer_ID")]
assert set(SENSITIVE_PROXY_COLUMNS) <= set(predictor_columns)
screening_columns = [c for c in predictor_columns if c not in SENSITIVE_PROXY_COLUMNS]
numeric_screen = [c for c in screening_columns if pd.api.types.is_numeric_dtype(train[c])]
categorical_screen = [c for c in screening_columns if c not in numeric_screen]
y_train_array = y_train.to_numpy()
TRAIN_CHURN_RATE = float(y_train_array.mean())


def wilson_interval(successes, n, z=1.96):
    'Wilson score interval for a proportion (vectorized).'
    successes, n = np.asarray(successes, dtype=float), np.asarray(n, dtype=float)
    p = successes / n
    denominator = 1 + z ** 2 / n
    centre = (p + z ** 2 / (2 * n)) / denominator
    half = z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / denominator
    return centre - half, centre + half


scope_summary = pd.Series({
    "Columns in the joined table": df.shape[1],
    "Predictor columns (excluding churn and Customer_ID)": len(predictor_columns),
    "Sensitive or proxy columns (excluded; no outcome analysis)": len(SENSITIVE_PROXY_COLUMNS),
    "Screened non-sensitive columns": len(screening_columns),
    "   of which numeric": len(numeric_screen),
    "   of which categorical": len(categorical_screen),
    "Columns in the validated model": len(FEATURES),
}, name="count")
display(scope_summary.to_frame())

missing_mask = train[screening_columns].isna()
blocks = {}
for column in screening_columns:
    if missing_mask[column].any():
        blocks.setdefault(missing_mask[column].to_numpy().tobytes(), []).append(column)
block_rows = []
for columns in blocks.values():
    mask = missing_mask[columns[0]].to_numpy()
    n_missing, churned = int(mask.sum()), int(y_train_array[mask].sum())
    low, high = wilson_interval(churned, n_missing)
    block_rows.append({
        "block": columns[0] + (f" (+{len(columns) - 1})" if len(columns) > 1 else ""),
        "n_columns": len(columns),
        "missing_percent": 100 * n_missing / len(train),
        "n_missing": n_missing,
        "churn_when_missing": churned / n_missing,
        "ci95_low": float(low), "ci95_high": float(high),
        "churn_when_present": float(y_train_array[~mask].mean()),
        "model_features_in_block": sum(c in FEATURES for c in columns),
        "columns": ", ".join(columns),
    })
block_table = pd.DataFrame(block_rows).sort_values("n_missing", ascending=False).reset_index(drop=True)
display(block_table.drop(columns="columns").round(3))
n_columns_with_missing = sum(len(b) for b in blocks.values())
print(f"{n_columns_with_missing} of {len(screening_columns)} screened columns have missing values, "
      f"in {len(blocks)} distinct missingness patterns.")

MIN_PLOT_COUNT = 20  # blocks with fewer customers stay in the table but give uninformative intervals
plot_blocks = block_table[block_table["n_missing"] >= MIN_PLOT_COUNT].reset_index(drop=True)
fig, (ax_share, ax_churn) = plt.subplots(1, 2, figsize=(12.5, 0.38 * len(plot_blocks) + 2.2), sharey=True)
y_pos = np.arange(len(plot_blocks))
ax_share.barh(y_pos, plot_blocks["missing_percent"], color="#477d95")
ax_share.set_yticks(y_pos, plot_blocks["block"], fontsize=8)
ax_share.invert_yaxis()
ax_share.set_xlabel("Training customers with a missing value (%)")
ax_share.set_title("Share missing (blocks of columns missing together)", fontsize=10)
for pos, (pct, n_block) in enumerate(zip(plot_blocks["missing_percent"], plot_blocks["n_missing"])):
    ax_share.text(pct, pos, f" n={n_block:,}", va="center", fontsize=7.5)
ax_share.set_xlim(0, plot_blocks["missing_percent"].max() * 1.25)
ax_churn.errorbar(plot_blocks["churn_when_missing"] * 100, y_pos,
                  xerr=[(plot_blocks["churn_when_missing"] - plot_blocks["ci95_low"]) * 100,
                        (plot_blocks["ci95_high"] - plot_blocks["churn_when_missing"]) * 100],
                  fmt="o", color="#db8850", capsize=3)
ax_churn.axvline(TRAIN_CHURN_RATE * 100, color="#444444", linewidth=0.9, linestyle="--")
ax_churn.set_xlabel("Churn rate when the block is missing (%, Wilson 95% interval)")
ax_churn.set_title(f"Churn when missing (dashed: training average {TRAIN_CHURN_RATE:.1%})", fontsize=10)
ax_share.grid(axis="x", alpha=0.25)
ax_churn.grid(axis="x", alpha=0.25)
fig.suptitle(f"Missingness patterns in the {len(screening_columns)} screened non-sensitive columns (training partition; blocks with fewer than {MIN_PLOT_COUNT} customers not plotted)", fontsize=10.5)
fig.tight_layout()
plt.show()
'''

CODE_REDUNDANCY = r'''from scipy.cluster.hierarchy import leaves_list, linkage
from scipy.spatial.distance import squareform

varying_numeric = [c for c in numeric_screen if train[c].nunique() > 1]
rho = train[varying_numeric].corr(method="spearman").fillna(0.0)
abs_rho = rho.abs()
distance = 1 - abs_rho.to_numpy()
np.fill_diagonal(distance, 0.0)
distance = (distance + distance.T) / 2
ordered = [varying_numeric[i] for i in leaves_list(linkage(squareform(distance, checks=False), method="average"))]

REDUNDANCY_THRESHOLD = 0.90
parent = {c: c for c in varying_numeric}


def find_root(column):
    while parent[column] != column:
        parent[column] = parent[parent[column]]
        column = parent[column]
    return column


high_pairs = [(a, b) for i, a in enumerate(varying_numeric) for b in varying_numeric[i + 1:]
              if abs_rho.loc[a, b] >= REDUNDANCY_THRESHOLD]
for a, b in high_pairs:
    parent[find_root(a)] = find_root(b)
groups = {}
for column in varying_numeric:
    groups.setdefault(find_root(column), []).append(column)
redundancy_rows = []
for members in groups.values():
    if len(members) > 1:
        in_model = [m for m in members if m in FEATURES]
        redundancy_rows.append({
            "n_members": len(members),
            "in_validated_model": ", ".join(in_model) or "-",
            "not_in_model": ", ".join(m for m in members if m not in FEATURES) or "-",
        })
redundancy_table = pd.DataFrame(redundancy_rows).sort_values("n_members", ascending=False).reset_index(drop=True)
display(redundancy_table)
print(f"{len(varying_numeric)} non-constant numeric screened columns; {len(high_pairs)} pairs with |Spearman rho| >= {REDUNDANCY_THRESHOLD}; "
      f"{len(redundancy_table)} redundancy groups.")

fig, ax = plt.subplots(figsize=(11, 9.4))
image = ax.imshow(rho.loc[ordered, ordered].to_numpy(), cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(len(ordered)), ordered, rotation=90, fontsize=5.5)
ax.set_yticks(range(len(ordered)), ordered, fontsize=5.5)
for tick_set in (ax.get_xticklabels(), ax.get_yticklabels()):
    for label in tick_set:
        name = label.get_text()
        if name in FEATURES:
            label.set_color("#1f5f8b"); label.set_fontweight("bold")
        elif name in APPROVED_NUMERIC:
            label.set_color("#c0600f"); label.set_fontweight("bold")
fig.colorbar(image, ax=ax, fraction=0.035, pad=0.02, label="Spearman rank correlation")
ax.set_title("Rank-correlation structure of the screened numeric columns, clustered "
             "(blue labels: validated model; orange: approved numeric candidates)", fontsize=10)
fig.tight_layout()
plt.show()
'''

CODE_UNIVARIATE = r'''from matplotlib.patches import Patch

n_pos, n_neg = int(y_train_array.sum()), int(len(y_train_array) - y_train_array.sum())
null_se = float(np.sqrt((n_pos + n_neg + 1) / (12 * n_pos * n_neg)))  # SE of AUC under no association
signal_rows = []
for column in varying_numeric:
    observed = train[column].notna().to_numpy()
    signal_rows.append({"feature": column, "auc": roc_auc_score(y_train_array[observed], train.loc[observed, column]),
                        "missing_percent": 100 * (1 - observed.mean())})
signal_table = pd.DataFrame(signal_rows)
signal_table["strength"] = (signal_table["auc"] - 0.5).abs()
signal_table["status"] = np.select(
    [signal_table["feature"].isin(FEATURES), signal_table["feature"].isin(APPROVED_NUMERIC)],
    ["In validated model", "Approved numeric candidate"], default="Not in model")
signal_table = signal_table.sort_values("strength", ascending=False).reset_index(drop=True)
display(signal_table.head(25).drop(columns="strength").round(3))
print("Approved numeric candidates:")
display(signal_table[signal_table["feature"].isin(APPROVED_NUMERIC)].drop(columns="strength").round(3))
print(f"Approximate null standard error of a univariate AUC: {null_se:.4f}; the +/-1.96 SE band is about +/-{1.96 * null_se:.3f}.")
print(f"Largest |AUC - 0.5| among all screened numeric columns: {signal_table['strength'].max():.3f} "
      f"({signal_table.loc[0, 'feature']}); no column approaches the near-perfect separation expected of an outcome proxy.")

top = signal_table.head(25).iloc[::-1]
colors = top["status"].map({"In validated model": "#477d95", "Approved numeric candidate": "#db8850", "Not in model": "#b0b0b0"})
fig, ax = plt.subplots(figsize=(9, 7))
ax.barh(top["feature"], top["auc"] - 0.5, left=0.5, color=colors, zorder=2)
ax.axvline(0.5, color="#444444", linewidth=0.9, zorder=3)
ax.axvspan(0.5 - 1.96 * null_se, 0.5 + 1.96 * null_se, color="#dddddd", alpha=0.8, zorder=0)
ax.set_xlabel("Univariate ROC AUC against churn (training; 0.5 = no association; below 0.5: higher values, less churn)", fontsize=9)
ax.set_title("Strongest univariate signals among the screened numeric columns", fontsize=10.5)
ax.legend(handles=[Patch(color="#477d95", label="In validated model"), Patch(color="#db8850", label="Approved numeric candidate"),
                   Patch(color="#b0b0b0", label="Not in model"), Patch(color="#dddddd", label="No-association band (+/-1.96 SE)")],
          loc="lower right", fontsize=8)
ax.grid(axis="x", alpha=0.25)
fig.tight_layout()
plt.show()
'''

CODE_CATEGORICAL = r'''category_rows = []
fig, axes = plt.subplots(1, 4, figsize=(15, 3.9), sharey=True)
for ax, column in zip(axes, APPROVED_CATEGORICAL):
    levels = train[column].fillna("Missing").astype(str)
    counts = train.groupby(levels)["churn"].agg(["sum", "count"])
    counts["rate"] = counts["sum"] / counts["count"]
    counts["low"], counts["high"] = wilson_interval(counts["sum"], counts["count"])
    for level, row in counts.iterrows():
        category_rows.append({"feature": column, "level": level, "n": int(row["count"]), "share_percent": 100 * row["count"] / len(train),
                              "churn_rate": row["rate"], "ci95_low": row["low"], "ci95_high": row["high"]})
    counts = counts[counts["count"] >= 20]  # tiny levels stay in the table below but give uninformative intervals
    positions = np.arange(len(counts))
    ax.bar(positions, counts["rate"] * 100, color="#477d95", width=0.65)
    ax.errorbar(positions, counts["rate"] * 100, yerr=[(counts["rate"] - counts["low"]) * 100, (counts["high"] - counts["rate"]) * 100],
                fmt="none", ecolor="#222222", capsize=3)
    ax.axhline(TRAIN_CHURN_RATE * 100, color="#db8850", linestyle="--", linewidth=1)
    ax.set_xticks(positions, [f"{level}\nn={int(n):,}" for level, n in zip(counts.index, counts["count"])], fontsize=7.5)
    ax.set_title(column + (" (proxy review)" if column in PROXY_REVIEW_FEATURES else ""), fontsize=10)
    ax.set_ylim(0, 100)
    ax.grid(axis="y", alpha=0.25)
axes[0].set_ylabel("Churn rate (%) with Wilson 95% interval")
fig.suptitle(f"Churn by level of the approved categorical candidates (training; dashed: average {TRAIN_CHURN_RATE:.1%}; missing kept as its own level; levels with fewer than 20 customers not plotted)",
             fontsize=10)
fig.tight_layout()
plt.show()
category_table = pd.DataFrame(category_rows)
display(category_table.round(3))
'''

CODE_CANDIDATES = r'''def add_engineered_features(frame):
    'Fixed-rule features with no learned parameters; undefined denominators give missing values.'
    out = frame.copy()
    tenure_days = out["months"] * 30.4
    out["eqp_age_to_tenure"] = (out["eqpdays"] / tenure_days).where(tenure_days > 0)
    out["usage_trend_ratio"] = (out["avg3mou"] / out["avg6mou"]).where(out["avg6mou"] > 0)
    out["recurring_charge_share"] = (out["totmrc_Mean"] / out["rev_Mean"]).where(out["rev_Mean"] > 0)
    out["revenue_instability"] = ((out["avg3rev"] - out["avg6rev"]).abs() / out["avg6rev"]).where(out["avg6rev"] > 0)
    return out


ENGINEERED_CANDIDATES = ["eqp_age_to_tenure", "usage_trend_ratio", "recurring_charge_share", "revenue_instability"]
train_fa = add_engineered_features(train)
validation_fa = add_engineered_features(validation)
for column in ENGINEERED_CANDIDATES:
    assert np.isfinite(train_fa[column].dropna()).all() and np.isfinite(validation_fa[column].dropna()).all(), column

MAX_MISSING_SHARE = 0.20  # pre-specified data-quality gate
quality_rows = []
for column in APPROVED_NUMERIC + ENGINEERED_CANDIDATES:
    values = train_fa[column]
    nearest = train_fa[FEATURES].corrwith(values, method="spearman").abs()
    quality_rows.append({
        "candidate": column,
        "type": "engineered" if column in ENGINEERED_CANDIDATES else "numeric",
        "missing_percent": 100 * values.isna().mean(),
        "zero_percent": 100 * (values == 0).mean(),
        "negative_count": int((values < 0).sum()),
        "distinct_values": int(values.nunique()),
        "p01": values.quantile(0.01), "median": values.median(), "p99": values.quantile(0.99), "maximum": values.max(),
        "max_abs_spearman_with_model_feature": nearest.max(),
        "most_similar_model_feature": nearest.idxmax(),
        "quality_pass": bool(values.isna().mean() <= MAX_MISSING_SHARE and values.nunique() > 1),
    })
for column in APPROVED_CATEGORICAL:
    shares = train[column].fillna("Missing").astype(str).value_counts(normalize=True)
    quality_rows.append({
        "candidate": column, "type": "categorical", "missing_percent": 100 * train[column].isna().mean(),
        "distinct_values": int(shares.size), "smallest_level_percent": 100 * shares.min(), "largest_level_percent": 100 * shares.max(),
        "quality_pass": bool(int((shares >= 0.01).sum()) >= 2),  # missing is kept as its own level
    })
candidate_quality = pd.DataFrame(quality_rows).set_index("candidate")
display(candidate_quality.round(3))
DATA_QUALITY_OK = candidate_quality["quality_pass"].to_dict()

ratio_checks = pd.Series({
    "eqp_age_to_tenure > 1 (equipment older than the account)": float((train_fa["eqp_age_to_tenure"] > 1).mean() * 100),
    "usage_trend_ratio undefined (avg6mou <= 0 or missing)": float(train_fa["usage_trend_ratio"].isna().mean() * 100),
    "recurring_charge_share undefined (rev_Mean <= 0 or missing)": float(train_fa["recurring_charge_share"].isna().mean() * 100),
    "recurring_charge_share > 1": float((train_fa["recurring_charge_share"] > 1).mean() * 100),
    "revenue_instability undefined (avg6rev <= 0 or missing)": float(train_fa["revenue_instability"].isna().mean() * 100),
}, name="percent of training customers")
display(ratio_checks.round(2).to_frame())
print("All candidates pass the pre-specified data-quality gate:", all(DATA_QUALITY_OK.values()))
print("Proxy-review candidates (no demographic fairness analysis is authorized or performed):", ", ".join(PROXY_REVIEW_FEATURES))
'''

CODE_LIFECYCLE = r'''tenure_band = pd.qcut(train["months"], 5, duplicates="drop")
equipment_band = pd.qcut(train["eqpdays"], 5, duplicates="drop")
lifecycle = train.groupby([tenure_band, equipment_band], observed=True)["churn"].agg(["mean", "count"])
rate_grid = lifecycle["mean"].unstack()
count_grid = lifecycle["count"].unstack()
MIN_CELL_COUNT = 150
print(f"Spearman correlation between tenure (months) and equipment age (eqpdays), training: "
      f"{train[['months', 'eqpdays']].corr(method='spearman').iloc[0, 1]:.2f}")

ratio_decile = pd.qcut(train_fa["eqp_age_to_tenure"], 10, duplicates="drop")
decile_stats = train_fa.groupby(ratio_decile, observed=True).agg(
    n=("churn", "size"), churned=("churn", "sum"), median_ratio=("eqp_age_to_tenure", "median"))
decile_stats["rate"] = decile_stats["churned"] / decile_stats["n"]
decile_stats["low"], decile_stats["high"] = wilson_interval(decile_stats["churned"], decile_stats["n"])
display(decile_stats.round(3))

fig, (ax_grid, ax_ratio) = plt.subplots(1, 2, figsize=(14, 5.2), gridspec_kw={"width_ratios": [1.15, 1]})
masked = np.ma.masked_where(count_grid.to_numpy() < MIN_CELL_COUNT, rate_grid.to_numpy() * 100)
image = ax_grid.imshow(masked, cmap="YlOrRd", origin="lower", aspect="auto")
for i in range(rate_grid.shape[0]):
    for j in range(rate_grid.shape[1]):
        if count_grid.iloc[i, j] >= MIN_CELL_COUNT:
            ax_grid.text(j, i, f"{rate_grid.iloc[i, j] * 100:.0f}%\nn={int(count_grid.iloc[i, j]):,}", ha="center", va="center", fontsize=7.5)
ax_grid.set_xticks(range(rate_grid.shape[1]), [f"{max(iv.left, 0):.0f}-{iv.right:.0f}" for iv in rate_grid.columns], fontsize=8)
ax_grid.set_yticks(range(rate_grid.shape[0]), [f"{max(iv.left, 0):.0f}-{iv.right:.0f}" for iv in rate_grid.index], fontsize=8)
ax_grid.set_xlabel("Equipment age quintile (days, eqpdays)")
ax_grid.set_ylabel("Tenure quintile (months in service)")
ax_grid.set_title(f"Churn rate by tenure and equipment age (cells with n < {MIN_CELL_COUNT} blank)", fontsize=10)
fig.colorbar(image, ax=ax_grid, label="Churn rate (%)")
positions = np.arange(len(decile_stats))
ax_ratio.errorbar(positions, decile_stats["rate"] * 100,
                  yerr=[(decile_stats["rate"] - decile_stats["low"]) * 100, (decile_stats["high"] - decile_stats["rate"]) * 100],
                  fmt="o-", color="#477d95", capsize=3)
ax_ratio.axhline(TRAIN_CHURN_RATE * 100, color="#db8850", linestyle="--", linewidth=1)
ax_ratio.set_xticks(positions, [f"D{i + 1}\n{m:.2f}" for i, m in enumerate(decile_stats["median_ratio"])], fontsize=8)
ax_ratio.set_xlabel("Decile of eqp_age_to_tenure (median ratio shown)")
ax_ratio.set_ylabel("Churn rate (%) with Wilson 95% interval")
ax_ratio.set_title("Churn by equipment age relative to account tenure", fontsize=10)
ax_ratio.grid(axis="y", alpha=0.25)
fig.tight_layout()
plt.show()
'''

CODE_PROTOCOL = r'''import time

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder

# Pre-specified protocol constants (fixed before any experiment below was run)
FEATURE_SEEDS = (42, 43, 44, 45, 46)
MIN_SEEDS_MEETING_GAIN = 4          # seeds in which the gain must reach MIN_PRECISION_GAIN
ABLATION_RETAIN_DROP = 0.005        # retain a feature if removing it lowers mean precision@10% by at least this much
MAX_MODEL_FITS = 70                 # hard cap on model fits for all experiments in Sections 7.2-7.3
GROUP_FEATURES = {
    "B: + numerical candidates": list(APPROVED_NUMERIC),
    "C: + categorical candidates": list(APPROVED_CATEGORICAL),
    "D: + engineered candidates": list(ENGINEERED_CANDIDATES),
}
fit_counter = {"fits": 0}


def build_gradient_boosting(numeric_columns, categorical_columns, seed):
    'Same estimator settings as the validated model; categorical inputs are one-hot encoded with Missing as a level.'
    numeric_block = SimpleImputer(strategy="median", add_indicator=True)
    if categorical_columns:
        preprocessing = ColumnTransformer([
            ("numeric", numeric_block, list(numeric_columns)),
            ("categorical", make_pipeline(SimpleImputer(strategy="constant", fill_value="Missing"),
                                          OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
             list(categorical_columns)),
        ])
    else:
        preprocessing = numeric_block
    return make_pipeline(preprocessing, HistGradientBoostingClassifier(
        max_iter=200, max_leaf_nodes=15, l2_regularization=1.0, random_state=seed))


def run_configuration(numeric_columns, categorical_columns, seed):
    fit_counter["fits"] += 1
    assert fit_counter["fits"] <= MAX_MODEL_FITS, "experimental budget exceeded"
    columns = list(numeric_columns) + list(categorical_columns)
    started = time.perf_counter()
    model = build_gradient_boosting(numeric_columns, categorical_columns, seed).fit(train_fa[columns], y_train)
    fit_seconds = time.perf_counter() - started
    scores = model.predict_proba(validation_fa[columns])[:, 1]
    final_step = model[-1]
    return scores, {**validation_summary(scores), "fit_seconds": fit_seconds,
                    "model_inputs": int(final_step.n_features_in_), "boosting_iterations": int(final_step.n_iter_)}
'''

CODE_EXPERIMENT = r'''CONFIGURATIONS = {"A: baseline (19 features)": (list(FEATURES), [])}
for name, added in GROUP_FEATURES.items():
    if name.startswith("C"):
        CONFIGURATIONS[name] = (list(FEATURES), added)
    else:
        CONFIGURATIONS[name] = (list(FEATURES) + added, [])

experiment_scores, experiment_records = {}, []
for name, (numeric_columns, categorical_columns) in CONFIGURATIONS.items():
    for seed in FEATURE_SEEDS:
        scores, metrics = run_configuration(numeric_columns, categorical_columns, seed)
        experiment_scores[(name, seed)] = scores
        experiment_records.append({"configuration": name, "seed": seed, **metrics})
experiment_results = pd.DataFrame(experiment_records)

# Control: baseline at the validated seed must reproduce the validated histogram-gradient-boosting results.
control = experiment_results[(experiment_results["configuration"] == "A: baseline (19 features)") & (experiment_results["seed"] == SEED)].iloc[0]
validated = validation_results["Histogram gradient boosting"]
assert np.isclose(control["precision_at_10_percent"], validated["precision_at_10_percent"])
assert np.isclose(control["roc_auc"], validated["roc_auc"]) and np.isclose(control["average_precision"], validated["average_precision"])
print("Control passed: configuration A at seed 42 reproduces the validated validation metrics "
      f"(precision@10% {control['precision_at_10_percent']:.3f}, ROC AUC {control['roc_auc']:.3f}).")

metric_columns = ["precision_at_10_percent", "recall_at_10_percent", "average_precision", "roc_auc"]


def summarize_configurations(results):
    summary = results.groupby("configuration", sort=False).agg(
        precision_at_10_mean=("precision_at_10_percent", "mean"), precision_at_10_sd=("precision_at_10_percent", "std"),
        recall_at_10_mean=("recall_at_10_percent", "mean"), average_precision_mean=("average_precision", "mean"),
        roc_auc_mean=("roc_auc", "mean"), fit_seconds_mean=("fit_seconds", "mean"),
        model_inputs=("model_inputs", "first"), boosting_iterations_mean=("boosting_iterations", "mean"))
    return summary


display(summarize_configurations(experiment_results).round(4))
print("Seed-level validation precision@10% (rows: configuration, columns: model seed):")
display(experiment_results.pivot(index="configuration", columns="seed", values="precision_at_10_percent").loc[list(CONFIGURATIONS)].round(4))


def compare_with_reference(name, reference_name, results, scores_store):
    'Paired comparison of one configuration against a reference over the same seeds and validation customers.'
    own = results[results["configuration"] == name].set_index("seed")
    ref = results[results["configuration"] == reference_name].set_index("seed")
    deltas = {metric: (own[metric] - ref[metric]) for metric in metric_columns}
    boot = paired_precision_differences(scores_store[(reference_name, SEED)], scores_store[(name, SEED)])
    return {
        "configuration": name,
        "delta_precision_seed42": deltas["precision_at_10_percent"][SEED],
        "ci95_low": float(np.percentile(boot, 2.5)), "ci95_high": float(np.percentile(boot, 97.5)),
        "delta_precision_mean": deltas["precision_at_10_percent"].mean(),
        "delta_precision_sd": deltas["precision_at_10_percent"].std(),
        "seeds_meeting_gain": int((deltas["precision_at_10_percent"] >= MIN_PRECISION_GAIN).sum()),
        "seeds_positive": int((deltas["precision_at_10_percent"] > 0).sum()),
        "delta_recall_seed42": deltas["recall_at_10_percent"][SEED],
        "delta_ap_seed42": deltas["average_precision"][SEED], "delta_ap_mean": deltas["average_precision"].mean(),
        "delta_auc_seed42": deltas["roc_auc"][SEED], "delta_auc_mean": deltas["roc_auc"].mean(),
        "per_seed_delta": " ".join(f"{v:+.3f}" for v in deltas["precision_at_10_percent"]),
    }


def apply_statistical_criteria(row):
    return {
        "gain_at_least_0.010": row["delta_precision_seed42"] >= MIN_PRECISION_GAIN,
        "interval_excludes_zero": row["ci95_low"] > 0,
        "gain_in_at_least_4_of_5_seeds": row["seeds_meeting_gain"] >= MIN_SEEDS_MEETING_GAIN,
        "average_precision_ok": min(row["delta_ap_seed42"], row["delta_ap_mean"]) >= -MAX_RANKING_LOSS,
        "roc_auc_ok": min(row["delta_auc_seed42"], row["delta_auc_mean"]) >= -MAX_RANKING_LOSS,
    }


BASELINE_NAME = "A: baseline (19 features)"
comparison_rows = [compare_with_reference(name, BASELINE_NAME, experiment_results, experiment_scores) for name in GROUP_FEATURES]
comparison = pd.DataFrame(comparison_rows).set_index("configuration")


def build_criteria(table):
    flags = pd.DataFrame({name: apply_statistical_criteria(table.loc[name]) for name in table.index}).T
    flags["meets_statistical_criteria"] = flags.all(axis=1)
    return flags


criteria = build_criteria(comparison)
display(comparison.round(4))
display(criteria)
'''

CODE_COMBINATION = r'''successful_groups = [name for name in comparison.index if criteria.loc[name, "meets_statistical_criteria"]]
print("Groups meeting all pre-specified statistical criteria:", successful_groups or "none")
combination_name = "E: combination of successful groups"
if len(successful_groups) >= 2:
    combined_numeric, combined_categorical = list(FEATURES), []
    for name in successful_groups:
        if name.startswith("C"):
            combined_categorical += GROUP_FEATURES[name]
        else:
            combined_numeric += GROUP_FEATURES[name]
    CONFIGURATIONS[combination_name] = (combined_numeric, combined_categorical)
    combined_records = []
    for seed in FEATURE_SEEDS:
        scores, metrics = run_configuration(combined_numeric, combined_categorical, seed)
        experiment_scores[(combination_name, seed)] = scores
        combined_records.append({"configuration": combination_name, "seed": seed, **metrics})
    experiment_results = pd.concat([experiment_results, pd.DataFrame(combined_records)], ignore_index=True)
    row = compare_with_reference(combination_name, BASELINE_NAME, experiment_results, experiment_scores)
    comparison = pd.concat([comparison, pd.DataFrame([row]).set_index("configuration")])
    criteria = build_criteria(comparison)
    display(comparison.loc[[combination_name]].round(4))
    display(criteria.loc[[combination_name]])
else:
    print("Configuration E (combination) was not run: fewer than two groups met the criteria, so there is nothing to combine.")
print(f"Model fits used so far: {fit_counter['fits']} of {MAX_MODEL_FITS}")
'''

CODE_FOREST = r'''fig, ax = plt.subplots(figsize=(9.5, 0.9 * len(comparison) + 2.4))
positions = np.arange(len(comparison))[::-1]
ax.errorbar(comparison["delta_precision_seed42"], positions,
            xerr=[comparison["delta_precision_seed42"] - comparison["ci95_low"], comparison["ci95_high"] - comparison["delta_precision_seed42"]],
            fmt="D", color="#477d95", capsize=5, label="Seed 42: change vs baseline (paired-bootstrap 95% interval)")
for pos, name in zip(positions, comparison.index):
    own = experiment_results[experiment_results["configuration"] == name].set_index("seed")["precision_at_10_percent"]
    ref = experiment_results[experiment_results["configuration"] == BASELINE_NAME].set_index("seed")["precision_at_10_percent"]
    ax.scatter((own - ref).to_numpy(), np.full(len(own), pos) + 0.18, s=18, color="#db8850", zorder=3,
               label="Each of the five seeds" if pos == positions[0] else None)
ax.axvline(0, color="#444444", linewidth=0.9)
ax.axvline(MIN_PRECISION_GAIN, color="#2b8a3e", linestyle="--", linewidth=1, label="Pre-specified minimum gain (+0.010)")
ax.set_yticks(positions, list(comparison.index), fontsize=9)
ax.set_xlabel("Change in validation precision@10% relative to the 19-feature baseline")
ax.set_title("Feature-group experiments (exploratory; five seeds share one validation set)", fontsize=10.5)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), fontsize=8, frameon=False, ncol=1)
ax.grid(axis="x", alpha=0.25)
fig.tight_layout()
plt.show()
'''

CODE_ABLATION = r'''ablation_rows = []
prespecified_groups = [name for name in GROUP_FEATURES if criteria.loc[name, "meets_statistical_criteria"]]
# Near miss: every criterion met except the seed-stability rule. Added after seeing the Section 7.2 results (post-hoc), so it is a diagnostic only.
stability_only = criteria.drop(columns=["meets_statistical_criteria", "gain_in_at_least_4_of_5_seeds"]).all(axis=1) & ~criteria["gain_in_at_least_4_of_5_seeds"]
near_miss_groups = [name for name in GROUP_FEATURES if bool(stability_only.get(name, False)) and name not in prespecified_groups]
print("Pre-specified ablation groups:", prespecified_groups or "none")
print("Near-miss groups (post-hoc diagnostic only; cannot change any decision):", near_miss_groups or "none")
for name in prespecified_groups + near_miss_groups:
    full_numeric, full_categorical = CONFIGURATIONS[name]
    candidates = GROUP_FEATURES[name]
    for feature in candidates:
        reduced_numeric = [c for c in full_numeric if c != feature]
        reduced_categorical = [c for c in full_categorical if c != feature]
        reduced_name = f"{name.split(':')[0]} without {feature}"
        for seed in FEATURE_SEEDS:
            scores, metrics = run_configuration(reduced_numeric, reduced_categorical, seed)
            experiment_scores[(reduced_name, seed)] = scores
            experiment_records.append({"configuration": reduced_name, "seed": seed, **metrics})
        reduced = pd.DataFrame([r for r in experiment_records if r["configuration"] == reduced_name]).set_index("seed")
        full = experiment_results[experiment_results["configuration"] == name].set_index("seed")
        drop = (full["precision_at_10_percent"] - reduced["precision_at_10_percent"])
        boot = paired_precision_differences(experiment_scores[(reduced_name, SEED)], experiment_scores[(name, SEED)])
        similarity = candidate_quality.loc[feature].get("max_abs_spearman_with_model_feature", np.nan)
        ablation_rows.append({
            "group": name.split(":")[0], "basis": "pre-specified" if name in prespecified_groups else "post-hoc diagnostic",
            "feature_removed": feature,
            "precision_drop_mean": drop.mean(), "precision_drop_sd": drop.std(),
            "drop_ci95_low_seed42": float(np.percentile(boot, 2.5)), "drop_ci95_high_seed42": float(np.percentile(boot, 97.5)),
            "ap_drop_mean": (full["average_precision"] - reduced["average_precision"]).mean(),
            "auc_drop_mean": (full["roc_auc"] - reduced["roc_auc"]).mean(),
            "max_abs_spearman_with_model_feature": similarity,
            "proxy_review_feature": feature in PROXY_REVIEW_FEATURES,
            "retention_recommendation": "retain" if drop.mean() >= ABLATION_RETAIN_DROP else "no meaningful incremental value",
        })
ablation_table = pd.DataFrame(ablation_rows)
if len(ablation_table):
    display(ablation_table.round(4))
print(f"Model fits used in total: {fit_counter['fits']} of {MAX_MODEL_FITS}")
'''

CODE_DECISIONS = r'''def group_of(feature):
    for name, members in GROUP_FEATURES.items():
        if feature in members:
            return name
    raise KeyError(feature)


decision_rows = []
for feature in APPROVED_NUMERIC + APPROVED_CATEGORICAL + ENGINEERED_CANDIDATES:
    name = group_of(feature)
    group_passes = bool(criteria.loc[name, "meets_statistical_criteria"])
    quality_ok = bool(DATA_QUALITY_OK[feature])
    ablation_rec = None
    if len(ablation_table):
        match = ablation_table[(ablation_table["group"] == name.split(":")[0]) & (ablation_table["feature_removed"] == feature)]
        ablation_rec = match["retention_recommendation"].iloc[0] if len(match) else None
    if not quality_ok:
        status = "Rejected: fails the data-quality gate"
    elif not group_passes and name in near_miss_groups:
        status = ("Not adopted: group missed the seed-stability rule (near miss); post-hoc ablation says "
                  + (ablation_rec or "not run"))
    elif not group_passes:
        status = "Not adopted: group did not meet the pre-specified criteria"
    elif ablation_rec != "retain":
        status = "Not adopted: no meaningful incremental value in the ablation"
    elif feature in PROXY_REVIEW_FEATURES:
        status = "Blocked: statistically promising, but proxy/fairness review is pending"
    else:
        status = "EXPERIMENTAL CANDIDATE (exploratory; feature timing unverified)"
    decision_rows.append({"feature": feature, "group": name.split(":")[0], "group_meets_criteria": group_passes,
                          "ablation": ablation_rec or "not run", "proxy_review": feature in PROXY_REVIEW_FEATURES,
                          "confirmed_leakage": False, "timing_verified": False, "decision": status})
feature_decisions = pd.DataFrame(decision_rows).set_index("feature")
display(feature_decisions)
print("Headline model: unchanged (validated 19-feature histogram gradient boosting). Held-out test labels were not used in Sections 6-7.")
print("Any adopted feature is an EXPERIMENTAL CANDIDATE only; replacing the headline model requires explicit approval.")
'''
