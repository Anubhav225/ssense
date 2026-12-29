# Quarantined Deprecated Hardcoded Scripts

Scripts in this directory contain **hardcoded / non-measured evaluation arrays** from earlier drafts and **must not** be used to generate figures, tables, or claims for any publication or benchmark report.

- `generate_paper_eval_figures.py` — Hardcodes unmeasured APLiance / LegalBench / edge-latency arrays (e.g., `96.8%`, `84.0%`, `0.914`, `0.864`). Kept strictly for historical audit transparency.

**Use instead:**
- Real saved evaluation logs in `eval/run3_multilayer_4bit_1024/` and `eval/sota_baselines/`
- Regenerable benchmark bundle in `docs/evaluation/industry_report/` via `scripts/generate_industry_benchmark_report.py`

