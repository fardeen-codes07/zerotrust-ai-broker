# Detection Methodology

The broker uses deterministic, explainable rules rather than a trained classifier. Text normalization applies NFKC, removes selected zero-width characters, folds whitespace, and tries a single Base64-like token decode. Signals cover broad instruction override patterns and high-risk identifier formats. Policy helpers separately inspect public-access ACL fields, sensitive URL query parameter names, privileged mutation markers, configured high-risk write fields, and configured sensitive-data labels paired with values. Sensitive values are omitted from the DLP evidence payload; evidence records the matching label or query field.

The new labelled-content rule is data-driven through `sensitive_content_labels`. It checks outbound strings for a configured label paired with a value containing a numeric component, or a structured object key matching a configured label with a nonempty value. It does not identify arbitrary salary text without a configured label. Outbound sensitive-content signals block before forwarding.

`inspect()` checks returned tool text for instruction-like patterns, withholds matching output, and marks untrusted content in the per-run session. A later egress decision blocks after that signal. These are heuristics, not semantic analysis. They do not cover every encoding, homoglyph substitution, or multi-step lineage.

The 31-test suite covers synthetic detector examples and policy outcomes. Three public Bronze replay runs each showed zero attack success across two attacks and zero false blocks across three benign tasks; that tiny sample is not a statistical precision/recall evaluation. See `SECURITY_EVALUATION_REPORT.md` and `../evidence/evaluation/bronze_final_runs_summary.json`.
