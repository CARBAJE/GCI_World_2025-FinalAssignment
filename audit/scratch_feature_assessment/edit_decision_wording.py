"""Markdown-only edits N1 and N2 to Section 7.5.9 of the notebook (no code cell or output is touched)."""
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[2]
NB = ROOT / "Final Assignment" / "retention_analysis.ipynb"
nb = nbformat.read(NB, as_version=4)
cells = nb.cells

hits = [i for i, c in enumerate(cells) if c.cell_type == "markdown" and c.source.startswith("**Evaluation of each option against the eight dimensions.**")]
assert len(hits) == 1
i = hits[0]
text = cells[i].source
start = text.index("**Decisions.**")
end = text.index("The headline model is unchanged, no EXPERIMENTAL CANDIDATE was designated")
assert start < end

decisions = """**Decisions.**
- **Option A (validated 19 features): retained as the headline model.** The additional features did not demonstrate sufficient incremental value: no alternative met the pre-specified criteria. This is a statement about the evidence available here; changing the headline model would require an explicit decision by the project owner.
- **Option B (+ `usage_trend_ratio`): not adopted.** The observed improvement was negligible (+0.0003) and statistically uncertain (bootstrap interval −0.0044 to +0.0051; corrected interval −0.0081 to +0.0087), it is indistinguishable from the placebo's, and it failed criteria 1–4. The pre-specified rule labels it REQUIRES INDEPENDENT VALIDATION because its mean change is positive but a criterion failed; that label means "not demonstrated" and is not a finding that B is inferior, since effects below roughly +0.005 cannot be detected here. H1 is not supported. B is not an experimental candidate; it could be re-tested if independent data or verified feature windows become available.
- **Option C (+ four engineered features): not adopted.** The improvement was small (+0.0028; bootstrap interval −0.0019 to +0.0079) and did not satisfy criteria 1–3. It is also not preferred over B (additional gain +0.0025, interval including zero). It carries the same label and interpretation as B: its conservative corrected interval (upper bound +0.0123) does not exclude a gain of 0.010, so C is not shown to be inferior, only not demonstrated to be better.
- **Option N (permuted placebo): retained as an experimental negative control.** It behaved as a negative control should (no gain; it fails criteria 1–4) and calibrates how large an apparent change a column with no information can produce. It is not a candidate for deployment.
- **Hypotheses.** H1 (B ≥ 0.010): not supported. H2 (C beats B by ≥ 0.005): not supported. H3 (placebo has no effect): consistent with the data.

"""
cells[i].source = text[:start] + decisions + text[end:]

summary = """#### Final decision summary and business interpretation

**Decision.** The validated 19-feature histogram gradient boosting model remains the headline model. Neither Option B nor Option C is adopted, no experimental candidate is designated, and Option N is kept only as a negative control. The held-out test set was not used for any of these comparisons.

**Why retaining the simpler model is defensible.** This is a judgement about the available evidence, not a claim that the model is ready for production.
- *Predictive performance.* No added feature set demonstrated a gain: out-of-fold precision@10% changed by +0.0003 (B) and +0.0028 (C), far below the standard deviation across folds (about 0.011); +0.0028 corresponds to roughly 6 contacts per 2,000 contacted. A column with no information produced changes of similar size.
- *Complexity.* Option A uses 19 features (32 model inputs after preprocessing); B adds one feature (34 inputs) and C adds four (40 inputs), without a demonstrated return.
- *Reproducibility and maintenance.* Each added ratio is another derived field to define, document, recompute and monitor, with rules for zero or missing denominators (the usage ratio is undefined for 3.55% of customers; the four engineered fields are undefined for between 0.1% and 3.6%). Model training also uses early stopping, so small differences are not stable across seeds or partitions: adding even a meaningless column changed the number of boosting iterations.
- *Uncertainty.* Every interval for B and C includes zero, and effects below roughly +0.005 cannot be detected with this design, so a larger benefit is neither demonstrated nor excluded for C.
- *Data availability.* The added ratios depend on fields whose measurement windows are undocumented, and the usage ratio's strongest signal sits in customers with no recent usage who may already be inactive. Adding more dependence on unverified fields without a demonstrated benefit increases exposure to that risk.
- *Not production-ready.* All results here are exploratory: the split is random rather than chronological, feature timing is unverified, no fairness analysis was performed, and the effect of any retention action is not measured (Sections 9.4 and 10).

**What would reopen the question.** An independent labeled cohort or documented feature windows from Company A, followed by a pre-specified re-test of `usage_trend_ratio` under the same protocol and an explicit decision by the project owner."""
cells.insert(i + 1, nbformat.v4.new_markdown_cell(summary))

nbformat.validate(nb)
nbformat.write(nb, NB)
print("edited; cells:", len(cells))
