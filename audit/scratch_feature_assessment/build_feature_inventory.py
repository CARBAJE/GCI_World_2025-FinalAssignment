"""Generate audit/feature_inventory.md from the supplied data (aggregates only; training partition for all statistics)."""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "Final Assignment" / "telecom"
OUT = ROOT / "audit" / "feature_inventory.md"
DEFS = ROOT / "audit" / "scratch_phase_b" / "_overview_defs.txt"
SEED = 42
FEATURES = ["months", "eqpdays", "phones", "models", "rev_Mean", "mou_Mean", "totmrc_Mean", "ovrmou_Mean", "ovrrev_Mean", "roam_Mean",
            "change_mou", "change_rev", "drop_blk_Mean", "attempt_Mean", "custcare_Mean", "avg3mou", "avg6mou", "avg3rev", "avg6rev"]
SENSITIVE = ["ethnic", "marital", "kid0_2", "kid3_5", "kid6_10", "kid11_15", "kid16_17", "income", "ownrent", "dwlltype", "dwllsize",
             "HHstatin", "numbcars", "adults", "lor", "forgntvl", "truck", "rv", "infobase", "creditcd", "crclscod", "area", "prizm_social_one"]
SENSITIVE_REASON = {
    "ethnic": "ethnicity roll-up (protected attribute)", "marital": "marital status (protected attribute in many jurisdictions)",
    "income": "estimated income (socioeconomic)", "creditcd": "credit-card indicator (financial)", "crclscod": "credit class code (financial)",
    "area": "geographic area (location; proxy for demographics)", "prizm_social_one": "social-group segment (socioeconomic/demographic)",
    "forgntvl": "foreign-travel indicator (national-origin proxy)", "infobase": "third-party data-match flag (enrichment provenance)",
}
for k in ["kid0_2", "kid3_5", "kid6_10", "kid11_15", "kid16_17"]:
    SENSITIVE_REASON[k] = "children in household (family status)"
for k in ["ownrent", "dwlltype", "dwllsize", "HHstatin", "numbcars", "adults", "lor", "truck", "rv"]:
    SENSITIVE_REASON[k] = "household or lifestyle attribute (socioeconomic proxy)"
PROXY_REVIEW = {"hnd_price": "possible socioeconomic proxy (handset price tier)", "asl_flag": "possible credit/socioeconomic proxy (account spending limit)"}
APPROVED = ["hnd_price", "uniqsubs", "actvsubs", "totrev", "hnd_webcap", "dualband", "refurb_new", "asl_flag"]

# Final candidate decisions are filled in from the executed notebook (Section 7.4).
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fa_decisions import DECISIONS, ENGINEERED_NOTE, HISTORY  # noqa: E402

RELEVANCE = {}


def rel(cols, text):
    for c in cols:
        RELEVANCE[c] = text


rel(["rev_Mean"], "Observed monthly revenue; basis of the value proxy (Sections 9.2, 9.5).")
rel(["totmrc_Mean"], "Plan-driven recurring charge; price/plan level.")
rel(["ovrrev_Mean", "vceovr_Mean", "datovr_Mean"], "Overage billing; possible bill-shock signal.")
rel(["change_rev"], "Revenue change versus recent history (scale undocumented).")
rel(["mou_Mean", "avg3mou", "avg6mou", "avgmou", "totmou", "adjmou"], "Usage level or recent usage trajectory (engagement).")
rel(["ovrmou_Mean"], "Overage minutes; plan fit.")
rel(["change_mou"], "Usage change; documented definition inconsistent with data.")
rel(["avg3rev", "avg6rev", "avgrev"], "Recent or average billed revenue.")
rel(["totrev", "adjrev"], "Cumulative revenue (documented as 'Total revenue'; window not stated).")
rel(["months"], "Customer tenure.")
rel(["eqpdays"], "Equipment age; strongest single signal; actionable via handset upgrade offers (association only).")
rel(["phones", "models"], "Handset turnover (number of handsets / models issued).")
rel(["hnd_price"], "Handset value tier; links to handset-subsidy offers.")
rel(["refurb_new", "dualband", "hnd_webcap"], "Handset type and capability.")
rel(["uniqsubs", "actvsubs"], "Household subscriber structure (multi-line accounts).")
rel(["new_cell", "asl_flag"], "Account status and spending-limit indicators.")
rel(["drop_blk_Mean", "drop_vce_Mean", "blck_vce_Mean", "unan_vce_Mean"], "Network/call-quality experience.")
rel(["custcare_Mean", "ccrndmou_Mean", "cc_mou_Mean"], "Customer-care contact intensity (service issues).")
rel(["roam_Mean"], "Roaming activity.")
rel(["attempt_Mean", "complete_Mean", "plcd_vce_Mean", "recv_vce_Mean", "comp_vce_Mean", "owylis_vce_Mean", "peak_vce_Mean", "opk_vce_Mean",
     "inonemin_Mean", "threeway_Mean", "callwait_Mean", "callfwdv_Mean", "avgqty", "avg3qty", "avg6qty", "totcalls", "adjqty"],
    "Call-volume pattern (engagement/usage).")
rel(["mou_cvce_Mean", "mou_rvce_Mean", "mouowylisv_Mean", "mouiwylisv_Mean", "mou_peav_Mean", "mou_opkv_Mean"], "Minutes by call type (usage mix).")
rel(["plcd_dat_Mean", "comp_dat_Mean", "peak_dat_Mean", "opk_dat_Mean", "drop_dat_Mean", "blck_dat_Mean", "unan_dat_Mean",
     "mou_cdat_Mean", "mou_pead_Mean", "mou_opkd_Mean", "recv_sms_Mean", "iwylis_vce_Mean"], "Data-call or SMS activity, or undocumented field; mostly zero or unexplained.")
rel(["da_Mean"], "Directory-assisted call count (minor usage feature).")
rel(["churn"], "Target: churn 31-60 days after the observation date.")
rel(["Customer_ID"], "Join key only; not a predictor.")


def parse_definitions():
    lines = [l.rstrip("\n") for l in DEFS.read_text(encoding="utf-8").split("\n")]
    start = lines.index("Explanation of the Content") + 1
    pairs = {}
    body = [l for l in lines[start:] if l.strip()]
    for name, text in zip(body[0::2], body[1::2]):
        pairs[name.strip()] = text.strip()
    return pairs


definitions = parse_definitions()
alias = {c: c for c in definitions}

record = pd.read_csv(DATA / "Record.csv")
client = pd.read_csv(DATA / "Client.csv")
df = record.merge(client, on="Customer_ID", validate="one_to_one")
df.loc[df["eqpdays"].lt(0), "eqpdays"] = np.nan
train, hold = train_test_split(df, test_size=0.40, stratify=df["churn"], random_state=SEED)
y = train["churn"].to_numpy()
prevalence = y.mean()
record_cols, client_cols = set(record.columns), set(client.columns)

predictors = [c for c in df.columns if c not in ("churn", "Customer_ID")]
numeric = [c for c in predictors if pd.api.types.is_numeric_dtype(train[c])]
nonconst_numeric = [c for c in numeric if train[c].nunique() > 1]
rho = train[nonconst_numeric].corr(method="spearman").abs()


def groups_at(threshold):
    parent = {c: c for c in nonconst_numeric}

    def root(c):
        while parent[c] != c:
            parent[c] = parent[parent[c]]
            c = parent[c]
        return c

    for i, a in enumerate(nonconst_numeric):
        for b in nonconst_numeric[i + 1:]:
            if rho.loc[a, b] >= threshold:
                parent[root(a)] = root(b)
    out = {}
    for c in nonconst_numeric:
        out.setdefault(root(c), []).append(c)
    return {c: members for members in out.values() if len(members) > 1 for c in members}


group_of = groups_at(0.90)
group_ids = {}
for c, members in group_of.items():
    group_ids.setdefault(tuple(sorted(members)), len(group_ids) + 1)

n_pos, n_neg = int(y.sum()), int(len(y) - y.sum())
null_se = float(np.sqrt((n_pos + n_neg + 1) / (12 * n_pos * n_neg)))

rows = []
for column in ["Customer_ID", "churn"] + predictors:
    s = train[column]
    table = "Record" if column in record_cols and column not in client_cols else ("Client" if column in client_cols and column not in record_cols else "Both (join key)")
    if column == "churn":
        table = "Record"
    is_num = pd.api.types.is_numeric_dtype(s)
    miss = 100 * s.isna().mean()
    definition = definitions.get(column, "")
    if column in ("Customer_ID",) or definition == "NaN" or not definition:
        definition = "No definition provided (documented as 'NaN')" if column in definitions else "Not documented"
    if column == "churn":
        definition = "Instance of churn between 31-60 days after observation date (target)"
    row = {"column": column, "table": table, "type": "numeric" if is_num else "categorical", "definition": definition,
           "missing": f"{miss:.2f}%", "distinct": int(s.nunique())}
    if is_num and column not in ("Customer_ID", "churn"):
        v = s.dropna()
        zero = 100 * (v == 0).mean()
        neg = int((v < 0).sum())
        if v.nunique() <= 1:
            dist = "constant"
        else:
            q = v.quantile([0.01, 0.5, 0.99])
            tail = "heavy right tail" if v.max() > 5 * max(q[0.99], 1e-9) and q[0.99] > 0 else ("skewed" if abs(v.skew()) > 2 else "moderate")
            dist = f"zeros {zero:.0f}%; p1 {q[0.01]:.3g}, median {q[0.5]:.3g}, p99 {q[0.99]:.3g}, max {v.max():.3g}; {tail}" + (f"; negatives {neg}" if neg else "")
    elif column in ("Customer_ID", "churn"):
        dist = "unique identifier (100,000 rows)" if column == "Customer_ID" else f"binary; training prevalence {prevalence:.2%}"
    else:
        vc = s.fillna("Missing").astype(str).value_counts(normalize=True)
        dist = f"{len(vc)} levels; largest {100 * vc.iloc[0]:.0f}%; smallest {100 * vc.iloc[-1]:.2f}%"
    row["distribution"] = dist

    # redundancy (label-free)
    if column in ("Customer_ID", "churn"):
        row["redundancy"] = "n/a"
    elif column in group_of:
        partners = rho.loc[column, [m for m in group_of[column] if m != column]].sort_values(ascending=False).head(3)
        row["redundancy"] = "; ".join(f"{p} ({r:.2f})" for p, r in partners.items())
    else:
        row["redundancy"] = "none >= 0.90" if is_num and column in nonconst_numeric else ("n/a" if not is_num else "constant")

    # outcome signal: never computed for sensitive/proxy columns
    if column in SENSITIVE:
        row["signal"] = "not analyzed (sensitive/proxy)"
    elif column in ("Customer_ID", "churn"):
        row["signal"] = "n/a"
    elif is_num:
        obs = s.notna().to_numpy()
        if s[obs].nunique() > 1:
            auc = roc_auc_score(y[obs], s[obs])
            row["signal"] = f"AUC {auc:.3f}" + (" (within null band)" if abs(auc - 0.5) < 1.96 * null_se else "")
        else:
            row["signal"] = "constant"
    else:
        lev = s.fillna("Missing").astype(str)
        agg = train.groupby(lev)["churn"].agg(["mean", "count"])
        agg = agg[agg["count"] >= 500]
        row["signal"] = (f"churn by level {100 * agg['mean'].min():.0f}%-{100 * agg['mean'].max():.0f}% (levels with n>=500)" if len(agg) > 1 else "single dominant level")
    row["model_status"] = "In validated model" if column in FEATURES else ("Target" if column == "churn" else ("Identifier" if column == "Customer_ID" else "Not in model"))
    if column in SENSITIVE:
        cand = "Excluded (sensitive/proxy)"
    elif column in DECISIONS:
        cand = DECISIONS[column]
    elif column in ("Customer_ID", "churn"):
        cand = "n/a"
    elif column in FEATURES:
        cand = "Baseline feature"
    else:
        cand = "Not an approved candidate; not tested"
    row["candidate_status"] = cand
    row["privacy"] = (f"SENSITIVE/PROXY: {SENSITIVE_REASON[column]}" if column in SENSITIVE
                      else (f"PROXY REVIEW: {PROXY_REVIEW[column]}" if column in PROXY_REVIEW else
                            ("Personal-data identifier; pseudonymous key" if column == "Customer_ID" else ("Customer-level outcome label" if column == "churn" else "Customer-level behavioral data; no sensitive attribute identified"))))
    if column == "churn":
        row["timing"] = "Outcome: 31-60 days after the (undocumented) observation date"
    elif column == "Customer_ID":
        row["timing"] = "n/a"
    elif column in ("avg3mou", "avg3rev", "avg3qty", "avg6mou", "avg6rev", "avg6qty", "change_mou", "change_rev"):
        row["timing"] = "Unverified: wording refers to previous 3/6 months; end date versus observation date unknown"
    elif column in ("totcalls", "totmou", "totrev", "adjrev", "adjmou", "adjqty", "avgrev", "avgmou", "avgqty"):
        row["timing"] = "Unverified: 'life of the customer' totals; cut-off date unknown (could include the churn window)"
    elif column.endswith("_Mean"):
        row["timing"] = "Unverified: mean over an undocumented window"
    else:
        row["timing"] = "Unverified: snapshot date unknown"
    # recommendation
    if column == "Customer_ID":
        rec = "Do not use as a feature (join key)."
    elif column == "churn":
        rec = "Target; do not use as a feature."
    elif column in SENSITIVE:
        rec = "Keep excluded; revisit only with a documented purpose, consent basis, and fairness audit."
    elif column in DECISIONS and column in APPROVED + ["eqp_age_to_tenure"]:
        rec = DECISIONS[column]
    elif column in FEATURES:
        if column in group_of:
            rec = "Keep in the validated set (do not remove on correlation alone); interpret importance with care (redundancy)."
        else:
            rec = "Keep in the validated set."
    elif column in group_of:
        rec = "Do not add: near-duplicate of other columns; no evidence of added value."
    elif row["signal"] in ("constant",) or (is_num and v.nunique() > 1 and zero >= 85):
        rec = "Do not add: near-constant or mostly zero; low information."
    else:
        rec = "Defer: not an approved candidate; test only with a new pre-specified plan."
    row["recommendation"] = rec
    row["relevance"] = RELEVANCE.get(column, "Not categorized" if column not in SENSITIVE else SENSITIVE_REASON[column])
    rows.append(row)

inv = pd.DataFrame(rows)


def esc(x):
    return str(x).replace("|", "\\|").replace("\n", " ")


header = [
    "# Feature inventory", "",
    "**Generated:** 2026-11-27 by `audit/scratch_feature_assessment/build_feature_inventory.py` from `Final Assignment/telecom/Client.csv` and `Record.csv`.",
    "**Scope of statistics:** aggregates only, computed on the training partition (stratified 60/20/20 split, seed 42; 60,000 customers; negative `eqpdays` set to missing as in the notebook). "
    "No customer-level record appears in this file. Validation and test labels were not used. No outcome statistic was computed for the 23 sensitive/proxy columns.",
    "**Definitions:** the official column definitions come from *Company A Dataset Overview* (`Final Assignment/ENG_Company _A_ Dataset Overview.docx`). "
    "The .docx could not be opened by the script in this session (operating-system `PermissionError`; not retried), so the definitions were taken from the complete read of that document earlier in this session "
    "(text preserved in the session log and `audit/scratch_phase_b/_overview_defs.txt`). Re-verify against the document if it becomes readable. Three columns are documented only as 'NaN' (`recv_sms_Mean`, `iwylis_vce_Mean`, `Customer_ID`).",
    "**Temporal uncertainty:** the Overview gives no observation date, aggregation windows, or feature timestamps, so the availability of every predictor before the 31-60-day churn window is *unverified*. No leakage is confirmed.",
    "**Legend.** *Signal*: univariate ROC AUC of the raw column against churn on training customers with a value (0.5 = no association; approximate no-association band +/-" + f"{1.96 * null_se:.3f}" + "); for categorical columns, the range of churn across levels with n>=500. "
    "*Redundancy*: other numeric columns with |Spearman rho| >= 0.90 (label-free, training). *Model status*: membership in the validated 19-feature model. *Candidate status*: outcome of the controlled assessment (notebook Sections 6-7.4).",
    "",
]
summary = [
    "## Summary", "",
    f"- Columns: {len(df.columns)} in the joined table = {len(predictors)} predictor columns + `churn` + `Customer_ID`.",
    f"- Numeric predictors: {len(numeric)}; categorical predictors: {len(predictors) - len(numeric)}.",
    f"- In the validated model: {len(FEATURES)}. Sensitive/proxy (excluded, not analyzed): {len(SENSITIVE)}. Approved candidates tested: 12 (see Sections 7.2-7.4). Remaining untested non-sensitive columns: {len(predictors) - len(FEATURES) - len(SENSITIVE) - len(APPROVED) + 0}.",
    f"- Numeric predictor pairs with |Spearman rho| >= 0.90 (all numeric predictors, label-free): {sum(len([1 for b in nonconst_numeric[i+1:] if rho.loc[a, b] >= 0.90]) for i, a in enumerate(nonconst_numeric))}.",
    f"- {ENGINEERED_NOTE}", "",
    "## Inventory", "",
]
cols = ["column", "table", "type", "definition", "missing", "distinct", "distribution", "redundancy", "signal", "relevance", "model_status",
        "candidate_status", "privacy", "timing", "recommendation"]
titles = ["Column", "Table", "Type", "Official definition", "Missing", "Distinct", "Distribution (train)", "Redundancy (abs rho >= 0.90)", "Signal (train)",
          "Business relevance", "Model status", "Candidate status", "Privacy", "Temporal status", "Recommendation"]
lines = ["| " + " | ".join(titles) + " |", "|" + "|".join("---" for _ in titles) + "|"]
for _, r in inv.iterrows():
    lines.append("| " + " | ".join(esc(r[c]) for c in cols) + " |")
engineered = [
    "", "## Engineered candidates (not source columns)", "",
    "| Feature | Definition | Status |", "|---|---|---|",
]
for name, definition in [("eqp_age_to_tenure", "`eqpdays / (30.4 x months)`"), ("usage_trend_ratio", "`avg3mou / avg6mou` where `avg6mou > 0`"),
                         ("recurring_charge_share", "`totmrc_Mean / rev_Mean` where `rev_Mean > 0`"),
                         ("revenue_instability", "`abs(avg3rev - avg6rev) / avg6rev` where `avg6rev > 0`")]:
    engineered.append(f"| `{name}` | {definition} | {esc(DECISIONS.get(name, 'not recorded'))} |")
history = ["", "## Update history", ""] + [f"- {h}" for h in HISTORY]
OUT.write_text("\n".join(header + summary + lines + engineered + history) + "\n", encoding="utf-8")
print("wrote", OUT, len(inv), "rows")
