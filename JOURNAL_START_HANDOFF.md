# Ssense — Journal Start Handoff Note

**Prepared:** `2026-12-29` | **Branch:** `fix/option-a-server-eval` | **Package:** `ssense_all_final.zip`  
**Scope Rule:** Keep the existing manuscript structure in `ssense_dpdp.md` intact. Do **not** rewrite the paper wholesale — apply only the **minimal targeted edits and value replacements** listed in Section 3 below (plus any future measured runs dropped into the exact tables in Section 4).

---

## 1. How to Start the Journal Immediately

1. **Primary manuscript source:** Open `ssense_dpdp.md` (already reorganized around **strict `json.loads()`**, `N = 28` valid policies, unified `k = 10` Holm-Bonferroni `p_holm`, `Table I–XXIII` including `Table XXII-A` and `Table XXII-B`, and `Fig. 1–10`).
2. **Figures (ready to insert):** Use `docs/paper/figures_verified/fig1_*.{png,svg}` through `fig10_*.{png,svg}` (**300 DPI PNG + vector SVG**, all generated programmatically, PII-masked, and matching the current tables). Do **not** use legacy unmasked screenshots or deprecated hardcoded charts.
3. **LaTeX tables (ready to copy):** Reference `docs/evaluation/industry_report/paper_tables.tex` (regenerated from `*_v3` logs) and cross-check headline Table XVIII / XXII / XXII-A / XXII-B values directly against `docs/evaluation/section8_stats_verified.json` (strict `json.loads()` basis).
4. **Bibliography:** Use `docs/citations.md` / `ssense_dpdp.md` References (`[1]`–`[52]`, verified). Note: enable `hyperref` in LaTeX and verify `[50]`–`[52]` first-appearance order when typesetting.
5. **One-command deterministic stat check (pure Python stdlib, no GPU required):**
   ```powershell
   python scripts/reproduce_section8_stats.py
   ```
   This regenerates `docs/evaluation/section8_stats_verified.json` and `docs/evaluation/section8_stats_verified.md` directly from the archived logs in `eval/` and live deterministic modules in `apps/slm-server/`.
6. **Journal submission separation:** Submit **author details, affiliations, funding, CRediT, competing interests, and acknowledgements** in a separate Title Page file — never inside an anonymized manuscript.

---

## 2. Summary of All Changes Made (Ground-Truth Changelog)

### A. Removal of Unsupported/Hardcoded Claims & Real Log-Backed Evaluation
- Deprecated old hardcoded DOCX/chart scripts (`scripts/_deprecated_hardcoded/`, `DEPRECATED_DO_NOT_CITE.md` markers — **excluded** from `ssense_all_final.zip`).
- Replaced fabricated/unlogged numbers with **real, saved GPU inference logs** on a single **NVIDIA RTX 3060 (12 GB)** with `0 B` cloud egress:
  - `eval/run1/`: frozen BF16 + CPU-offload single-chunk baseline (`base` and `adapter`, `30/30` policies; `N = 28` valid excluding `p008.txt` stub & `p010.txt` 404).
  - `eval/run2_option_a/`: 26-type single-chunk diagnostic (`merge_and_unload()`, `max_new_tokens = 1024`, key-format fix discovery, `90.9 s` mean `base` latency across `N = 28`).
  - `eval/run3_multilayer_4bit_1024/`: 5-bucket RAG-grounded 4-bit NF4 GPU-resident runs (`base` `45 m 30 s`, `adapter` `40 m 19 s`, `150/150` buckets, `0/150` buckets `> 45 s`).
  - `eval/sota_baselines/`: local `Qwen/Qwen3.5-4B` (`--no-think`, 4-bit NF4, `4.4 GB` VRAM, `181.8 s/policy`).
  - `eval/smoke/` and `eval/smoke_8gb/` (including `nvidia_smi.csv`: peak `9,617 MiB`, min free `2,497 MiB`).
- Archived provisional **AI-generated silver-standard reference labels** transparently in `eval/ai_draft_labels/` (`30/30` policies, `357` findings, `0` invalid enums, `357/357` whitespace-normalized verbatim quotes) and disclosed plainly that **no human adjudication or Cohen's κ was performed**.
- Added clean `N = 27` corpus subset `eval/policies_v2_n27/` (excluding contaminated `p027.txt`, Thrillophilia, which embeds a Belgian AB InBev GDPR policy from line 82 / `66.5%` of file) plus offline sensitivity scores in `docs/evaluation/metrics_n27_silver_check/`.

### B. Principled Codebase, Schema, and Security Fixes (No Retraining)
- `libs/contracts/schemas/`: Separated `dpdp_slm_output_schema.json` (raw SLM output) vs. `dpdp_audit_envelope_schema.json` (API envelope), kept `dpdp_schema.json` alias, and aligned `dpdp_act_tree.json` (`143` entries covering DPDP Rules `1–23`).
- `apps/slm-server/clause_router.py`: Added `libs/contracts/schemas/dpdp_act_tree.json` lookup; fixed lexicographical starvation in `load_dpdp_bucket_statutes()` (core summaries + natural sort + cap `8 → 12`); preserved contact blocks in `clean_policy_prose()` (`4/4` restored on `p018/p019/p024/p029`); fixed `_is_fabricated_silence_quote()` for exact contiguous verbatim quotes (`p023.txt`).
- `apps/slm-server/statutory_engine.py`: Tightened `_EASY_WITHDRAWAL_RE`, `_SECURITY_SAFEGUARDS_RE`, and `_DISCLAIMS_SECURITY_RE` so live `statutory_engine_no_m06` attains **`32 TP / 0 FP` (`P = 1.000 [0.893, 1.000]`)** on **both** `N = 28` and `N = 27` (proving the 2 resolved FPs came from the rule patch, not dropping `p027.txt`).
- `ml/data-forge/prompts/judge_prompt.txt`: Removed hardcoded compliant-boilerplate directive (`"The policy contains no explicit, active contradictions..."`).
- `scripts/eval_multi_layer.py`: Added rsLoRA-safe `--lora-scale` flag (scales `module.scaling[k]` directly instead of PEFT `LoraLayer.set_scale()`).
- Hardened backend & container configs (`docker-compose.yml`, `docker-entrypoint.sh`, `Dockerfile.cpu`, `.env.example`, `security.py`, `user_store.py`).
- Core unit tests verified passing: `69/69` (`test_clause_router.py`: `22/22`, `test_statutory_engine.py`: `15/15`, `test_inference_pipeline_fixes.py`: `32/32`).
- Ready-to-run follow-up scripts added (not yet executed on GPU / humans): `scripts/run4_ablation_suite.ps1`, `scripts/build_blind_annotator.py`, `scripts/rescore_human_labels.py`, `scripts/eval_apliance_parity.py`.

### C. Three-Agent Adversarial Peer-Review Fixes in `ssense_dpdp.md` (21 Targeted Edits)
- **Single parser rule:** Standardized headline tables and prose on **strict `json.loads()`** (moved permissive `extract_json_object()` deltas strictly into labeled notes).
- **Unified multiple-testing correction:** Replaced fragmented comparisons with a unified **`k = 10` Holm-Bonferroni (`p_holm`)** family for cell-level McNemar alongside **cluster-level paired per-policy F1** (`10k` bootstrap, Wilcoxon, paired *t*) and **exact non-central *t* / sign-test MDE**.
- **Created `scripts/reproduce_section8_stats.py` → `docs/evaluation/section8_stats_verified.{json,md}`** verifying every table value, Wilson 95% CI, `26c` vs `20c` denominator, all-negative / in-sample majority-dummy baselines, mandatory vs. conditional `omit_s1` breakdown (`82/110 = 74.5%` vs `43/88 = 48.9%`), and `Shard-2` artifact sensitivity.
- **Exact numeric corrections applied:**
  - `Table XXII-A`: `Qwen3.5-4B` `BalAcc 0.639 → 0.644` (`0.6436`).
  - Verifier drop deltas: `−0.048 → −0.054` (raw) / `−0.044` (active-NS).
  - `adapter` missing tail schema keys: `43.5% → 41.8%` (`41/98`), `21/140` buckets; `run1` empty adapter outputs `21/28`; `run2` mean `base` latency `91.5 s → 90.9 s` (`N = 28`).
  - `Table XIX`: `p011.txt` truncation `char 4,855 → 4,873`; `adapter` median bucket latency `19.48 s → 19.49 s`.
  - `Table XXI` literature checks: `IL-TUR` gaps (`24.6–34.9` L-NER, `30.8–31.6` RR), `Llama3-8B` `87.85%`, `PrivBERT ± std`, `Dahl` vs `Magesh` split.
  - Foreign-law quote verification: confirmed `adapter p019.txt` + all 7 `Qwen3.5-4B` buckets quote/distinguish foreign law rather than invoking it as DPDP authority (`0` verified foreign citations across all 3 models).
  - Re-framing: compacted Abstract; framed `adapter < base` honestly (diagnostic negative finding, healthy weight norms, boilerplate/prompt confound); framed `dual+NS` (`0.650`) strictly as exploratory (`p_holm = 1.000` vs `base+NS`); scrubbed dev-changelog jargon; moved `Table XXII-C` limitations cleanly into `§X`.
  - Added **neutral APLiance Table 5 re-audit** (`9/16` zero-variance attrs, dummy `94.00%` vs `94.50%`, `consent_is_unambiguous` F1 `0.1818` / MCC `−0.0292`) without claiming invalid direct numeric superiority.
  - Added `## Declaration of Generative AI and AI-Assisted Technologies` and `## Data and Code Availability`.

### D. Regenerated Figures (`docs/paper/figures_verified/`, `10` PNG + `10` SVG)
- `fig1`–`fig3`: Architecture, training/alignment pipeline, 3-step deductive chain.
- `fig4`: Updated to **frozen `run1`** (Table XI) + **strict `json.loads()`** `section8_stats_verified.json` (`*exploratory, n.s. vs. Q2.5+NS`).
- `fig5`: Updated to strict `run3_unified_summary_n28.json` (`0.68` `Q2.5 Active NS` precision) and uniform strict `json.loads()` across all 5 heatmap columns.
- `fig6`: RTX 3060 12 GB latency profile (`run1` vs `run3` vs `Qwen3.5-4B`).
- `fig7`: APLiance Appendix Table 5 re-audit.
- `fig8`–`fig10`: PII-masked extension UI, dashboard + pipeline (`fig9(d)` updated from stale `90.7%` to `54.3%` unique / `68.8%` union cov., primary `Base+NS Micro-F1 = 0.617 / MCC = 0.440 / P = 0.678`, `0/150` buckets `> 45 s`), and illustrative demo domains.

---

## 3. Exact Minimal To-Do List Before Submission (NO Full-Text Rewrites)

Only edit the specific lines/fields below:

| Priority | Where | Exact Minimal Change Required |
|---|---|---|
| **Required (1 line)** | `ssense_dpdp.md` line **778** (`## Declaration of Generative AI`, item 2) | Replace the bracketed note `(… exact annotator model IDs/versions should be inserted by the authors prior to submission)` with the exact automated model ID(s)/versions actually used to generate `eval/ai_draft_labels/`. |
| **Required (separate file)** | External Title Page (`eswa_submission/title_page.md` is a template — **all `TODO`s**) | Update **Title** to match `ssense_dpdp.md` line 1 (`Ssense: A Neuro-Symbolic Framework and Empirical Analysis of Domain Adaptation for DPDP Act Compliance Auditing`) and fill in authors, affiliations, corresponding email, acknowledgements, funding, competing interests, CRediT, data/code link, and AI declaration. |
| **Required if submitting Highlights** | `eswa_submission/highlights.txt` (5 lines) | Update **line 1** (reflect neuro-symbolic + empirical negative finding rather than claiming domain adaptation beats base) and **line 4** (change `"and grammar masking enforce"` → `"and schema/citation validation enforce"`, because the RTX 3060 HF path applies no grammar mask). |
| **Tiny consistency polish (optional, 1 value)** | `ssense_dpdp.md` lines **3, 400, 653, 660, 670, 768** vs `section8_stats_verified.json` | `Qwen3.5-4B` strict `micro_f1 = 0.4925` rounds to **`0.493`** (half-up, used in `ssense_dpdp.md`) vs **`0.492`** (Python half-to-even, shown in `section8_stats_verified.md`). Pick one rounding rule across manuscript & appendix (recommend keeping **`0.493`** half-up everywhere or noting `0.4925` once in Table XXII). |
| **Tiny typesetting check (LaTeX only)** | `ssense_dpdp.md` References & Eqs. | During LaTeX conversion: enable `hyperref` clickable links, check first-appearance citation order of `[50]`–`[52]` around Table X vs. Eq. (12), and remove minor PDF-wrap spaces in URLs (`[2]`, `[3]`, `[6]`, `[15]`, `[16]`, `[22]`, `[42]`, `[46]`). |
| **Tiny accuracy check (2 lines)** | `ssense_dpdp.md` line **82** & line **225** | Line 82 describes XGrammar generically (`"giving 100.0% schema validity"` — add 4 words: *"on grammar-masked vLLM serving"*) and line 225 mentions `"a grammar-constrained writer"` (add *"(vLLM path)"*), matching Table IV, Table VIII, and §VI-G. |
| **Pre-submission author check** | Entire package + GitHub/Zenodo link | Confirm no previously published/submitted draft still contains the deprecated hardcoded metrics; verify the anonymised repository link in `Data and Code Availability` excludes `.env`, DBs, and personal email addresses. |

---

## 4. Drop-In Value Replacement Slots (ONLY If You Run Future Work Later)

You do **not** need to rewrite prose if you execute any follow-up experiment — update only these exact tables/values and re-run the matching figure scripts:

1. **If you complete blind dual-human review (`N = 27`):**
   - Run `scripts/rescore_human_labels.py` against `eval/labeller_a.json` & `eval/labeller_b.json` (offline, **no GPU re-run**).
   - Replace values only in: **Abstract**, **Tables XI–XVI**, **Tables XVIII–XX**, **Table XXII / XXII-A / XXII-B**, **Table XXIII** last row, and add measured Cohen's `κ` in `§VII-C` & `§VIII-C`; remove `"no human adjudication"` notes and regenerate `fig4`–`fig5`.
2. **If you run `scripts/run4_ablation_suite.ps1` (fixed RAG + rsLoRA `--lora-scale` GPU ablation):**
   - Add new rows (do **not** overwrite frozen `run3` rows) in **Table XVIII** and **Table XXII**, update `§VIII-H` manifest note, and regenerate `fig4`–`fig6`.
3. **If you execute `Qwen3.5-9B`, `gpt-6-luna`, `gemini-3.8-flash`, or `scripts/eval_apliance_parity.py`:**
   - Append measured rows to **Table XXII** (or add APLiance parity sub-table under `§VIII-J`) and update the single sentence `"Unexecuted larger/cloud baselines ... are omitted."`
4. **If you re-scrape `p008.txt`, `p010.txt`, `p027.txt` or add clean compliant/safe-harbour policies:**
   - Update `N` in `§VII-B`, `clean_policy_FPR` / `Acc_sil` / `SHRR` in `§VIII`, and `Table XV`/`XIX` artifact notes.
5. **If you switch the backbone / retrain without boilerplate shortcuts:**
   - That constitutes a **new version or follow-up paper** — keep `eval/run1/`–`eval/run3/` and this changelog archived for full reproducibility.

---

## 5. Key Files Inside `ssense_all_final.zip`

| Path in Zip | Role |
|---|---|
| `JOURNAL_START_HANDOFF.md` | This note (start here) |
| `README_PACKAGE.md` | Package inventory & verified headline metrics |
| `ssense_dpdp.md` | Current journal manuscript source |
| `docs/citations.md`, `docs/paper/ssense_equations.md` | Verified bibliography & equation reference |
| `docs/evaluation/section8_stats_verified.{json,md}` | Deterministically verified Section VIII statistics |
| `docs/evaluation/industry_report/{BENCHMARK_REPORT.md, benchmark_report.json, paper_tables.tex}` | Regenerated industry report & LaTeX tables |
| `docs/paper/figures_verified/fig1..fig10.{png,svg}` | All 10 verified publication figures (300 DPI PNG + SVG) |
| `scripts/reproduce_section8_stats.py` | Pure-stdlib reproduction script for Section VIII |
| `scripts/{eval_multi_layer.py, eval_sota_baselines.py, eval_apliance_parity.py, generate_verified_paper_figures.py, generate_verified_ui_figures.py, mcnemar_and_timing.py, build_blind_annotator.py, rescore_human_labels.py, run4_ablation_suite.ps1}` | Reproducible eval, plotting, and follow-up scripts |
| `eval/{run1, run2_option_a, run3_multilayer_4bit_1024, sota_baselines, smoke, smoke_8gb}/` | Frozen raw GPU inference logs & SHA-256 manifests |
| `eval/{policies_v2_n28, policies_v2_n27, ai_draft_labels}/` | Evaluated policy corpora & disclosed AI silver labels |
| `libs/contracts/schemas/` | Separated schemas & DPDP Rules `1–23` tree (`143` entries) |
| `apps/slm-server/` | Core serving/guardrail code & hardened Docker configs (no `.env`, DBs, or weights) |
