"""Result-dependent markdown for Section 7.5 (numbers taken from the executed notebook outputs)."""

R = {}
EXTRA = {}

R["feature_result"] = """**Observed result.** The ratio is defined for 96.45% of training customers: `avg6mou` is missing for 2.87% and zero for 0.68% (zero denominators), so 3.55% are undefined, while `avg3mou` is never missing. 604 customers (1.01%) have a zero numerator and a ratio of exactly 0. Defined values are centered near 1 (median 1.013; 5th to 95th percentile 0.48 to 1.44); the 99.9th percentile is 2.0 and the maximum is 3.0. Only 29 customers (0.048%) exceed 2, which strictly nested three- and six-month windows would not allow, so the windows are probably not simple nested averages; they are undocumented and this is not interpreted further. Churn falls as the ratio rises from 0: 75.5% at exactly 0 (interval 71.9–78.8%), 61.7% for (0, 0.5], 53.6% for (0.5, 0.8], and 47–48% between 0.8 and 1.25, then 50.0% for (1.25, 2]; the band above 2 (n = 29) is too small to interpret. The univariate AUC is 0.477 and stays between 0.461 and 0.485 within each quintile of `avg6mou`, so the ratio is not merely a proxy for usage level. Its rank correlations with validated features are at most 0.31 (`ovrmou_Mean`, `ovrrev_Mean`), 0.27 with `avg3mou`, and 0.05 with `avg6mou`, so it is not a near-duplicate. The 2,734 potentially inactive or undefined customers (4.56%) churn at 53.4% versus 49.4% for the rest; within that group the exact-zero customers are the high-churn part (75.5%), while undefined ratios churn at about the average (47.1%).

**Interpretation.** The feature is computable, well behaved apart from the spike at zero, and passes the data-quality gate. The association with churn is real but concentrated in a small low-ratio tail: about 5% of customers (ratio ≤ 0.5) churn at roughly 64%. Whether it adds anything beyond `avg3mou`, `avg6mou`, `mou_Mean` and `change_mou`, which the model already contains, is what the experiment tests.

**Temporal validity: UNVERIFIED TIMING.** No leakage is confirmed, but the end dates of the three- and six-month windows relative to the observation date are not documented. The zero-usage customers in particular may include lines that were already inactive at scoring time, in which case the signal would not be available to a retention team. The baseline features `avg3mou` and `change_mou` carry the same risk."""

R["results"] = """The 100 model fits (4 options × 25 folds) completed without failure, within the 110-fit limit, and used only training customers. Out-of-fold means over the 25 folds:

| Option | Precision@10% (SD over folds) | Average precision | ROC AUC | Recall@10% | Features / model inputs | Mean boosting iterations |
|---|---|---|---|---|---|---|
| A: validated 19 features | 0.7512 (0.0108) | 0.6529 | 0.6661 | 0.1516 | 19 / 32 | 128 |
| B: + `usage_trend_ratio` | 0.7515 (0.0124) | 0.6535 | 0.6665 | 0.1516 | 20 / 34 | 127 |
| C: + four engineered features | 0.7540 (0.0116) | 0.6546 | 0.6675 | 0.1521 | 23 / 40 | 121 |
| N: + permuted ratio (placebo) | 0.7507 (0.0104) | 0.6519 | 0.6653 | 0.1515 | 20 / 34 | 114 |

The differences between options (at most about 0.003) are small compared with the fold-to-fold standard deviation of about 0.011. Fit time was about 1.7–1.9 s per model in this run; timings depend on machine load and are not comparable with Section 7.2. The baseline's out-of-fold precision@10% (0.751) is lower than its validation value (0.765) because each fold trains on 48,000 rather than 60,000 customers and the evaluation customers differ; the two numbers do not measure the same thing."""

R["unc_result"] = """**Paired change in precision@10% versus A.**

| Comparison | Mean change | Bootstrap 95% interval | Corrected 95% interval | Per-repeat means (five repeats) | Repeats / folds positive |
|---|---|---|---|---|---|
| B − A | +0.0003 | −0.0044 to +0.0051 | −0.0081 to +0.0087 | +0.0010, +0.0057, +0.0010, −0.0045, −0.0017 | 3 of 5 / 56% |
| C − A | +0.0028 | −0.0019 to +0.0079 | −0.0066 to +0.0123 | +0.0097, +0.0037, −0.0007, −0.0007, +0.0022 | 3 of 5 / 64% |
| N − A (placebo) | −0.0005 | −0.0030 to +0.0027 | −0.0082 to +0.0072 | +0.0057, +0.0020, −0.0050, +0.0033, −0.0085 | 3 of 5 / 52% |
| C − B | +0.0025 | −0.0013 to +0.0058 | −0.0070 to +0.0120 | +0.0087, −0.0020, −0.0017, +0.0038, +0.0038 | 3 of 5 / 68% |

Mean changes in the secondary metrics (B / C / placebo): average precision +0.0006 / +0.0017 / −0.0010, ROC AUC +0.0004 / +0.0014 / −0.0009, recall@10% +0.0001 / +0.0006 / −0.0001. Excluding the 2,734 potentially inactive or undefined customers from evaluation, the pooled change is +0.0010 for B (−0.0047 to +0.0060), +0.0002 for C and +0.0003 for the placebo.

**Criteria.** B meets criteria 5, 6 and 7 and fails 1–4 (gain below 0.010; bootstrap lower bound below zero; positive in only 3 of 5 repeats; positive in 56% of folds). C meets 4–7 and fails 1–3. The placebo also fails 1–4. Criteria 5 and 6 are weak tests (they ask only that metrics not fall and that a point estimate be positive), and the placebo passes them as well, so they carry little information on their own. C is **not preferred** over B: its additional gain is +0.0025, below 0.005, with an interval that includes zero.

**What the intervals say.** Under their stated assumptions, both intervals for B have upper bounds (+0.0051 bootstrap, +0.0087 corrected) below the +0.010 that the criteria require, so these data are not compatible with a gain of the pre-specified size for B. For C the bootstrap interval (upper bound +0.0079) also excludes +0.010, but the more conservative corrected interval (upper bound +0.0123) does not."""

R["vis_result"] = """**Figure 1: fold-level precision@10% by option.** *Compared:* the 25 out-of-fold precision values of each option. *Observed:* the four distributions overlap almost completely (means 75.1% to 75.4%, SD about 1.1 percentage points). *Meaningful?* No difference stands out from fold-to-fold variation. *Limitations:* the folds reuse the same customers. *Selection:* nothing here supports preferring an option with more features.

**Figure 2: paired differences, intervals, and the inactive-customer stratum.** *Compared:* each option's fold-level change versus A (left; the black bar is the corrected interval) and the pooled change with its bootstrap interval, for all customers and after excluding potentially inactive customers (right). *Observed:* B is centered at zero with a spread of about ±1.4 points, similar to the placebo; C sits slightly higher; every interval includes zero and the +0.010 threshold lies at or beyond the upper end of the intervals (beyond for B and the placebo, just inside the conservative corrected interval for C). The stratum estimates are close to the all-customer estimates, so nothing depends on the zero-usage tail. *Meaningful?* Not by the pre-specified standard. *Limitations:* the points are not independent, and neither interval captures all sources of variability. *Selection:* retain the baseline.

**Figure 3: stability across repeats.** *Compared:* the mean change of each option in each of the five repeats (different fold partitions of the same customers). *Observed:* B changes sign across repeats (−0.0045 to +0.0057); the placebo ranges from −0.0085 to +0.0057, a similar range; C's first repeat (+0.0097) is its largest and the later ones are near zero. *Meaningful?* The swings are of the same size as the effects being sought. *Limitations:* five repeats of one sample. *Selection:* the earlier validation-set gain of about +0.010 is of a size that a column with no information can produce in a single comparison.

**Figure 4: secondary metrics.** *Compared:* mean paired changes in average precision, ROC AUC and recall@10%. *Observed:* all are within ±0.002 and none approaches the tolerated loss of −0.002; C is slightly positive (+0.0017 and +0.0014) and the placebo slightly negative. *Meaningful?* Differences of this size are negligible and were not tested for significance. *Limitations:* means over non-independent folds. *Selection:* no deterioration, but also no useful improvement.

**Figure in Section 7.5.3 (feature distribution and churn).** *Compared:* the ratio's distribution and churn by ratio band. *Observed:* a concentrated spike at zero and monotonic higher churn at low ratios. *Meaningful?* The univariate association is clear; the experiment shows it adds little beyond the baseline features. *Limitations:* descriptive and training-only; the windows are undocumented."""

R["negcontrol"] = """**Construction and verification.** In every one of the 25 folds, the placebo (the ratio shuffled separately within the training rows and within the held-out rows, with a fixed seed) has exactly the same sorted values and number of missing values as the real ratio. Its AUC against churn lies between 0.493 and 0.513, and its absolute Spearman correlation with the original ratio is at most 0.024: the link with churn and with the customer's other features is destroyed. The labels were not used to build it.

**Findings.**
1. A column with no information changes the apparent result by amounts similar to those of the real features: the placebo's per-repeat mean change ranges from −0.0085 to +0.0057 and its fold-level changes from about −0.012 to +0.010.
2. B is not distinguishable from the placebo: B − N = +0.0008 (bootstrap interval −0.0049 to +0.0054).
3. The placebo fails criteria 1–4, as expected, so the procedure did not generate a false positive here. It did produce an apparent single-repeat gain of +0.0057, and C's best repeat reached +0.0097, so gains of about 0.005–0.010 in a single comparison are within what a column with no information can show. This is consistent with the earlier validation-set result for the engineered group (+0.0175 at seed 42; mean +0.0100 over seeds) reflecting chance together with selection of the best of three groups, although that explanation is an inference, not something these data prove.
4. The placebo also shows that adding any extra column changes the model's early stopping (mean iterations 114 versus 128 for the baseline), which is itself a source of small differences."""

R["decision_result"] = """**Evaluation of each option against the eight dimensions.**

| Dimension | A: validated baseline | B: + `usage_trend_ratio` | C: + four engineered features |
|---|---|---|---|
| Predictive performance | Reference: 0.7512 out-of-fold | +0.0003 (interval −0.0044 to +0.0051): no improvement | +0.0028 (−0.0019 to +0.0079): below the 0.010 minimum |
| Generalization | Validated procedure | The validation-set lead was not reproduced on customers outside the discovery | Not supported: interval includes zero |
| Stability | n/a | Sign changes across repeats; positive in 3 of 5 repeats and 56% of folds | Positive in 3 of 5 repeats and 64% of folds; later repeats near zero |
| Complexity | 19 features | +1 feature, +2 model inputs | +4 features, +8 model inputs for +0.0028 |
| Data quality | Known gaps (for example `change_mou`) | Passes gate; 3.55% undefined, 1.0% exact zeros | Passes gate; 0.1–3.6% undefined |
| Temporal validity | Unverified | Unverified; zero-usage tail may be inactive lines | Unverified for all four |
| Interpretability | Simple | Easy to explain (recent versus baseline usage) | Four ratios, each explainable |
| Privacy and fairness | Existing exclusions | No new attribute; proxy effects through usage not examined | Same |

**Decisions.**
- **Option A: RETAIN BASELINE.** It stays the headline model: no alternative improved it, and promotion would in any case require your explicit approval.
- **Option B: label REQUIRES INDEPENDENT VALIDATION.** The pre-specified rule assigns this label to any option whose mean change is positive but which fails a criterion; B's mean change is +0.0003. Read substantively, hypothesis H1 is **not supported** and H0 stands: B's change equals the placebo's noise, its interval's upper bound lies below +0.010, and it fails four criteria. There is no evidence here that independent data would reverse this, so I recommend no further investment in B unless new data from Company A become available. It is **not** an experimental candidate.
- **Option C: label REQUIRES INDEPENDENT VALIDATION (same mechanical rule); not preferred over B and rejected as a model choice.** Its additional gain over B (+0.0025, interval including zero) does not justify three more features.
- **Option N: reference only.** It behaved as a negative control should, with no gain.
- **Hypotheses.** H1 (B ≥ 0.010): not supported. H2 (C beats B by ≥ 0.005): not supported. H3 (placebo has no effect): consistent with the data.

The headline model is unchanged, no EXPERIMENTAL CANDIDATE was designated, and the held-out test set was not used."""

R["limitations"] = """- **Not independent.** The 25 folds reuse the same 60,000 training customers with heavily overlapping training sets. Neither interval is an independent-sample confidence interval; the bootstrap ignores retraining variability, and the corrected interval is an approximation. This is a robustness check on customers outside the validation-based discovery, not independent confirmation, and the data come from the same sample and random split.
- **Resolution.** With bootstrap half-widths of about 0.005 (and larger corrected intervals), effects below roughly +0.005 cannot be detected; a null result means "not demonstrated at this resolution", not "no effect".
- **Single protocol.** One estimator and one hyperparameter setting (by design). A different model, a different feature encoding, or other settings could change how the ratio is used.
- **Timing unverified.** The windows behind `avg3mou` and `avg6mou` are undocumented; no leakage is confirmed, but the zero-usage group may be already inactive and some of the ratio's signal might not exist at scoring time.
- **Label mechanics.** The decision labels for B and C follow the pre-specified rule literally and should be read together with the substantive conclusion above.
- **Descriptive use of training labels.** The feature screen in Section 7.5.3 looked at training outcomes for this one feature; the definition was not changed as a result.
- **Fairness.** No fairness analysis was authorized or performed, and the exclusion of sensitive columns does not rule out proxy effects through usage or equipment fields.
- **Scope.** No other features, algorithms, or tuning were evaluated, and the held-out test set was not used."""

EXTRA["sec74_update"] = ("**Update (Section 7.5).** The follow-up test of `usage_trend_ratio` proposed above was subsequently run as a training-only repeated "
                         "cross-validation with a placebo control (Section 7.5). It did not reproduce the validation-set gain: no option met the pre-specified criteria, "
                         "and no feature is an experimental candidate. The statements above are kept as written when this section was first executed.")

EXTRA["concl_ut"] = ("**Usage-trend follow-up.** A training-only repeated cross-validation (5 × 5 folds, 100 model fits, with a permuted-ratio placebo; Section 7.5) did not reproduce the "
                     "validation-set gain of the engineered group. Adding `usage_trend_ratio` changed out-of-fold precision@10% by +0.0003 (paired-bootstrap 95% interval −0.0044 to +0.0051), "
                     "adding all four engineered features by +0.0028 (−0.0019 to +0.0079), and the placebo by −0.0005. None met the pre-specified criteria, and the earlier gain is consistent with "
                     "chance together with selection. The validated 19-feature model remains the headline model and no experimental candidate was designated.")

EXTRA["limit_ut"] = ("The usage-trend cross-validation (Section 7.5) used the training partition only: its 25 folds reuse the same 60,000 customers and are not independent samples, its intervals are "
                     "approximate, and it cannot detect gains below roughly +0.005. It is a robustness check, not independent confirmation, and feature timing remains unverified.")

EXTRA["reference_ut"] = ("- Nadeau, C., & Bengio, Y. (2003). Inference for the generalization error. *Machine Learning*, 52(3), 239–281. https://doi.org/10.1023/A:1024068626366 "
                         "(corrected resampled interval, Section 7.5).")
