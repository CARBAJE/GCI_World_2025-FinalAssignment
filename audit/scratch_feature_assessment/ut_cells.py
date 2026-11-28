"""Code-cell sources for Section 7.5 (usage-trend assessment)."""

UT_FEATURE = r'''ratio = train_fa["usage_trend_ratio"]
avg3, avg6 = train_fa["avg3mou"], train_fa["avg6mou"]
ratio_components = pd.Series({
    "avg3mou missing": 100 * avg3.isna().mean(),
    "avg6mou missing": 100 * avg6.isna().mean(),
    "avg6mou == 0 (zero denominator)": 100 * (avg6 == 0).mean(),
    "avg6mou < 0": 100 * (avg6 < 0).mean(),
    "avg3mou == 0 and avg6mou > 0 (ratio exactly 0)": 100 * ((avg3 == 0) & (avg6 > 0)).mean(),
    "ratio undefined (avg6mou missing or <= 0)": 100 * ratio.isna().mean(),
}, name="percent of training customers")
display(ratio_components.round(3).to_frame())
display(ratio.describe(percentiles=[0.001, 0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99, 0.999]).round(4).to_frame("usage_trend_ratio"))
print("Extreme ratios: " + "; ".join(f"> {t}: {int((ratio > t).sum())} customers ({100 * (ratio > t).mean():.3f}%)" for t in (1.5, 2, 2.5))
      + f"; maximum {ratio.max():.2f}. Nested three- and six-month windows would cap the ratio at 2; the windows are undocumented.")

# Potentially inactive customers: no usage in the last three months, or a ratio that cannot be computed.
potentially_inactive = ((avg3 == 0) | ratio.isna()).to_numpy()
print(f"Potentially inactive or undefined (avg3mou == 0 or ratio undefined): {potentially_inactive.sum():,} customers "
      f"({100 * potentially_inactive.mean():.2f}%), training churn {y_train_array[potentially_inactive].mean():.1%} "
      f"versus {y_train_array[~potentially_inactive].mean():.1%} for the rest.")

defined = ratio.notna().to_numpy()
ratio_auc = roc_auc_score(y_train_array[defined], ratio[defined])
bands = pd.cut(ratio, [-0.001, 0, 0.5, 0.8, 0.95, 1.05, 1.25, 2, 10],
               labels=["0", "(0, 0.5]", "(0.5, 0.8]", "(0.8, 0.95]", "(0.95, 1.05]", "(1.05, 1.25]", "(1.25, 2]", "> 2"])
band_stats = train_fa.assign(band=bands).groupby("band", observed=True)["churn"].agg(["size", "sum"])
band_stats["rate"] = band_stats["sum"] / band_stats["size"]
band_stats["low"], band_stats["high"] = wilson_interval(band_stats["sum"], band_stats["size"])
display(band_stats.drop(columns="sum").round(3))

usage_level = pd.qcut(avg6.where(avg6 > 0), 5, duplicates="drop")
within_rows = []
for level, group in train_fa[defined].groupby(usage_level[defined], observed=True):
    within_rows.append({"avg6mou_quintile": f"{max(level.left, 0):.0f}-{level.right:.0f}", "n": len(group),
                        "ratio_auc_vs_churn": roc_auc_score(group["churn"], group["usage_trend_ratio"])})
within_table = pd.DataFrame(within_rows)
display(within_table.round(3))
similarity = train_fa[FEATURES].corrwith(ratio, method="spearman").sort_values(key=np.abs, ascending=False)
print(f"Univariate ROC AUC of the ratio against churn (training): {ratio_auc:.3f} (0.5 = no association; below 0.5 = lower ratio, more churn).")
print("Largest rank correlations with validated features:", ", ".join(f"{k} {v:+.2f}" for k, v in similarity.head(4).items()))

fig, (ax_hist, ax_band) = plt.subplots(1, 2, figsize=(13, 4.6))
ax_hist.hist(ratio.dropna().clip(upper=2.5), bins=60, color="#477d95")
ax_hist.set_xlabel("usage_trend_ratio = avg3mou / avg6mou (values above 2.5 clipped into the last bin)")
ax_hist.set_ylabel("Training customers")
ax_hist.set_title("Distribution of the ratio (defined values, training)", fontsize=10)
ax_hist.text(0.97, 0.93, f"{int((ratio == 0).sum()):,} customers have a ratio of exactly 0\n(included in the first bin)", transform=ax_hist.transAxes,
             ha="right", va="top", fontsize=8.5)
positions = np.arange(len(band_stats))
ax_band.errorbar(positions, band_stats["rate"] * 100,
                 yerr=[(band_stats["rate"] - band_stats["low"]) * 100, (band_stats["high"] - band_stats["rate"]) * 100],
                 fmt="o-", color="#db8850", capsize=3)
ax_band.axhline(TRAIN_CHURN_RATE * 100, color="#444444", linestyle="--", linewidth=0.9)
ax_band.set_xticks(positions, [f"{label}\nn={int(n):,}" for label, n in zip(band_stats.index, band_stats["size"])], fontsize=7.5)
ax_band.set_xlabel("Ratio band")
ax_band.set_ylabel("Churn rate (%), Wilson 95% interval")
ax_band.set_title(f"Churn by ratio band (training; dashed: average {TRAIN_CHURN_RATE:.1%})", fontsize=10)
ax_band.grid(axis="y", alpha=0.25)
fig.tight_layout()
plt.show()
'''

UT_PROTOCOL = r'''from scipy import stats
from sklearn.model_selection import RepeatedStratifiedKFold

# ---- Pre-specified protocol constants (fixed before any model was fitted in this section) --------------------------
CV_N_SPLITS, CV_N_REPEATS, CV_RANDOM_STATE = 5, 5, 42
CV_MODEL_SEED = SEED                  # same model seed for every fold and option (paired early-stopping split)
PLACEBO_SEED = 42
CV_MAX_FITS = 110
N_BOOTSTRAP_CV, BOOTSTRAP_SEED = 500, 42
MIN_GAIN_CV = 0.010                   # criterion 1
MIN_REPEATS_POSITIVE = 4              # criterion 3 (of 5 repeats)
MIN_FOLD_SHARE_POSITIVE = 0.60        # criterion 4
MAX_RANKING_LOSS_CV = 0.002           # criterion 5
C_OVER_B_MARGIN = 0.005               # Option C is preferred over B only above this additional gain
cv_fit_counter = {"fits": 0}

cv_frame = train_fa.reset_index(drop=True)          # training partition only: no validation or test customers
cv_y = y_train.to_numpy()
splits = list(RepeatedStratifiedKFold(n_splits=CV_N_SPLITS, n_repeats=CV_N_REPEATS, random_state=CV_RANDOM_STATE).split(cv_frame, cv_y))
assert len(splits) == CV_N_SPLITS * CV_N_REPEATS and all(len(test) == len(cv_frame) // CV_N_SPLITS for _, test in splits)
for repeat in range(CV_N_REPEATS):  # every customer is held out exactly once per repeat
    held_out = np.concatenate([splits[repeat * CV_N_SPLITS + k][1] for k in range(CV_N_SPLITS)])
    assert np.array_equal(np.sort(held_out), np.arange(len(cv_frame)))
N_FOLD_TRAIN, N_FOLD_TEST = len(splits[0][0]), len(splits[0][1])

CV_OPTIONS = {
    "A": list(FEATURES),
    "B": list(FEATURES) + ["usage_trend_ratio"],
    "C": list(FEATURES) + list(ENGINEERED_CANDIDATES),
    "N": list(FEATURES) + ["usage_trend_placebo"],
}
OPTION_LABELS = {"A": "A: validated 19 features", "B": "B: + usage_trend_ratio", "C": "C: + four engineered features",
                 "N": "N: + permuted ratio (placebo)"}


def make_placebo(values, train_idx, test_idx, fold_id):
    'Shuffle the ratio values separately among the fold training rows and among the held-out rows. Labels are never accessed.'
    rng = np.random.default_rng([PLACEBO_SEED, fold_id])
    placebo = np.empty(len(values), dtype=float)
    placebo[train_idx] = rng.permutation(values[train_idx])
    placebo[test_idx] = rng.permutation(values[test_idx])
    return placebo


ratio_values = cv_frame["usage_trend_ratio"].to_numpy(dtype=float)
placebo_by_fold = [make_placebo(ratio_values, tr, te, fold_id) for fold_id, (tr, te) in enumerate(splits)]

# Placebo verification (labels are used here only to check, after construction, that the link to churn is destroyed)
check_rows = []
for fold_id, ((tr, te), placebo) in enumerate(zip(splits, placebo_by_fold)):
    for part, idx in (("train", tr), ("held-out", te)):
        same_distribution = np.array_equal(np.sort(placebo[idx]), np.sort(ratio_values[idx]), equal_nan=True)
        same_missing = int(np.isnan(placebo[idx]).sum()) == int(np.isnan(ratio_values[idx]).sum())
        observed = ~np.isnan(placebo[idx])
        check_rows.append({"fold": fold_id, "part": part, "same_distribution": same_distribution, "same_missing_count": same_missing,
                           "auc_vs_churn": roc_auc_score(cv_y[idx][observed], placebo[idx][observed]),
                           "spearman_with_ratio": pd.Series(placebo[idx]).corr(pd.Series(ratio_values[idx]), method="spearman")})
placebo_checks = pd.DataFrame(check_rows)
assert placebo_checks["same_distribution"].all() and placebo_checks["same_missing_count"].all()
assert (placebo_checks["auc_vs_churn"] - 0.5).abs().max() < 0.02 and placebo_checks["spearman_with_ratio"].abs().max() < 0.05
print(f"Folds: {len(splits)} ({CV_N_REPEATS} repeats x {CV_N_SPLITS}); each fold trains on {N_FOLD_TRAIN:,} and scores {N_FOLD_TEST:,} customers; "
      f"every customer is held out once per repeat.")
print("Placebo checks passed for every fold and part: identical value distribution and missing count; "
      f"AUC against churn between {placebo_checks['auc_vs_churn'].min():.3f} and {placebo_checks['auc_vs_churn'].max():.3f} "
      f"(0.5 = no relation); |Spearman| with the original ratio at most {placebo_checks['spearman_with_ratio'].abs().max():.3f}.")
print(f"Planned model fits: {len(CV_OPTIONS) * len(splits)} of {CV_MAX_FITS} permitted.")
'''

UT_RUN = r'''def cv_metrics(y_true, scores):
    capacity = top_capacity_metrics(y_true, scores)
    assert capacity["n_selected"] == N_FOLD_TEST // 10
    return {"precision_at_10_percent": capacity["precision"], "recall_at_10_percent": capacity["recall"],
            "average_precision": average_precision_score(y_true, scores), "roc_auc": roc_auc_score(y_true, scores)}


def run_cv_fold(option, fold_id, train_idx, test_idx):
    cv_fit_counter["fits"] += 1
    assert cv_fit_counter["fits"] <= CV_MAX_FITS, "experimental budget exceeded"
    columns = CV_OPTIONS[option]
    real_columns = [c for c in columns if c != "usage_trend_placebo"]
    x_train, x_test = cv_frame.iloc[train_idx][real_columns].copy(), cv_frame.iloc[test_idx][real_columns].copy()
    if option == "N":
        x_train["usage_trend_placebo"] = placebo_by_fold[fold_id][train_idx]
        x_test["usage_trend_placebo"] = placebo_by_fold[fold_id][test_idx]
    started = time.perf_counter()
    model = build_gradient_boosting(columns, [], CV_MODEL_SEED).fit(x_train[columns], cv_y[train_idx])   # preprocessing fitted inside the fold
    fit_seconds = time.perf_counter() - started
    scores = model.predict_proba(x_test[columns])[:, 1]
    return scores, {**cv_metrics(cv_y[test_idx], scores), "fit_seconds": fit_seconds,
                    "model_inputs": int(model[-1].n_features_in_), "boosting_iterations": int(model[-1].n_iter_)}


oof_scores = {option: np.zeros((CV_N_REPEATS, len(cv_frame))) for option in CV_OPTIONS}
cv_records = []
for fold_id, (train_idx, test_idx) in enumerate(splits):
    repeat = fold_id // CV_N_SPLITS
    for option in CV_OPTIONS:
        scores, metrics = run_cv_fold(option, fold_id, train_idx, test_idx)
        oof_scores[option][repeat, test_idx] = scores
        cv_records.append({"option": option, "fold": fold_id, "repeat": repeat, **metrics})
cv_results = pd.DataFrame(cv_records)
assert cv_fit_counter["fits"] == len(CV_OPTIONS) * len(splits) <= CV_MAX_FITS
print(f"Model fits used in Section 7.5: {cv_fit_counter['fits']} of {CV_MAX_FITS} permitted (no validation or test customers used).")

option_summary = cv_results.groupby("option").agg(
    precision_at_10_mean=("precision_at_10_percent", "mean"), precision_at_10_sd=("precision_at_10_percent", "std"),
    recall_at_10_mean=("recall_at_10_percent", "mean"), average_precision_mean=("average_precision", "mean"),
    roc_auc_mean=("roc_auc", "mean"), fit_seconds_mean=("fit_seconds", "mean"), model_inputs=("model_inputs", "first"),
    boosting_iterations_mean=("boosting_iterations", "mean"))
option_summary.insert(0, "features", [len(CV_OPTIONS[o]) for o in option_summary.index])
option_summary.index = [OPTION_LABELS[o] for o in option_summary.index]
display(option_summary.round(4))
display(cv_results.groupby(["repeat", "option"])["precision_at_10_percent"].mean().unstack().round(4)
        .rename_axis("repeat (mean of 5 folds)"))
'''

UT_UNCERTAINTY = r'''def fold_values(metric):
    return cv_results.pivot(index="fold", columns="option", values=metric)


def pooled_precision(scores, labels, fraction=0.10):
    k = max(1, int(len(labels) * fraction))
    top = np.argpartition(-scores, k - 1)[:k]
    return labels[top].mean()


def corrected_interval(deltas, level=0.95):
    'Nadeau-Bengio corrected resampled t interval: variance factor (1/J + n_test/n_train) instead of 1/J.'
    j = len(deltas)
    se = np.sqrt((1 / j + N_FOLD_TEST / N_FOLD_TRAIN) * np.var(deltas, ddof=1))
    half = stats.t.ppf(0.5 + level / 2, j - 1) * se
    return deltas.mean() - half, deltas.mean() + half


COMPARISONS = [("B", "A"), ("C", "A"), ("N", "A"), ("C", "B"), ("B", "N")]
keep_stratum = ~potentially_inactive  # customers with avg3mou > 0 and a defined ratio (criterion 6)

# Paired customer bootstrap on the pooled out-of-fold predictions (same resample for every option and repeat).
rng = np.random.default_rng(BOOTSTRAP_SEED)
n_customers = len(cv_y)
boot = {(x, y_, scope): np.empty(N_BOOTSTRAP_CV) for x, y_ in COMPARISONS for scope in ("all", "stratum")}
for draw in range(N_BOOTSTRAP_CV):
    idx = rng.integers(0, n_customers, n_customers)
    labels_all = cv_y[idx]
    idx_stratum = idx[keep_stratum[idx]]
    labels_stratum = cv_y[idx_stratum]
    per_option = {scope: {o: np.mean([pooled_precision(oof_scores[o][r][ix], lab) for r in range(CV_N_REPEATS)])
                          for o in CV_OPTIONS}
                  for scope, ix, lab in (("all", idx, labels_all), ("stratum", idx_stratum, labels_stratum))}
    for x, y_ in COMPARISONS:
        for scope in ("all", "stratum"):
            boot[(x, y_, scope)][draw] = per_option[scope][x] - per_option[scope][y_]

point = {scope: {o: np.mean([pooled_precision(oof_scores[o][r][mask], cv_y[mask]) for r in range(CV_N_REPEATS)])
                 for o in CV_OPTIONS}
         for scope, mask in (("all", np.ones(n_customers, bool)), ("stratum", keep_stratum))}

precision_by_fold = fold_values("precision_at_10_percent")
delta_rows = []
for x, y_ in COMPARISONS:
    d = precision_by_fold[x] - precision_by_fold[y_]
    per_repeat = d.groupby(np.arange(len(d)) // CV_N_SPLITS).mean()
    nb_low, nb_high = corrected_interval(d.to_numpy())
    delta_rows.append({
        "comparison": f"{x} - {y_}",
        "mean_delta_precision": d.mean(), "sd_fold_delta": d.std(),
        "pooled_delta": point["all"][x] - point["all"][y_],
        "boot_low": np.percentile(boot[(x, y_, "all")], 2.5), "boot_high": np.percentile(boot[(x, y_, "all")], 97.5),
        "corrected_low": nb_low, "corrected_high": nb_high,
        "repeat_deltas": " ".join(f"{v:+.4f}" for v in per_repeat), "repeats_positive": int((per_repeat > 0).sum()),
        "folds_positive_share": float((d > 0).mean()),
        "delta_recall": (fold_values("recall_at_10_percent")[x] - fold_values("recall_at_10_percent")[y_]).mean(),
        "delta_ap": (fold_values("average_precision")[x] - fold_values("average_precision")[y_]).mean(),
        "delta_auc": (fold_values("roc_auc")[x] - fold_values("roc_auc")[y_]).mean(),
        "stratum_delta": point["stratum"][x] - point["stratum"][y_],
        "stratum_boot_low": np.percentile(boot[(x, y_, "stratum")], 2.5), "stratum_boot_high": np.percentile(boot[(x, y_, "stratum")], 97.5),
    })
cv_deltas = pd.DataFrame(delta_rows).set_index("comparison")
display(cv_deltas.drop(columns=["repeat_deltas"]).round(4))
print("Per-repeat mean change in precision@10% (five repeats):")
print(cv_deltas["repeat_deltas"].to_string())
print(f"Stratum diagnostic: evaluation excludes {int(potentially_inactive.sum()):,} potentially inactive or undefined customers "
      f"({100 * potentially_inactive.mean():.2f}%); the models are still trained on all customers.")

# ---- Pre-specified decision criteria ---------------------------------------------------------------------------------
def criteria_for(name):
    row = cv_deltas.loc[f"{name} - A"]
    quality = bool(DATA_QUALITY_OK["usage_trend_ratio"]) if name == "B" else (
        all(bool(DATA_QUALITY_OK[c]) for c in ENGINEERED_CANDIDATES) if name == "C" else True)
    return {
        "1 mean gain >= 0.010": row["mean_delta_precision"] >= MIN_GAIN_CV,
        "2 bootstrap lower bound > 0": row["boot_low"] > 0,
        "3 positive in >= 4 of 5 repeats": row["repeats_positive"] >= MIN_REPEATS_POSITIVE,
        "4 positive in >= 60% of folds": row["folds_positive_share"] >= MIN_FOLD_SHARE_POSITIVE,
        "5 AP and ROC AUC not lower by > 0.002": min(row["delta_ap"], row["delta_auc"]) >= -MAX_RANKING_LOSS_CV,
        "6 positive after excluding potentially inactive": row["stratum_delta"] > 0,
        "7 quality gate passed, no confirmed leakage": quality,
    }


criteria_table = pd.DataFrame({name: criteria_for(name) for name in ("B", "C", "N")}).T
criteria_table["meets_all"] = criteria_table.all(axis=1)
display(criteria_table)
c_vs_b = cv_deltas.loc["C - B"]
c_preferred = bool(c_vs_b["mean_delta_precision"] >= C_OVER_B_MARGIN and c_vs_b["boot_low"] > 0)
print(f"Option C preferred over B (additional gain >= {C_OVER_B_MARGIN:.3f} and bootstrap interval excludes zero): {c_preferred} "
      f"(C - B = {c_vs_b['mean_delta_precision']:+.4f}; bootstrap interval {c_vs_b['boot_low']:+.4f} to {c_vs_b['boot_high']:+.4f})")
print("Negative control: placebo meets all criteria 1-6 (a false positive would be a warning):",
      bool(criteria_table.loc["N"].drop(["7 quality gate passed, no confirmed leakage", "meets_all"]).all()))
'''

UT_FIGURES = r'''colors = {"A": "#7f7f7f", "B": "#477d95", "C": "#2b8a3e", "N": "#db8850"}
rng_plot = np.random.default_rng(0)

# Figure 1: fold-level precision@10% by option
fig, ax = plt.subplots(figsize=(8.5, 4.4))
for position, option in enumerate(CV_OPTIONS):
    values = precision_by_fold[option].to_numpy() * 100
    ax.scatter(position + rng_plot.uniform(-0.12, 0.12, len(values)), values, s=18, alpha=0.7, color=colors[option])
    ax.errorbar(position, values.mean(), yerr=values.std(ddof=1), fmt="D", color="black", capsize=5, zorder=4)
ax.set_xticks(range(len(CV_OPTIONS)), [OPTION_LABELS[o].replace(": ", ":\n", 1) for o in CV_OPTIONS], fontsize=8.5)
ax.set_ylabel("Precision@10% per fold (%)")
ax.set_title("Out-of-fold precision@10% in 25 training-only folds (diamond: mean +/- SD)", fontsize=10)
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
plt.show()

# Figure 2: paired differences against the baseline, all customers and excluding potentially inactive customers
fig, (ax_fold, ax_ci) = plt.subplots(1, 2, figsize=(13.5, 4.8), gridspec_kw={"width_ratios": [1.1, 1]})
for position, option in enumerate(("B", "C", "N")):
    d = (precision_by_fold[option] - precision_by_fold["A"]).to_numpy()
    ax_fold.scatter(position + rng_plot.uniform(-0.12, 0.12, len(d)), d, s=18, alpha=0.7, color=colors[option])
    row = cv_deltas.loc[f"{option} - A"]
    ax_fold.errorbar(position + 0.28, row["mean_delta_precision"], yerr=[[row["mean_delta_precision"] - row["corrected_low"]],
                     [row["corrected_high"] - row["mean_delta_precision"]]], fmt="D", color="black", capsize=5, label="Mean, corrected 95% interval" if position == 0 else None)
ax_fold.axhline(0, color="#444444", linewidth=0.9)
ax_fold.axhline(MIN_GAIN_CV, color="#2b8a3e", linestyle="--", linewidth=1, label="Pre-specified gain (+0.010)")
ax_fold.set_xticks(range(3), [OPTION_LABELS[o] for o in ("B", "C", "N")], fontsize=8)
ax_fold.set_ylabel("Change in fold precision@10% versus A")
ax_fold.set_title("Paired fold-level differences (25 folds; not independent samples)", fontsize=10)
ax_fold.legend(fontsize=8, loc="upper left")
ax_fold.grid(axis="y", alpha=0.25)
for position, option in enumerate(("B", "C", "N")):
    row = cv_deltas.loc[f"{option} - A"]
    ax_ci.errorbar(row["pooled_delta"], position + 0.12, xerr=[[row["pooled_delta"] - row["boot_low"]], [row["boot_high"] - row["pooled_delta"]]],
                   fmt="o", color=colors[option], capsize=4, label="All customers" if position == 0 else None)
    ax_ci.errorbar(row["stratum_delta"], position - 0.12, xerr=[[row["stratum_delta"] - row["stratum_boot_low"]], [row["stratum_boot_high"] - row["stratum_delta"]]],
                   fmt="s", color=colors[option], mfc="white", capsize=4, label="Excluding potentially inactive" if position == 0 else None)
ax_ci.axvline(0, color="#444444", linewidth=0.9)
ax_ci.axvline(MIN_GAIN_CV, color="#2b8a3e", linestyle="--", linewidth=1)
ax_ci.set_yticks(range(3), [OPTION_LABELS[o] for o in ("B", "C", "N")], fontsize=8)
ax_ci.set_xlabel("Pooled precision@10% change versus A (paired-bootstrap 95% interval)", fontsize=9)
ax_ci.set_xlim(-0.0065, 0.0115)
ax_ci.set_title("Uncertainty and the inactive-customer stratum", fontsize=10)
ax_ci.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2, frameon=False)
ax_ci.grid(axis="x", alpha=0.25)
fig.tight_layout()
plt.show()

# Figure 3: stability across repeats; Figure 4: secondary metrics
fig, (ax_rep, ax_sec) = plt.subplots(1, 2, figsize=(13.5, 4.4))
for option in ("B", "C", "N"):
    d = precision_by_fold[option] - precision_by_fold["A"]
    per_repeat = d.groupby(np.arange(len(d)) // CV_N_SPLITS).mean()
    ax_rep.plot(range(1, CV_N_REPEATS + 1), per_repeat.to_numpy(), "o-", color=colors[option], label=OPTION_LABELS[option])
ax_rep.axhline(0, color="#444444", linewidth=0.9)
ax_rep.axhline(MIN_GAIN_CV, color="#2b8a3e", linestyle="--", linewidth=1)
ax_rep.set_xticks(range(1, CV_N_REPEATS + 1))
ax_rep.set_xlabel("Repeat (each repeat = a different 5-fold partition of the same customers)")
ax_rep.set_ylabel("Mean change in precision@10% versus A")
ax_rep.set_title("Stability across repeats", fontsize=10)
ax_rep.legend(fontsize=8)
ax_rep.grid(alpha=0.25)
metrics_to_plot = [("delta_ap", "Average precision"), ("delta_auc", "ROC AUC"), ("delta_recall", "Recall@10%")]
width = 0.25
for k, option in enumerate(("B", "C", "N")):
    row = cv_deltas.loc[f"{option} - A"]
    ax_sec.bar(np.arange(3) + (k - 1) * width, [row[m] for m, _ in metrics_to_plot], width, color=colors[option], label=OPTION_LABELS[option])
ax_sec.axhline(-MAX_RANKING_LOSS_CV, color="#b00020", linestyle="--", linewidth=1, label="Tolerated loss (-0.002)")
ax_sec.axhline(0, color="#444444", linewidth=0.9)
ax_sec.set_xticks(range(3), [label for _, label in metrics_to_plot])
ax_sec.set_ylabel("Mean paired change versus A")
ax_sec.set_title("Secondary metrics (25-fold means)", fontsize=10)
ax_sec.legend(fontsize=7.5)
ax_sec.grid(axis="y", alpha=0.25)
fig.tight_layout()
plt.show()
'''

UT_DECISION = r'''def interval_text(row):
    return (f"bootstrap {row['boot_low']:+.4f} to {row['boot_high']:+.4f}; corrected {row['corrected_low']:+.4f} to {row['corrected_high']:+.4f}")


decision = {"A": "RETAIN BASELINE"}
reasons = {"A": "Official headline model; no alternative is promoted without explicit approval."}
for name in ("B", "C", "N"):
    if name == "N":
        continue
    row = cv_deltas.loc[f"{name} - A"]
    passed = bool(criteria_table.loc[name, "meets_all"])
    failed = [c for c in criteria_table.columns if c != "meets_all" and not criteria_table.loc[name, c]]
    if name == "B":
        label = "PROMISING EXPERIMENTAL CANDIDATE" if passed else ("REQUIRES INDEPENDENT VALIDATION" if row["mean_delta_precision"] > 0 else "REJECT")
    else:
        b_passed = bool(criteria_table.loc["B", "meets_all"])
        if passed and (c_preferred or not b_passed):
            label = "PROMISING EXPERIMENTAL CANDIDATE"
        elif passed and b_passed:
            label = "REJECT"
        else:
            label = "REQUIRES INDEPENDENT VALIDATION" if row["mean_delta_precision"] > 0 else "REJECT"
    decision[name] = label
    parts = [f"mean change {row['mean_delta_precision']:+.4f}"]
    parts.append("all seven criteria met" if passed else "criteria not met: " + "; ".join(failed))
    if name == "C":
        parts.append(f"C - B {c_vs_b['mean_delta_precision']:+.4f} (preferred over B: {c_preferred})")
    reasons[name] = "; ".join(parts)
decision["N"] = "REFERENCE ONLY (negative control)"
placebo_row = cv_deltas.loc["N - A"]
reasons["N"] = (f"mean change {placebo_row['mean_delta_precision']:+.4f}; passes criteria 1-6: "
                f"{bool(criteria_table.loc['N'].drop(['7 quality gate passed, no confirmed leakage', 'meets_all']).all())}")

rows = []
for option in CV_OPTIONS:
    summary = option_summary.loc[OPTION_LABELS[option]]
    delta = cv_deltas.loc[f"{option} - A"] if option != "A" else None
    rows.append({
        "OPTION": option, "FEATURE SET": OPTION_LABELS[option],
        "PRECISION@10%": f"{summary['precision_at_10_mean']:.4f} (SD {summary['precision_at_10_sd']:.4f})",
        "DELTA VS BASELINE": "n/a" if delta is None else f"{delta['mean_delta_precision']:+.4f}",
        "ROC-AUC": f"{summary['roc_auc_mean']:.4f}", "AVERAGE PRECISION": f"{summary['average_precision_mean']:.4f}",
        "RECALL@10%": f"{summary['recall_at_10_mean']:.4f}",
        "UNCERTAINTY": "n/a" if delta is None else interval_text(delta),
        "STABILITY": "n/a" if delta is None else f"{int(delta['repeats_positive'])}/5 repeats and {delta['folds_positive_share']:.0%} of folds positive",
        "COMPLEXITY": f"{summary['features']} features, {int(summary['model_inputs'])} model inputs, {summary['fit_seconds_mean']:.2f} s per fit",
        "LEAKAGE RISK": {"A": "Unverified feature timing (inherited)", "B": "Unverified timing; zero-usage tail may be inactive lines",
                         "C": "Unverified timing for all added fields", "N": "None (random)"}[option],
        "DECISION": decision[option], "JUSTIFICATION": reasons[option]})
model_decision_table = pd.DataFrame(rows).set_index("OPTION")
pd.set_option("display.max_colwidth", None)
display(model_decision_table.T)
print("Headline model: unchanged (validated 19-feature histogram gradient boosting). No option is promoted; any improved option is an EXPERIMENTAL CANDIDATE.")
print(f"Model fits used in Section 7.5: {cv_fit_counter['fits']} of {CV_MAX_FITS}; validation and held-out test customers were not used.")
'''
