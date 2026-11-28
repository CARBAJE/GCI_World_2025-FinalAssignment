"""Build the feature-assessment notebook candidate from the pre-modification backup (idempotent)."""
import hashlib
import importlib
import json
import sys
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[2]
SCRATCH = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRATCH))
import fa_cells as C  # noqa: E402
import fa_texts  # noqa: E402
import fa_texts_results  # noqa: E402

importlib.reload(fa_texts)
importlib.reload(fa_texts_results)
T = {**fa_texts.T, **fa_texts_results.R}

BASE = ROOT / "audit" / "reference" / "retention_analysis_preFeatureAssessment_2026-11-27.ipynb"
EXPECTED_BASE_SHA = "29B55A939E94BA1F0162963FE828AE73304D43AD99AEDEC2E99DED4A83C51B03"
assert hashlib.sha256(BASE.read_bytes()).hexdigest().upper() == EXPECTED_BASE_SHA, "backup changed"

nb = nbformat.read(BASE, as_version=4)
cells = nb.cells


def src(i):
    return "".join(cells[i]["source"]) if isinstance(cells[i]["source"], list) else cells[i]["source"]


def find(prefix, kind=None):
    hits = [i for i, c in enumerate(cells) if src(i).startswith(prefix) and (kind is None or c.cell_type == kind)]
    assert len(hits) == 1, (prefix, hits)
    return hits[0]


def md(text):
    return nbformat.v4.new_markdown_cell(text.strip("\n"))


def code(text):
    return nbformat.v4.new_code_cell(text.strip("\n"))


def replace_once(text, old, new):
    assert text.count(old) == 1, (old[:60], text.count(old))
    return text.replace(old, new)


# ---- locate anchors by content (indices shift as cells are inserted) -------------------------------------------------
i_intro = find("# Company A: prioritizing customer retention")
i_bls_md = find("### 1.2 External market context")
i_bls_code = find("import hashlib\nfrom pathlib import Path\n\nimport matplotlib.dates")
i_bls_interp = find("**What the chart shows.**")
i_49 = find("### 4.9 Assessment")
i_s6 = find("## 6. Feature Engineering")
i_s61_findings = find("**Findings.**\n\n1. **Documentation versus data.**")
i_71_results = find("**Results.** Histogram gradient boosting is unaffected")
i_value_md = find("**Observed pattern.** On the training partition, six-month average revenue")
i_concl = find("## 10. Conclusions and Recommendations")
i_limits = find("## 11. Limitations and Next Steps")

# ---- in-place edits ---------------------------------------------------------------------------------------------------
s = src(i_intro)
start = s.index("**Reproducibility:**")
end = s.index("**Evidence boundaries:**")
s = s[:start] + T["intro_repro"] + "\n\n" + s[end:]
start = s.index("**Analytical story.**")
s = s[:start] + T["intro_story"]
cells[i_intro]["source"] = s

cells[i_bls_md]["source"] = src(i_bls_md).rstrip("\n") + "\n\n" + T["bls_optional_note"].rstrip("\n")

# BLS cell: fail soft when the optional snapshot is missing or altered
b = src(i_bls_code)
head_end = b.index("bls_raw = pd.read_csv")
head, body = b[:head_end], b[head_end:]
head = replace_once(head, """if bls_path is None:
    raise FileNotFoundError('Could not locate data/external/' + BLS_SNAPSHOT_NAME
                            + ' in the working directory or its parents.')
bls_sha256 = hashlib.sha256(bls_path.read_bytes()).hexdigest().upper()
if bls_sha256 != BLS_SNAPSHOT_SHA256:
    raise ValueError('Snapshot checksum differs from the value recorded in the audit register.')
""", """BLS_AVAILABLE = False
if bls_path is None:
    print('NOTICE: the optional BLS snapshot data/external/' + BLS_SNAPSHOT_NAME + ' was not found in the working '
          'directory or its parents. Section 1.2 is skipped; no substitute data are used and no other section depends on it.')
else:
    bls_sha256 = hashlib.sha256(bls_path.read_bytes()).hexdigest().upper()
    if bls_sha256 != BLS_SNAPSHOT_SHA256:
        print('NOTICE: the BLS snapshot checksum differs from the value recorded in the audit register, so the file is '
              'treated as unverified. Section 1.2 is skipped.')
    else:
        BLS_AVAILABLE = True

if BLS_AVAILABLE:
""")
body = "\n".join(("    " + line if line.strip() else line) for line in body.split("\n"))
cells[i_bls_code]["source"] = head + body

cells[i_49]["source"] = """### 4.9 Assessment: is the current feature set appropriate?

**Conclusion from Sections 4.6–4.8.** The 19-feature set is a *workable* starting set for the ranking objective, not a demonstrated optimum. The evidence supports three narrower statements: no single feature behaves like an outcome proxy (the strongest univariate AUC is 0.575), redundancy among usage and revenue averages is high but a tree ensemble does not require it to be removed, and the missing-value handling preserves a signal that appears in specific blocks. The set was chosen before the broader review in Section 6; Sections 6.2–7.4 therefore compare it with the other available columns and with a controlled set of candidate additions instead of assuming it is best.

**Caveats carried forward.** (1) The definition of `change_mou` is inconsistent with its documentation (Section 6.1) and its true definition is unknown. (2) Missing current-period fields may reflect lines that are already inactive. (3) Equipment age is the only clearly interpretable single driver, and its relationship is associational. (4) Whether every feature was available *before* the churn window cannot be established from the supplied files, so all performance estimates remain conditional on that assumption."""

# Section 6 heading: replace the objective paragraph and keep the earlier-candidate specification
t = src(i_s6)
methodology_start = t.index("**Methodology.**")
t_rest = t[methodology_start:]
t_rest = replace_once(t_rest, "Feature engineering is deliberately limited to one candidate carried over from the analysis plan.",
                      "This earlier experiment was limited to one candidate carried over from the analysis plan; the broader candidate set is assessed in Sections 6.2–6.8 and 7.2–7.4.")
cells[i_s6]["source"] = T["s6_head"].rstrip("\n") + "\n\n" + t_rest

# change_mou wording in 6.1 findings: state the inconsistency and the unknown definition
f = src(i_s61_findings)
f = replace_once(f, "It should be treated as a signed change measure with undocumented scale and reference window.",
                 "Its documented definition is therefore inconsistent with the data and its true definition is unknown; it is used only as an undocumented signed change measure.")
cells[i_s61_findings]["source"] = f

# totrev terminology (documented only as "Total revenue")
v = src(i_value_md)
v = replace_once(v, "lifetime billed revenue (`totrev`)", "total revenue (`totrev`, documented only as \"Total revenue\" with no stated window)")
cells[i_value_md]["source"] = v

# Section 10 / 11 updates
c10 = src(i_concl)
c10 = replace_once(c10, "**Data understanding.** The validated 19-feature set is appropriate for prioritizing outreach.",
                   "**Data understanding.** The validated 19-feature set is a workable starting point for prioritizing outreach (not shown to be optimal; Sections 6–7.4).")
c10 = replace_once(c10, "**Feature engineering.** The exploratory `usage_decline_flag` was rejected. It changed no histogram-gradient-boosting score and had a negligible, statistically indistinguishable effect on logistic regression, and its temporal availability could not be verified.",
                   "**Feature engineering and selection.** The exploratory `usage_decline_flag` was rejected. It changed no histogram-gradient-boosting score and had a negligible, statistically indistinguishable effect on logistic regression, and its temporal availability could not be verified. " + T.get("concl_feature", "TBD-concl_feature"))
cells[i_concl]["source"] = c10

l11 = src(i_limits)
l11 = replace_once(l11, "- The feature experiment used one validation split and one seed, and its bootstrap reflects validation sampling variability only. It tested a single engineered feature.",
                   "- The feature experiments (Sections 7.1–7.4) used one validation split. Section 7.1 used one seed; Sections 7.2–7.3 used five model seeds that share the same validation customers and are not independent tests. The bootstrap reflects validation sampling variability only. " + T.get("limit_feature", "TBD-limit_feature"))
l11 = replace_once(l11, "- `change_mou` is documented as a percentage change, but its values behave like a signed minute difference with an undocumented window.",
                   "- `change_mou` is documented as a percentage change, but its values are inconsistent with that definition (they track a signed minute difference) and its true definition and window are unknown.")
l11 = replace_once(l11, "- Omitting demographic predictors does not prove that the model is fair or free of proxy effects.",
                   "- Twenty-three sensitive or proxy columns were excluded without outcome analysis, and no demographic fairness analysis was authorized or performed. `hnd_price` and `asl_flag` (possible socioeconomic proxies) and other retained fields such as equipment age and revenue may still carry proxy effects. Omitting demographic predictors does not prove that the model is fair or free of proxy effects.")
l11 = replace_once(l11, "- Efron, B., & Tibshirani, R. J. (1993). *An Introduction to the Bootstrap*. Chapman & Hall (resampling method used in Section 7.1).",
                   "- Efron, B., & Tibshirani, R. J. (1993). *An Introduction to the Bootstrap*. Chapman & Hall (paired resampling in Sections 7.1–7.3).\n"
                   "- Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. *Journal of the American Statistical Association*, 22(158), 209–212 (confidence intervals for churn rates in Sections 6.2–6.7).\n"
                   "- Mann, H. B., & Whitney, D. R. (1947). On a test of whether one of two random variables is stochastically larger than the other. *Annals of Mathematical Statistics*, 18(1), 50–60 (rank-based AUC and its no-association standard error, Section 6.4).\n"
                   "- Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830; and the scikit-learn documentation for `HistGradientBoostingClassifier` (https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingClassifier.html), whose default `early_stopping='auto'` is described in Section 6.8.\n"
                   "- Course tutorial notebook `tutorial.ipynb` (supplied course material): consulted for the data structure; it also includes an equipment-age versus churn comparison, a topic examined independently in Sections 4.4 and 6.7.\n"
                   "- Fleiss, J. L., Levin, B., & Paik, M. C. (2003). *Statistical Methods for Rates and Proportions* (3rd ed.). Wiley (normal-approximation planning arithmetic for two proportions in Section 9.7).")
cells[i_limits]["source"] = l11

# ---- insertions (done from the back so indices stay valid) -----------------------------------------------------------
after_71 = [md(T["s72_q"]), code(C.CODE_EXPERIMENT), code(C.CODE_COMBINATION), code(C.CODE_FOREST), md(T["s72_r"]),
            md(T["s73_q"]), code(C.CODE_ABLATION), md(T["s73_r"]),
            md(T["s74_q"]), code(C.CODE_DECISIONS), md(T["s74_r"])]
cells[i_71_results + 1:i_71_results + 1] = after_71

after_61 = [md(T["s62_q"]), code(C.CODE_SCOPE_MISSING), md(T["s62_r"]),
            md(T["s63_q"]), code(C.CODE_REDUNDANCY), md(T["s63_r"]),
            md(T["s64_q"]), code(C.CODE_UNIVARIATE), md(T["s64_r"]),
            md(T["s65_q"]), code(C.CODE_CATEGORICAL), md(T["s65_r"]),
            md(T["s66_q"]), code(C.CODE_CANDIDATES), md(T["s66_r"]),
            md(T["s67_q"]), code(C.CODE_LIFECYCLE), md(T["s67_r"]),
            md(T["s68"]), code(C.CODE_PROTOCOL)]
cells[i_s61_findings + 1:i_s61_findings + 1] = after_61

cells[i_bls_interp + 1:i_bls_interp + 1] = [md(T["s13"])]

# clear stale outputs in modified code cells only is unnecessary: the whole notebook is re-executed.
nbformat.validate(nb)
out = SCRATCH / "candidate.ipynb"
nbformat.write(nb, out)
print("wrote", out, "cells:", len(cells), "code cells:", sum(c.cell_type == "code" for c in cells))
