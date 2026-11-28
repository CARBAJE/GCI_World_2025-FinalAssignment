"""Build the usage-trend notebook candidate from the pre-UsageTrendCV backup (idempotent)."""
import hashlib
import importlib
import sys
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[2]
SCRATCH = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRATCH))
import ut_cells as C  # noqa: E402
import ut_texts  # noqa: E402

importlib.reload(ut_texts)
T = dict(ut_texts.T)
R = dict(ut_texts.R)
try:
    import ut_results
    importlib.reload(ut_results)
    R.update(ut_results.R)
    EXTRA = ut_results.EXTRA
except ImportError:
    EXTRA = {}

BASE = ROOT / "audit" / "reference" / "retention_analysis_preUsageTrendCV_2026-11-27.ipynb"
EXPECTED = "D42CF0DB6E9BAC7E8B696E77F10F639A5493707FDED5D1D8BFB92BC9B20FE0D5"
assert hashlib.sha256(BASE.read_bytes()).hexdigest().upper() == EXPECTED, "backup changed"

nb = nbformat.read(BASE, as_version=4)
cells = nb.cells


def src(i):
    return cells[i]["source"]


def find(prefix):
    hits = [i for i, c in enumerate(cells) if src(i).startswith(prefix)]
    assert len(hits) == 1, (prefix, hits)
    return hits[0]


def md(text):
    return nbformat.v4.new_markdown_cell(text.strip("\n"))


def code(text):
    return nbformat.v4.new_code_cell(text.strip("\n"))


def replace_once(text, old, new):
    assert text.count(old) == 1, (old[:70], text.count(old))
    return text.replace(old, new)


i_74 = find("**Decisions.** All twelve candidates")
i_concl = find("## 10. Conclusions and Recommendations")
i_limits = find("## 11. Limitations and Next Steps")

cells[i_74]["source"] = src(i_74).rstrip("\n") + "\n\n" + T.get("sec74_update", EXTRA.get("sec74_update", "TBD-sec74_update"))
if "concl_ut" in EXTRA:
    cells[i_concl]["source"] = replace_once(src(i_concl), "**Business interpretation.**", EXTRA["concl_ut"] + "\n\n**Business interpretation.**")
if "limit_ut" in EXTRA:
    cells[i_limits]["source"] = replace_once(src(i_limits), "- Customer value is observed monthly revenue", "- " + EXTRA["limit_ut"] + "\n- Customer value is observed monthly revenue")
if "reference_ut" in EXTRA:
    cells[i_limits]["source"] = replace_once(
        src(i_limits), "- Fleiss, J. L., Levin, B., & Paik, M. C. (2003).", EXTRA["reference_ut"] + "\n- Fleiss, J. L., Levin, B., & Paik, M. C. (2003).")

new_cells = [
    md(T["head"]),
    md(T["feature_intro"]), code(C.UT_FEATURE), md(R["feature_result"]),
    md(T["method"]), code(C.UT_PROTOCOL),
    code(C.UT_RUN), md("#### 7.5.5 Results\n\n" + R["results"]),
    md(T["unc_intro"]), code(C.UT_UNCERTAINTY), md(R["unc_result"]),
    md(T["vis_intro"]), code(C.UT_FIGURES), md(R["vis_result"]),
    md("#### 7.5.8 Negative-control findings\n\n" + R["negcontrol"]),
    md(T["decision_intro"]), code(C.UT_DECISION), md(R["decision_result"]),
    md("#### 7.5.10 Limitations\n\n" + R["limitations"]),
]
cells[i_74 + 1:i_74 + 1] = new_cells

nbformat.validate(nb)
out = SCRATCH / "candidate_ut.ipynb"
nbformat.write(nb, out)
print("wrote", out, "cells:", len(cells), "code:", sum(c.cell_type == "code" for c in cells))
