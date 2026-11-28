"""Build the refactored notebook candidate from the pre-refactor backup (idempotent). Structure and narrative only."""
import copy
import hashlib
import re
import sys
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[2]
SCRATCH = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRATCH))
import rf_texts as X  # noqa: E402

BASE = ROOT / "audit" / "reference" / "retention_analysis_preAcademicRefactor_2026-11-27.ipynb"
EXPECTED = "65AC7A42FE42F0BE6393C9DB1057A3AB581A610FF6DE1A62217F591FEEC02B85"
assert hashlib.sha256(BASE.read_bytes()).hexdigest().upper() == EXPECTED, "backup changed"
nb = nbformat.read(BASE, as_version=4)
ORIG = nb.cells


def S(i):
    return ORIG[i].source


def md(text):
    return nbformat.v4.new_markdown_cell(text.strip("\n"))


def code(text):
    return nbformat.v4.new_code_cell(text.strip("\n"))


def rep(text, old, new):
    assert text.count(old) == 1, (old[:70], text.count(old))
    return text.replace(old, new)


def seg(src, anchors):
    """Split source at top-level lines beginning with each anchor (each must occur exactly once, in order)."""
    pos = []
    for a in anchors:
        assert src.count("\n" + a) == 1, (a[:60], src.count("\n" + a))
        pos.append(src.index("\n" + a) + 1)
    assert pos == sorted(pos), anchors
    bounds = [0] + pos + [len(src)]
    return [src[bounds[k]:bounds[k + 1]].strip("\n") for k in range(len(bounds) - 1)]


new = []


def add(*cells):
    new.extend(cells)


def orig_md(i):
    return md(S(i))


def orig_code(i):
    return code(S(i))


# ============================================================ title, setup ===============================================
t0 = S(0)
t0 = t0[:t0.index("**Analytical story.**")] + X.INTRO_STORY
add(md(t0), md(X.SETUP_MD), code(X.SETUP_CODE))

# ============================================================ Section 1 ==================================================
add(md(S(1) + "\n\n" + X.S1_FLOW))
s11 = S(2)
cit = s11[s11.index("**Citations.**"):]
add(md(X.S11_CONDENSED + "\n\n" + cit))
add(orig_md(3))

bls = S(4)
bls = bls[bls.index("BLS_SERIES_ID"):]
bls_a, bls_b, bls_c = seg(bls, ["if BLS_AVAILABLE:", "    fig, (ax_level, ax_change)"])
add(code(bls_a), code(bls_b), code("if BLS_AVAILABLE:\n" + bls_c))
add(orig_md(5), orig_md(6))

# ============================================================ Section 2 ==================================================
add(md(X.S2_MD))
c8 = S(8)
c8 = c8[c8.index("SEED = 42"):]
cfg, envrep = seg(c8, ['print(f"Python:'])
add(code(cfg), code(envrep))

# ============================================================ Section 3 ==================================================
add(md(S(9) + "\n\n" + X.S3_LIMITS))
d1, d2, d3, d4 = seg(S(10), ["client = pd.read_csv", "negative_equipment_age_count = ", "table_summary = pd.DataFrame("])
add(code(d1), code(d2), code(d3), code(d4))

# ============================================================ Section 4 ==================================================
add(md(S(11) + "\n\n" + X.S4_BRIDGE))
add(orig_md(12))
c13 = rep(S(13), "fig.tight_layout()", "axes[1].set_ylim(0, target_counts.max() * 1.18)  # headroom so the bar labels do not overlap the title\nfig.tight_layout()")
add(code(c13), md(X.S41_AFTER))

add(md(X.S42_PRE), orig_code(15), md(X.S42_AFTER))
c16 = S(16)
c16 = c16[:c16.index("**Implication.**")].rstrip()
add(md(c16), orig_code(17), md(X.S43_AFTER))
add(md(X.S44_PRE), code("# feature_titles is defined in the previous code cell (Section 4.3)\n" + S(19)),
    code(X.S44_GROUP_MEANS), md(X.S44_AFTER))
add(md(X.S45_PRE), orig_code(21), md(X.S45_AFTER))
add(orig_md(22), orig_code(23), orig_md(24))
add(md(rep(S(25), "### 4.7 Feature–target relationships", "### 4.7 Univariate signal of the validated features")), orig_code(26), orig_md(27))
add(orig_md(28), orig_code(29), orig_md(30), orig_md(31))

# ============================================================ Section 5 ==================================================
add(md(S(32) + "\n\n" + X.S5_WHY), orig_code(33), md(X.S5_HELPERS_MD))

c39 = S(39)
c39_cfg, c39_wilson, c39_scope, c39_blocks, c39_fig = seg(
    c39, ["def wilson_interval(", "scope_summary = pd.Series({", "missing_mask = train[screening_columns].isna()", "MIN_PLOT_COUNT = 20"])
c59 = S(59)
c59_topcap, c59_models, c59_fit, c59_select = seg(c59, ["candidate_models = {", "validation_results = {}", "selected_model_name = max("])
c61 = S(61)
c61_s = seg(c61, ["MIN_PRECISION_GAIN = 0.010", "train_experiment = train.assign(", "def validation_summary(scores):",
                  "experiment_scores, experiment_rows = {}, []", "def selected_model_for(feature_set_name):",
                  "rng = np.random.default_rng(SEED)", "comparisons = [(model_name, model_name)",
                  "fig, ax = plt.subplots(figsize=(9, 3.6))", "for model_name in candidate_models:\n    score_difference"])
# c61_s: 0 flag names | 1 constants | 2 experiment frames | 3 validation_summary | 4 execution | 5 selection | 6 bootstrap
#        7 comparison | 8 figure | 9 summary
add(code(c39_wilson + "\n\n\n" + c59_topcap + "\n\n\n" + c61_s[3]))

# ============================================================ Section 6 ==================================================
add(orig_md(34), orig_md(35), orig_code(36), orig_md(37))
add(orig_md(38), code(c39_cfg), code(c39_scope), code(c39_blocks), code(c39_fig), orig_md(40))

c42 = S(42)
c42_a, c42_b, c42_c = seg(c42, ["REDUNDANCY_THRESHOLD = 0.90", "fig, ax = plt.subplots(figsize=(11, 9.4))"])
add(orig_md(41), code(c42_a), code(c42_b), code(c42_c), orig_md(43))

c45 = rep(S(45), "from matplotlib.patches import Patch\n\n", "")
c45_a, c45_b = seg(c45, ["top = signal_table.head(25).iloc[::-1]"])
add(orig_md(44), code(c45_a), code(c45_b), orig_md(46))
add(orig_md(47), orig_code(48), orig_md(49))

c51_a, c51_b, c51_c = seg(S(51), ["MAX_MISSING_SHARE = 0.20", "ratio_checks = pd.Series({"])
add(orig_md(50), code(c51_a), code(c51_b), code(c51_c), orig_md(52))
c54_a, c54_b = seg(S(54), ["fig, (ax_grid, ax_ratio)"])
add(orig_md(53), code(c54_a), code(c54_b), orig_md(55))

c57 = rep(S(57), "import time\n\nfrom sklearn.compose import ColumnTransformer\nfrom sklearn.preprocessing import OneHotEncoder\n\n", "")
c57_cfg, c57_fn = seg(c57, ["def build_gradient_boosting("])
boot_cell = ("# Validation-bootstrap configuration used in Sections 7.1-7.3 (defined here so that the protocol precedes the results)\n"
             + c61_s[1] + "\n\n" + c61_s[6])
add(orig_md(56), code(c57_cfg), code(c57_fn), code(boot_cell))

# ============================================================ Section 7 ==================================================
add(md(S(58) + "\n\n" + X.S7_WHY_TWO),
    code(c59_models), code(c59_fit), code(c59_select), md(X.S7_MODEL_RESULT))
add(orig_md(60), code(c61_s[0] + "\n" + c61_s[2]), code(c61_s[4] + "\n\n\n" + c61_s[5]), code(c61_s[7]), code(c61_s[8]),
    code(c61_s[9]), orig_md(62))

c64 = S(64)
c64_s = seg(c64, ["# Control: baseline at the validated seed", "metric_columns = [", "def summarize_configurations(results):",
                  "display(summarize_configurations(experiment_results).round(4))", "def compare_with_reference(",
                  "def apply_statistical_criteria(row):", "BASELINE_NAME = ", "comparison_rows = [compare_with_reference",
                  "def build_criteria(table):", "criteria = build_criteria(comparison)"])
# 0 execution | 1 control | 2 metric_columns | 3 summarize def | 4 displays | 5 compare def | 6 criteria def | 7 BASELINE
# 8 comparison rows | 9 build_criteria | 10 criteria + displays
helpers_72 = "\n\n\n".join([c64_s[2], c64_s[3], c64_s[5], c64_s[6], c64_s[7], c64_s[9]])
add(orig_md(63), code("# Helper functions for the feature-group comparison (Section 7.2)\n" + helpers_72), code(c64_s[0]),
    code(c64_s[1] + "\n\n" + c64_s[4]), code(c64_s[8] + "\n\n\n" + c64_s[10]),
    orig_code(65), orig_code(66), orig_md(67))
add(orig_md(68), orig_code(69), orig_md(70), orig_md(71), orig_code(72), orig_md(73))

add(orig_md(74), orig_md(75))
c76_a, c76_b = seg(S(76), ["fig, (ax_hist, ax_band)"])
add(code(c76_a), code(c76_b), orig_md(77), orig_md(78))

c79 = rep(S(79), "from scipy import stats\nfrom sklearn.model_selection import RepeatedStratifiedKFold\n\n", "")
c79_a, c79_b, c79_c = seg(c79, ["CV_OPTIONS = {", "# Placebo verification"])
add(code(c79_a), code(c79_b), code(c79_c))
c80_a, c80_b, c80_c = seg(S(80), ["oof_scores = {option", "option_summary = cv_results.groupby"])
add(code(c80_a), code(c80_b), code(c80_c), orig_md(81), orig_md(82))
c83_a, c83_b, c83_c, c83_d = seg(S(83), ["COMPARISONS = [", "precision_by_fold = fold_values(", "# ---- Pre-specified decision criteria"])
add(code(c83_a), code(c83_b), code(c83_c), code(c83_d), orig_md(84), orig_md(85))
c86_a, c86_b, c86_c = seg(S(86), ["# Figure 2:", "# Figure 3:"])
add(code(c86_a), code(c86_b), code(c86_c), orig_md(87), orig_md(88), orig_md(89))
c90_a, c90_b = seg(S(90), ["rows = []"])
add(code(c90_a), code(c90_b), orig_md(91), orig_md(93))

# ---- Section 7.6 (new)
final_decision = S(92).replace("#### Final decision summary and business interpretation", "#### 7.6.2 Decision and business interpretation")
add(md(X.S76_HEAD), code(X.S76_TABLE), md(X.S76_AFTER_TABLE), md(final_decision), md(X.S76_REOPEN))

# ============================================================ Section 8 ==================================================
add(orig_md(94), orig_code(95), md(X.S8_RESULT), orig_md(96))
c97 = S(97)
c97 = rep(c97, "axes[0].legend()", "axes[0].legend(fontsize=9)")
c97 = rep(c97, "axes[1].legend()", "axes[1].legend(fontsize=9)")
c97 = rep(c97, "fig.tight_layout()", "for ax in axes:\n    ax.title.set_fontsize(11)\n    ax.xaxis.label.set_fontsize(10)\n    ax.yaxis.label.set_fontsize(10)\n    ax.tick_params(labelsize=9)\nfig.tight_layout()")
add(code(c97))

# ============================================================ Section 9 ==================================================
add(md(S(98) + "\n\n" + X.S9_BRIDGE), orig_md(99))
c100_a, c100_b = seg(S(100), ["top_count = int(len(validation) * OUTREACH_CAPACITY)"])
add(code(c100_a), code(c100_b), orig_md(101), orig_md(102))
c103_a, c103_b, c103_c = seg(S(103), ["validation_targeting = targeting_summary(", "test_targeting = targeting_summary(test"])
add(code(c103_a), code(c103_b), code(c103_c), orig_md(104))
for i in range(105, 121):
    if i == 117:
        add(code(rep(S(117), "from statistics import NormalDist\n\n", "")))
    else:
        add(orig_md(i) if ORIG[i].cell_type == "markdown" else orig_code(i))

# ============================================================ Sections 10-11 =============================================
c121 = S(121)
c121 = rep(c121, "**Verified analytical result.**", "**Validated analytical result.**")
c121 = rep(c121, "No candidate is adopted; the headline model remains the validated 19-feature model, and the ratio is a lead for a pre-specified confirmatory test, not a finding.",
           "No candidate was adopted at this stage; the post-hoc lead for `usage_trend_ratio` was then tested in the follow-up below.")
c121 = rep(c121, "**Recommendation.**\n1.", X.S10_CHAIN + "\n\n**Recommendation.**\n1.")
add(md(c121), orig_code(122), orig_md(123))

# ---- post-processing: triple-quoted docstrings
doc = re.compile(r"(def [^\n]+:\n)(\s+)'([^'\n]+)'\n")
for c in new:
    if c.cell_type == "code":
        c.source = doc.sub(lambda m: f'{m.group(1)}{m.group(2)}"""{m.group(3)}"""\n', c.source)

nb.cells = new
nbformat.validate(nb)
out = SCRATCH / "candidate_refactor.ipynb"
nbformat.write(nb, out)
print("wrote", out, "cells:", len(new), "code:", sum(c.cell_type == "code" for c in new))
