# %% [markdown]
# # Company A: prioritizing customer retention
#
# Business question: can a retention team with capacity to contact 10% of
# customers identify more potential churners than a random outreach campaign?
# The supplied documentation defines churn as leaving 31-60 days after the
# observation date. Model scores are for prioritization, not proof that an
# intervention will prevent churn.
#
# Run from any directory: `python "Final Assignment\retention_analysis.py"`.
# Requires pandas, numpy, matplotlib, scikit-learn and joblib. Place the supplied
# telecom folder next to this file. Outputs are saved in retention_analysis_outputs.
# Rename this file to your Omnicampus account name before submission.

# %%
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, average_precision_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "retention_analysis_outputs"
SEED = 42
CAPACITY = 0.10
FEATURES = [
    "months", "eqpdays", "phones", "models", "rev_Mean", "mou_Mean",
    "totmrc_Mean", "ovrmou_Mean", "ovrrev_Mean", "roam_Mean",
    "change_mou", "change_rev", "drop_blk_Mean", "attempt_Mean",
    "custcare_Mean", "avg3mou", "avg6mou", "avg3rev", "avg6rev",
]


def top_capacity_metrics(y, scores, fraction=CAPACITY):
    """Measure results for an exactly fixed outreach budget."""
    y = np.asarray(y)
    scores = np.asarray(scores)
    n = max(1, int(len(y) * fraction))
    selected = np.argsort(-scores, kind="stable")[:n]
    return {
        "n": n,
        "precision": float(y[selected].mean()),
        "recall": float(y[selected].sum() / y.sum()),
        "indices": selected,
    }


def main():
    OUTPUT.mkdir(exist_ok=True)
    lines = []

    def report(message=""):
        print(message)
        lines.append(str(message))

    # %% [markdown]
    # ## Data quality and leakage checks
    #
    # Validate that the join is one-to-one and complete. Customer_ID is used
    # solely for the join; demographic variables are excluded from the model.
    # Availability of each feature before the observation date must be verified
    # with Company A: the dataset does not provide timestamps for this audit.

    # %%
    client = pd.read_csv(ROOT / "telecom" / "Client.csv")
    record = pd.read_csv(ROOT / "telecom" / "Record.csv")
    for name, table in [("Client", client), ("Record", record)]:
        if table["Customer_ID"].isna().any() or table["Customer_ID"].duplicated().any():
            raise ValueError(f"{name} has missing or duplicate Customer_ID values")
    df = record.merge(client, on="Customer_ID", how="outer", validate="one_to_one", indicator=True)
    if not df["_merge"].eq("both").all():
        raise ValueError(f"Unmatched customer IDs: {df['_merge'].value_counts().to_dict()}")
    df = df.drop(columns="_merge")
    if df["churn"].isna().any() or set(df["churn"].unique()) != {0, 1}:
        raise ValueError("Expected complete binary churn labels coded 0 and 1")
    for col in FEATURES:
        df[col] = pd.to_numeric(df[col], errors="raise")

    invalid_age = int(df["eqpdays"].lt(0).sum())
    df.loc[df["eqpdays"].lt(0), "eqpdays"] = np.nan
    report("COMPANY A RETENTION ANALYSIS")
    report(f"Client rows: {len(client):,}; record rows: {len(record):,}; matched rows: {len(df):,}")
    report(f"Churners: {int(df.churn.sum()):,} of {len(df):,} ({df.churn.mean():.2%})")
    report(f"Negative equipment ages converted to missing: {invalid_age:,}")
    report("Highest missing rates among model features:")
    report(df[FEATURES].isna().mean().sort_values(ascending=False).head(6).to_string())

    # The training split alone supports exploration and model development.
    # Stratification preserves the unusually high class balance in this dataset.
    train, holdout = train_test_split(df, test_size=0.4, stratify=df.churn, random_state=SEED)
    validation, test = train_test_split(holdout, test_size=0.5, stratify=holdout.churn, random_state=SEED)
    report(f"\nSplit: train {len(train):,}, validation {len(validation):,}, test {len(test):,}")

    # %% [markdown]
    # ## Exploratory analysis
    #
    # Equipment-age quartiles are associations, not causal effects. Edges are
    # calculated only from training data; missing/invalid ages are excluded.
    # The dataset's near-50% churn rate may not reflect the live customer base.

    # %%
    age_group = pd.qcut(train["eqpdays"], 4, duplicates="drop")
    age_summary = train.groupby(age_group, observed=True)["churn"].agg(["mean", "count"])
    report("\nTraining-set equipment-age quartiles (days):")
    report(age_summary.to_string())
    report(f"Training mean equipment age: stayed {train.loc[train.churn == 0, 'eqpdays'].mean():.1f} days; "
           f"churned {train.loc[train.churn == 1, 'eqpdays'].mean():.1f} days")

    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    churn_counts = df["churn"].value_counts().sort_index()
    axes[0].bar(["Stayed", "Churned"], churn_counts.values, color=["#477d95", "#db8850"])
    axes[0].set_title("Observed sample outcomes")
    axes[0].set_ylabel("Customers")
    axes[1].bar(range(1, len(age_summary) + 1), age_summary["mean"] * 100, color="#477d95")
    axes[1].set_xticks(range(1, len(age_summary) + 1), [f"Q{i}" for i in range(1, len(age_summary) + 1)])
    axes[1].set_title("Churn by equipment age: training data")
    axes[1].set_xlabel("Equipment age quartile (youngest to oldest)")
    axes[1].set_ylabel("Churn rate (%)")
    axes[1].set_ylim(0, 100)
    fig.tight_layout()
    fig.savefig(OUTPUT / "01_churn_and_equipment_age.png", dpi=180)
    plt.close(fig)

    # %% [markdown]
    # ## Model selection
    #
    # Train preprocessing only on the training split, compare logistic
    # regression with gradient-boosted trees on validation precision among the
    # top 10%, and refit the winner on train + validation. A majority-class
    # classifier and the expected precision of random selection are baselines.
    # The test set is touched only for final evaluation.

    # %%
    candidates = {
        "Logistic regression": make_pipeline(
            SimpleImputer(strategy="median", add_indicator=True),
            StandardScaler(), LogisticRegression(max_iter=1000, random_state=SEED),
        ),
        "Histogram gradient boosting": make_pipeline(
            SimpleImputer(strategy="median", add_indicator=True),
            HistGradientBoostingClassifier(max_iter=200, max_leaf_nodes=15, l2_regularization=1.0,
                                          random_state=SEED),
        ),
    }
    X_train, y_train = train[FEATURES], train["churn"]
    X_val, y_val = validation[FEATURES], validation["churn"]
    report("\nValidation results (choice based only on precision at top 10%):")
    validation_results = {}
    for name, model in candidates.items():
        model.fit(X_train, y_train)
        scores = model.predict_proba(X_val)[:, 1]
        top = top_capacity_metrics(y_val, scores)
        validation_results[name] = (top["precision"], roc_auc_score(y_val, scores))
        report(f"{name}: precision@10%={top['precision']:.3f}; "
               f"ROC AUC={validation_results[name][1]:.3f}; "
               f"average precision={average_precision_score(y_val, scores):.3f}")

    chosen_name = max(validation_results, key=lambda n: validation_results[n])
    model = clone(candidates[chosen_name])
    development = pd.concat([train, validation])
    model.fit(development[FEATURES], development["churn"])
    baseline = DummyClassifier(strategy="most_frequent").fit(development[FEATURES], development["churn"])

    # %% [markdown]
    # ## Final held-out test
    #
    # Precision@10% is the share of selected customers who churned in the
    # sample; recall@10% is the share of all observed churners selected. The
    # random reference is the test-set churn rate, not a second fitted model.
    # Scores are not assumed calibrated in a live population.

    # %%
    X_test, y_test = test[FEATURES], test["churn"]
    scores = model.predict_proba(X_test)[:, 1]
    selected = top_capacity_metrics(y_test, scores)
    test_rate = float(y_test.mean())
    selected_customers = test.iloc[selected["indices"]]
    churner_revenue = selected_customers.loc[selected_customers["churn"] == 1, "rev_Mean"]
    revenue_for_scenario = float(churner_revenue.clip(lower=0).mean())
    if not np.isfinite(revenue_for_scenario):
        raise ValueError("Cannot estimate scenario revenue from selected customers")
    report(f"\nSELECTED MODEL: {chosen_name}")
    report(f"Test ROC AUC: {roc_auc_score(y_test, scores):.3f}")
    report(f"Test average precision: {average_precision_score(y_test, scores):.3f}")
    report(f"Test accuracy at 0.5: {accuracy_score(y_test, model.predict(X_test)):.3f}")
    report(f"Majority-class baseline accuracy: {accuracy_score(y_test, baseline.predict(X_test)):.3f}")
    report(f"Test precision@10%: {selected['precision']:.3f} "
           f"({int(y_test.iloc[selected['indices']].sum()):,}/{selected['n']:,})")
    report(f"Test recall@10%: {selected['recall']:.3f}")
    report(f"Random-selection expected precision: {test_rate:.3f}")
    report(f"Precision lift vs random: {selected['precision'] / test_rate:.2f}x")
    report(f"Mean monthly revenue of selected test churners, negative values clipped to zero: "
           f"{revenue_for_scenario:.2f} billing units ({churner_revenue.notna().sum():,} observed)")

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(["Random expectation", "Model top 10%"],
           [test_rate * 100, selected["precision"] * 100], color=["#9ba7ae", "#477d95"])
    ax.set_ylabel("Observed churn rate (%)")
    ax.set_title("Held-out test: churners reached per contact")
    ax.set_ylim(0, 100)
    fig.tight_layout()
    fig.savefig(OUTPUT / "02_test_targeting_precision.png", dpi=180)
    plt.close(fig)

    # %% [markdown]
    # ## Illustrative business case and next steps
    #
    # These are explicit assumptions, not estimated treatment effects. Assume
    # a hypothetical 100,000-customer eligible population with the same churn
    # and revenue distribution as the test set. Of the 10,000 contacted, an
    # assumed proportion of the would-be churners are actually saved. Each
    # saved customer yields six months of contribution margin, using the
    # selected churners' mean monthly revenue as a proxy and assuming saved
    # churners have the same average revenue. Outreach costs apply to every
    # contact; offer costs must be added. This is not a forecast and does not
    # establish financial benefit vs random.

    # %%
    population = 100_000
    contacts = int(population * CAPACITY)
    contribution_margin = 0.30
    retained_months = 6
    cost_per_contact = 2.0
    value_per_save = revenue_for_scenario * contribution_margin * retained_months
    report("\nILLUSTRATIVE SCENARIO (billing units; not a forecast)")
    report(f"Assumptions: {population:,} eligible customers; {contacts:,} contacts; "
           f"{contribution_margin:.0%} contribution margin; {retained_months} retained months; "
           f"{cost_per_contact:.2f} cost per contact; no offer cost.")
    report("Assumed fraction of would-be churners prevented | saves | net contribution")
    for effectiveness in [0.02, 0.05, 0.10]:
        saves = contacts * selected["precision"] * effectiveness
        net = saves * value_per_save - contacts * cost_per_contact
        report(f"{effectiveness:.0%} | {saves:,.0f} | {net:,.0f}")
    expected_gross_at_full_effectiveness = contacts * selected["precision"] * value_per_save
    if expected_gross_at_full_effectiveness > 0:
        breakeven = contacts * cost_per_contact / expected_gross_at_full_effectiveness
        report(f"Break-even prevented fraction of selected would-be churners: {breakeven:.2%}")
    else:
        report("Break-even cannot be reached with zero estimated value from saved churners.")
    report("\nLIMITATIONS AND PILOT")
    report("- Near-balanced labels may reflect sampling; population prevalence, geography, "
           "currency, and observation dates are not documented.")
    report("- Confirm every predictor was available at scoring time and that 31-60-day outcomes "
           "are measured after all feature windows; validate on a later cohort.")
    report("- Model risk is not treatment responsiveness. Randomize comparable high-risk customers "
           "to outreach or no outreach, then measure incremental churn reduction and net margin.")
    report("- Define eligibility, consent, contact capacity, offer costs, fairness checks, "
           "monitoring, and stopping rules before deployment.")
    report("- Quartile patterns are descriptive and do not establish that equipment upgrades cause retention.")
    report("- Scenario assumes identical population mix, revenue and treatment effect; "
           "it excludes offer costs and does not compare the financial return of random outreach.")
    report("- Sources: supplied Company A dataset overview and README; "
           "scikit-learn model and metric documentation: https://scikit-learn.org/stable/")
    report("- Predictors exclude Customer_ID and personal demographic fields; "
           "that alone does not establish fairness.")

    # A model is saved for reproducibility. Only load joblib files from trusted
    # sources. Input must use FEATURES in this order; convert negative eqpdays to
    # missing before predict_proba, just as above.
    artifact = {"model": model, "features": FEATURES, "negative_eqpdays_as_missing": True}
    joblib.dump(artifact, OUTPUT / "retention_model.joblib")
    restored = joblib.load(OUTPUT / "retention_model.joblib")
    if not np.allclose(restored["model"].predict_proba(X_test)[:, 1], scores):
        raise RuntimeError("Saved model does not reproduce test predictions")
    (OUTPUT / "analysis_summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nOutputs saved to {OUTPUT}")


if __name__ == "__main__":
    main()
