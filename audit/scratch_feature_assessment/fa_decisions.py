"""Candidate outcomes recorded from notebook Sections 7.2-7.4 (executed 2026-11-27) for the feature inventory."""

_B = "Tested in group B (numeric): not adopted (group did not meet the pre-specified criteria)"
_C = "Tested in group C (categorical): not adopted (group did not meet the pre-specified criteria)"
_D = "Tested in group D (engineered): not adopted (near miss: missed the seed-stability rule); post-hoc ablation: "

DECISIONS = {
    "hnd_price": _B + "; proxy-review feature, no fairness analysis authorized",
    "uniqsubs": _B,
    "actvsubs": _B,
    "totrev": _B,
    "hnd_webcap": _C + "; its missing level (churn 59.0%) is informative",
    "dualband": _C,
    "refurb_new": _C,
    "asl_flag": _C + "; proxy-review feature, no fairness analysis authorized",
    "eqp_age_to_tenure": _D + "no meaningful incremental value (mean drop 0.003); in option C (Section 7.5) the four engineered features gave +0.0028 (-0.0019 to +0.0079): not adopted",
    "usage_trend_ratio": _D + "retain (mean drop 0.009). Section 7.5 training-only repeated CV (option B, 5x5 folds): mean change in precision@10% +0.0003 (bootstrap 95% interval -0.0044 to +0.0051), indistinguishable from a permuted placebo (-0.0005); validation lead NOT reproduced; not adopted, no experimental candidate",
    "recurring_charge_share": _D + "no meaningful incremental value (mean drop 0.002); in option C (Section 7.5) +0.0028 for all four (-0.0019 to +0.0079): not adopted",
    "revenue_instability": _D + "no meaningful incremental value (mean drop 0.004); in option C (Section 7.5) +0.0028 for all four (-0.0019 to +0.0079): not adopted",
}
ENGINEERED_NOTE = ("Controlled assessment (notebook Sections 6-7.5): 12 candidates tested (4 numeric, 4 categorical, 4 engineered) on the validation split (40 of 70 permitted fits); "
                   "none adopted; the engineered group was a near miss. A follow-up training-only repeated cross-validation (Section 7.5; 100 of 110 permitted fits) did not reproduce the "
                   "gain of `usage_trend_ratio` or of the engineered group. The headline model is unchanged.")
HISTORY = [
    "2026-11-27 (feature assessment): inventory created; 12 approved candidates tested on the validation split (Sections 6-7.4); all not adopted; engineered group a near miss; post-hoc ablation pointed to `usage_trend_ratio`.",
    "2026-11-27 (usage-trend CV): `usage_trend_ratio` (option B), the four engineered features (option C) and a permuted placebo (option N) evaluated by training-only 5x5 repeated stratified CV (Section 7.5). B +0.0003, C +0.0028, N -0.0005 in precision@10% versus the baseline; none met the pre-specified criteria. Candidate statuses above updated; no EXPERIMENTAL CANDIDATE designated.",
]
