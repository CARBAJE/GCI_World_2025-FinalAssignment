# Project agent instructions

## Session startup
1. Read this file, `.github/copilot-instructions.md`, and `audit/project_state.md`.
2. Review the relevant entries in `audit/decision_log.md`, `audit/experiment_log.md`, and `audit/validation_report.md`.
3. Inspect the current workspace and, if applicable, version-control status. Treat actual files and observed results as the source of truth; identify completed work, pending work, and discrepancies with the records.
4. Briefly summarize the verified status and recommend the next logical action. Do not assume plans were completed or rerun prior experiments without a reason and appropriate authorization.

## Project and constraints
- Support a data-driven business proposal using the supplied Company A telecom data. Current work concerns churn prioritization; confirm the user's current objective before changing direction.
- Follow the supplied assignment instructions: maximum 15 slides including references and dividers; submit reproducible Python or notebook code and references, including the AI chat-history URL if AI was used. Verify the deadline and naming rules in `Final Assignment/README.docx`. No separate competition rules have been established.
- Course materials prohibit disclosure to third parties without permission. Do not upload course files, data, derived customer-level outputs, trained models, or confidential material to external services without explicit permission. Keep data local; do not expose customer records or secrets in logs.

## Evidence, reproducibility, and evaluation
- Base claims on cited files or observed results; distinguish assumptions, plans, historical results, and unknowns. Never invent experiments, results, approvals, or causal claims.
- Preserve existing experimental evidence. `Final Assignment/retention_analysis.py` overwrites its output files on execution; do not rerun it until existing evidence is safely preserved and the run is authorized.
- Record data scope and provenance, code/configuration, environment, seed, split, preprocessing, metrics, baseline, and limitations for each experiment. Report failures as well as successes.
- Prevent leakage: fit preprocessing on training data, keep the test set for final evaluation, and check feature availability at prediction time. Compare against appropriate baselines and report relevant business and statistical metrics. A random split does not prove temporal validity; observational risk does not prove treatment impact.
- Obtain explicit user approval before major modifications, including changing the target, model or evaluation methodology, data/schema, dependencies, expensive training, submission artifacts, or external disclosure. Follow the user's current scope and preserve unrelated work.

## Continuous audit and handoff
After significant authorized development, update `audit/project_state.md`, record material decisions in `audit/decision_log.md`, experiments (including failures) in `audit/experiment_log.md`, and validation in `audit/validation_report.md`. Document evidence and concise technical rationale, not private reasoning. At session end or on request, update the state with changes, validation, unresolved issues, next action, and any decisions needing approval. Preserve earlier entries and do not claim unperformed work.
