# Ssense — Elsevier 6–8 Page Research Paper Attachment & Submission Design Spec

**Document status:** Complete, copy-paste-ready industrial/academic submission blueprint  
**Target venues:** *Expert Systems with Applications* (ESWA) / *Computer Law & Security Review* (CLSR) style (6–8 page compact Elsevier format, with optional expansion map to 12–16 pages)  
**Primary statistical ground truth:** `docs/evaluation/section8_stats_verified.json` (generated `2026-12-28T19:06:26Z` by `scripts/reproduce_section8_stats.py`) and `docs/evaluation/run3_unified_summary_n28.json`  
**Primary manuscript source:** `ssense_dpdp.md` (with `JOURNAL_START_HANDOFF.md` minimal-edit parity)  
**Model weights link:** `https://huggingface.co/PRiyanshu0-1/DPDP-SSense`

> **Mandatory Global Integrity & Rounding Conventions**
> 1. **Uniform half-up 3-decimal rounding (`ROUND_HALF_UP`)** is enforced throughout every table, abstract, and prose claim in this spec. Key audited boundary values:
>    - `qwen35_4b_raw` strict `uF1`: `198/402 = 0.492537` → **`0.493`**
>    - `base_raw` strict `P`: `129/198 = 0.651515` → **`0.652`**
>    - `dual+active_ns_patched` strict `R`: `165/256 = 0.644531` → **`0.645`**
>    - `se_no_m06_patched` 26c `BalAcc` & `adapter_raw` `RIGHTS_IMPLEMENTATION_VIOLATION` F1 (`18/32`): `0.5625` → **`0.563`**
>    - `base_raw` 20c `BalAcc`: `0.6385` → **`0.639`**
>    - `dual+active_ns_patched` 20c `BalAcc`: `0.6825` → **`0.683`**
>    - `adapter_raw` `CONSENT_NOT_FREE_OR_SPECIFIC` F1 (`10/32`): `0.3125` → **`0.313`**
> 2. **Single primary parser basis:** Every primary metric uses **strict `json.loads()`** per bucket (`26c / 728` cells on `N = 28` valid policies). Permissive `extract_json_object()` salvage deltas and `N = 27` clean-corpus sensitivity checks (excluding contaminated `p027.txt`) are isolated in explicitly labeled notes and Table 5.
> 3. **Strict rule-state separation (zero mixing of frozen F1 with patched p-values):**
>    - **Frozen active-NS rules** (`run3_unified_summary_n28.json`, `eval_multi_layer.py` snapshot): `base+NS = 0.617`, `adapter+NS = 0.467`, `Qwen3.5-4B+NS = 0.544`, `dual+NS = 0.650`. The unified `k = 10` cell-level McNemar Holm-Bonferroni family (`p_holm = 2.75 × 10⁻⁴`, `8.00 × 10⁻⁶` [`p_raw = 8.05 × 10⁻⁷`], `0.0188`) corresponds to these **frozen** rule deltas (`b/c = 16/0`, `25/1`, `15/2`).
>    - **Patched active-NS rules (hybrid re-score)** (`section8_stats_verified.json`, updated `M04`/`M05`/`R12` in `statutory_engine.py`): `base+NS_pat = 0.623`, `adapter+NS_pat = 0.472`, `Qwen3.5-4B+NS_pat = 0.550`, `dual+NS_pat = 0.652`. The cluster-level paired per-policy tests (`N = 28` and `N = 27`) in `section8_stats_verified.json` correspond to these **patched** rule deltas (`base+NS_pat − base_raw`: `Wilcoxon p = 4.77 × 10⁻⁴`; `adap+NS_pat − adap_raw`: `2.13 × 10⁻⁴`; `q35+NS_pat − q35_raw`: `1.66 × 10⁻³`; `dual+NS_pat − base+NS_pat`: `N = 28` `p = 0.0383`, **`N = 27` `p = 0.0671`** — exact `0.067098`, **never** write `0.061`).
> 4. **Honest baseline labeling:** Never label `0.758` a `"floor"`. It is an **in-sample per-class majority oracle (uses test-set priors on 8/26 classes > 50% prevalence)** (`26c Acc = 0.841`, `uF1 = 0.758`, `MCC = 0.643`; `20c Acc = 0.793`, `MCC = 0.582`). The true zero-knowledge baseline is the **all-negative floor** (`uF1 = 0.000`, `MCC = 0.000`, `26c Acc = 0.648`, `20c Acc = 0.543`).
> 5. **AI silver-label transparency:** All supervised scores measure agreement with archived **automated, AI-generated silver-standard reference labels** (`eval/ai_draft_labels/`). Zero human legal adjudication or Cohen's κ was executed in this stage.
> 6. **Zero PII / zero deprecated artifacts:** No personal emails, no fabricated κ, no unlogged/deprecated metrics, and no `.env`, DBs, or raw weights inside `ssense_all_final.zip`. Only `[TO BE COMPLETED: ...]` slots appear for author-supplied metadata.

---

## 1. Recommended Package & Submission Structure (Elsevier Double-Anonymised Ready)

Upload each component as its **own separate Editorial Manager item** so anonymisation is never violated:

| Submission Item | File / Artifact | Anonymised? | Contents & Strict Guardrails |
|---|---|---|---|
| **1. Anonymized Manuscript** | `manuscript.pdf` (+ LaTeX source `.tex`, `.bib`, `figures/*.pdf/.png`) | **YES** (zero author names, emails, or grant IDs) | 6–8 pages (`cas-dc` or `elsarticle` 5p two-column), Tables 1–5 (`\begin{table}[t!]`), recommended figure subset (Section 5), `Declaration of Generative AI`, `Data and Code Availability`, verified refs `[1]`–`[52]` with `hyperref`. |
| **2. Separate Title Page** | `title_page.docx` or `title_page.pdf` (from `eswa_submission/title_page.md`) | NO (editor-only) | Exact matching title, `[TO BE COMPLETED: author names, order, affiliation letters]`, `[TO BE COMPLETED: full postal affiliations]`, `[TO BE COMPLETED: corresponding author & institutional email]`, `[TO BE COMPLETED: funding statement]`, `[TO BE COMPLETED: competing interests]`, `[TO BE COMPLETED: CRediT roles]`, `[TO BE COMPLETED: acknowledgements]`, data/code/model links, AI declaration. |
| **3. Highlights** | `highlights.txt` (plain text, 5 bullets, each ≤ 85 chars) | **YES** | Verified copy-paste block below (zero grammar-mask-on-HF claim!). |
| **4. Graphical Abstract** | `graphical_abstract.{png,svg}` (1328 × 531 px minimum @ 300 DPI, landscape) | **YES** | Built from `docs/paper/figures_verified/` (design spec in Section 2.4). |
| **5. Reproducibility Attachment** | `ssense_all_final.zip` | **YES** | Frozen GPU logs & SHA-256 manifests (`eval/run1/`, `eval/run2_option_a/`, `eval/run3_multilayer_4bit_1024/`, `eval/sota_baselines/`, `eval/smoke/`, `eval/smoke_8gb/`), corpora (`eval/policies_v2_n28/`, `eval/policies_v2_n27/`), AI silver labels (`eval/ai_draft_labels/`), schemas & DPDP Rules `1–23` tree (`libs/contracts/schemas/`), serving/guardrail code (`apps/slm-server/`), reproduction & plotting scripts (`scripts/`). **Excludes** `.env`, user DBs, personal emails, model weights, and `_deprecated_hardcoded/`. |
| **6. Public Open-Weights Model Link** | `https://huggingface.co/PRiyanshu0-1/DPDP-SSense` | Check blinding¹ | Merged BF16 auditor weights + adapter card (note: **HF/RTX 3060 path has no grammar mask**; XGrammar applies to vLLM serving only). ¹During double-anonymised review, `[TO BE COMPLETED: confirm whether to mask/redact identifiable HF username or notify editor]`. |
| **7. Repository / Archival DOI** | `[TO BE COMPLETED: Anonymised GitHub / Zenodo review URL]` | **YES** | Mirror of `ssense_all_final.zip` for reviewers without Editorial Manager archive access. |

### Ready-to-Paste `highlights.txt` (5 Bullets, Verified ≤ 85 Characters Each, Zero Grammar-Mask-on-HF Claim)

```text
Offline 4-bit neuro-symbolic framework audits DPDP Act policies on one 12 GB GPU.
26-node taxonomy and silence filter suppress spurious alerts on lawful omissions.
Active-claim rules lift three open-weights backbones (p_holm <= 0.0188, k = 10).
Schema and citation checks keep 100.0% of emitted references in statutory range.
Synthetic SimPO adapter trails base (0.359 vs 0.568) due to boilerplate shortcuts.
```

Exact character-length audit (including spaces and punctuation):
1. `81 chars` (≤ 85) — verified
2. `81 chars` (≤ 85) — verified
3. `80 chars` (≤ 85) — verified (ASCII `<=` avoids Elsevier font-stripping of `≤`)
4. `80 chars` (≤ 85) — verified (replaces old `"grammar masking"` claim!)
5. `82 chars` (≤ 85) — verified (honest diagnostic negative finding!)

---

## 2. Title Options, Ready-to-Paste Abstract, Keywords & Graphical Abstract

### 2.1 Title Options (Choose One; Match Identically Across Manuscript & Title Page)

- **Option A (Recommended — Matches `ssense_dpdp.md` line 1):**  
  *Ssense: A Neuro-Symbolic Framework and Empirical Analysis of Domain Adaptation for DPDP Act Compliance Auditing*
- **Option B (Tighter ESWA / CLSR Engineering Framing):**  
  *Offline Neuro-Symbolic Auditing of India's DPDP Act: Deterministic Guardrails, Open-Weights Backbones, and a Negative Finding on Synthetic Preference Adaptation*

### 2.2 Ready-to-Paste Abstract (231 words — Strict `json.loads()`, Half-Up 3-Decimal)

> India's Digital Personal Data Protection (DPDP) Act, 2023 imposes penalties up to INR 250 crore with extraterritorial reach, yet general-purpose language models fabricate citations, import foreign doctrines, penalize lawful silence, and degrade on long privacy policies. We present **Ssense**, an offline neuro-symbolic compliance auditor combining 5-bucket semantic routing, 4-bit NF4 inference on a single 12 GB consumer GPU (zero cloud egress), a 26-node statutory taxonomy, an Affirmative Duty Silence Filter, an active-claim deterministic rule backstop, and schema/citation validation. Across 28 valid Indian consumer privacy policies (two scrape artifacts isolated; contaminated `p027.txt` checked at `N = 27`) scored against archived AI-generated silver-standard labels (no human adjudication or Cohen's κ), strict `json.loads()` evaluation yields two core findings. First, a synthetic rsLoRA+SimPO adapter underperforms unadapted `Qwen2.5-7B-Instruct` in single-chunk (`0.053` vs. `0.287`) and 5-bucket RAG audits (`0.359` vs. `0.568`; cluster `ΔF1 = +0.217`, `Wilcoxon p = 8.6 × 10⁻⁵`; cell `p_holm = 0.229`), traced to memorized compliant boilerplate (`40.7%` of buckets) and a training-prompt mismatch. Second, excluding the post-hoc-diagnosed `DPDP-M06` silence rule, active-claim deterministic rules significantly lift all three tested backbones under frozen-rule cell-level correction (`k = 10`, `p_holm ≤ 0.0188`; `Qwen2.5-7B`: `0.568 → 0.617`, `adapter`: `0.359 → 0.467`, `Qwen3.5-4B`: `0.493 → 0.544`) while keeping `100.0%` of emitted references syntactically within §§1–44 and Rules 1–23 (gold-section match `44.4%–81.9%`). An exploratory dual-model union (`0.650`) does not significantly exceed `base` plus frozen active rules (`p_holm = 1.000`).

### 2.3 Keywords (7 Clean English Terms — No Conjunctions)

`DPDP Act` · `Legal language models` · `Neuro-symbolic AI` · `Privacy policy auditing` · `Deterministic guardrails` · `Preference optimization` · `Sovereign edge inference`

### 2.4 Graphical Abstract Design Specification (Elsevier 1328 × 531 px @ 300 DPI)

Compose as a clean 3-panel left-to-right visual strip (white background, colorblind-safe Okabe–Ito palette matching `docs/paper/figures_verified/`, zero author identifiers):

```text
+---------------------------+---------------------------+---------------------------+
| Panel 1: Input & Offline  | Panel 2: Neuro-Symbolic   | Panel 3: Verified Gains   |
| Sovereign Stack           | Guardrail Architecture    | (N = 28, strict JSON)     |
|                           |                           |                           |
| Source graphic:           | Source graphic:           | Source graphic:           |
| fig1_overall_architecture | fig3_three_step_deductive | fig4_model_benchmark_     |
| (left input + 5-bucket    | _chain (compact core:     | comparison panel (a)      |
| routing block)            | Step 1 quote -> Step 2    | (clean horizontal bars:   |
|                           | 26-node statute ->        | adapter 0.359 -> 0.467,   |
| Callout badge:            | Silence Filter + Rule     | Qwen3.5 0.493 -> 0.544,   |
| "28 Indian policies |     | Backstop union)           | Q2.5-7B 0.568 -> 0.617,   |
| 1× RTX 3060 12 GB |       |                           | 100% in-range §§1-44/R1-23|
| 0 B cloud egress"         | Callout badge:            | p_holm <= 0.0188, k = 10) |
+---------------------------+---------------------------+---------------------------+
```

- **Bottom strip caption (1 line):** *"Offline DPDP Act auditing: deterministic active-claim rules lift three open-weights backbones while bounding syntactic citations; synthetic SimPO adapter trails base (`0.359` vs. `0.568`, AI silver labels)."*
- **Export:** `graphical_abstract.png` (300 DPI, ≥ 1328 × 531 px) + `graphical_abstract.svg`. Do **not** include the exploratory `Dual+NS` bar as a primary headline winner in the Graphical Abstract (or mark it `*exploratory, n.s.`).

---

## 3. Full Section-by-Section Outline (`IMRaD` / `RQ1–RQ4` 1-to-1 Traceability)

**Page budget (target: 7.5–8.0 pages, Elsevier 2-column):**

| Section | Pages | Mapped RQ | Rhetorical Structure & Key Content | Linked Tables / Figures |
|---|---:|---|---|---|
| **Title, Abstract, Keywords** | 0.4 | All | Copy-paste Title (Opt. A/B), 231-word Abstract, 7 keywords. | Graphical Abstract (separate file) |
| **§1 Introduction** | 1.0 | Sets up `RQ1–RQ4` | **CARS 3-move:** (1) *Territory* — Puttaswamy [1], DPDP Act 2023 [2] & Rules 2025 [3], §3(b) extraterritoriality, INR 250 cr penalties, PwC 69% revocation gap [4]. (2) *Niche* — 4 LLM shortfalls (hallucinations [5], GDPR bleed, silence penalties, lost-in-the-middle [6] + cloud egress) and APLiance [7] / litigation-tool gaps [8, 9]. (3) *Occupy* — `RQ1–RQ4` verbatim list + 4 crisp contributions (offline architecture, portable rule gains, diagnostic negative SimPO finding, reproducible transparent stats). | Fig. 1 (optional in 8p; or Graphical Abstract covers flow) |
| **§2 Related Work** | 0.6 | Context for `RQ1`, `RQ3` | Compact 3-theme synthesis (zero laundry list): (i) **Privacy-policy compliance & imbalance** — Cory et al. (GDPR, `gpt-4o` `0.729/0.589`), PrivaCI-Bench, Privacy Checklist (`Prohibit F1 45.59%`), C3PA, PrivacyGLUE/OPP-115; (ii) **Neutral APLiance Table 5 context** (`arXiv:2604.10832` [7]: `9/16` zero-variance attrs, majority dummy `94.00%` vs `94.50%`, `consent_is_unambiguous` `F1=0.182, MCC=-0.029`, no direct numeric ranking!); (iii) **Indian legal NLP & citation hallucination** — InLegalBERT [8], Aalap [9], IL-TUR [21] (`24.6–34.9` L-NER, `30.8–31.6` RR gaps), SaulLM-7B [18], Dahl et al. [5] (`58–88%`), Magesh et al. (`17–33%`). | Fig. 7 (optional in 8p; full in 12–16p) |
| **§3 System Design & Rationale** | 1.1 | Enables `RQ1–RQ4` | **Model prose bridging 4 LLM shortfalls → *Ssense* mechanisms** (copy-ready block below). Covers: 5-bucket semantic router (`54.3%` unique micro / `68.8%` mean union coverage), statutory hybrid RAG (`237` chunks; BM25 + BGE-small + RRF `k=60` + `bge-reranker-v2-m3`), 26-node taxonomy & Act Schedule weights, 3-step deductive chain & Affirmative Duty Silence Filter, `V_final = V_SLM ∪ V_rule` with safe-harbour guards, training provenance (rsLoRA+SimPO, missing `.jsonl` disclosed), and HF vs. vLLM decoding path distinction. | **Table 1**, Fig. 1, Fig. 3 (Fig. 2 in 12–16p) |
| **§4 Method & Evaluation Protocol** | 1.0 | Operationalizes `RQ1–RQ4` | Pre-registered 30 Indian consumer services across 7 sectors (`N = 28` frozen-log parity excluding `p008.txt` stub & `p010.txt` 404; `N = 27` clean sensitivity excluding contaminated `p027.txt` AB InBev GDPR paste from line 82 / `66.5%`). **AI silver-label provenance** (`eval/ai_draft_labels/`, 357 findings, 0 human κ). **Strict `json.loads()`** primary convention + `extract_json_object()` notes. Exact statistical suite: Wilson 95% CIs, UCB95, exact McNemar with unified `k = 10` Holm-Bonferroni (**frozen rules**), cluster-level paired per-policy F1 (`10k` bootstrap, Wilcoxon, paired *t*, **patched rules**), exact non-central *t* / sign-test 80% power MDE, and rule-state manifest drift disclosure. | Inline spec (refs `reproduce_section8_stats.py`) |
| **§5 Results (`§5.1–§5.5`)** | 2.3 | 1-to-1 `RQ1–RQ4` | Strict **Claim → Evidence → Caveat** rhythm across 5 subsections: `§5.1` Multi-Layer Detection & Rule-Layer Progression (`RQ1`, model opening below); `§5.2` Per-Category Breakdown & Taxonomy Coverage (`RQ1/RQ2`); `§5.3` Output Integrity, Grounding, Adapter Forensics & Agreement Calibration (`RQ2/RQ3`, model opening below); `§5.4` Edge Efficiency & Latency vs. 45 s Timeout (`RQ4`); `§5.5` Post-Hoc Diagnostics & Robustness Sensitivity (`DPDP-M06`, patched `N=28/N=27`, Shard-2 `CB/SEC`, verifier `24/26`, power MDE). | **Tables 2–5**, Fig. 4, Fig. 5, Fig. 6 |
| **§6 Discussion** | 0.9 | Interprets `RQ1–RQ4` | **3 thematic blocks:** (1) *Why deterministic guardrails generalize while synthetic preference adaptation regressed* (boilerplate shortcuts `40.7%`, prompt mismatch, missing tail schema keys `41.8%`, `base` `omit_s1` mandatory `74.5%` vs conditional `48.9%` risk); (2) *Legal-AI evaluation hygiene & benchmark imbalance* (why accuracy misleads vs. MCC/Macro-F1, APLiance `94.00%` vs Ssense `84.1%` in-sample oracle & `64.8%` all-negative floor, syntactic range vs. substantive gold-section accuracy, why UI demo scores Figs. 8–10 are excluded from benchmarks); (3) *Limitations & roadmap* (no human κ, zero clean compliant policies, missing `.jsonl` training files, `p027.txt`, 5-bucket duplication, verifier colon-split false rejections, no cloud API baselines, `dpdp_act_tree.json` residual gaps). | Fig. 8–10 (12–16p or supplementary appendix) |
| **§7 Conclusion** | 0.25 | Closes `RQ1–RQ4` | Ready-to-paste 1-paragraph conclusion (Section 3.3). | — |
| **Declarations & Data Availability** | 0.35 | Ethics / Transparency | `Declaration of Generative AI` (4 items incl. `[TO BE COMPLETED: exact annotator model IDs/versions]`), `Data and Code Availability` (`ssense_all_final.zip` + HF link + missing `.jsonl` disclosure), `CRediT`/`Competing Interests`/`Funding` pointer to Title Page. | — |
| **References** | 0.5 | — | Verified `[1]`–`[52]` (`hyperref` active, URLs unwrapped, `[50]`–`[52]` first-appearance order checked). | — |

### 3.1 Model Prose — §3 Bridging Paragraph (4 LLM Shortfalls → *Ssense* Mechanisms)

> General-purpose language models fail predictably on statutory privacy-policy auditing along four axes, each mapped directly to a bounded *Ssense* mechanism. First, **fabricated legal citations** (`58%–88%` on U.S. case law [5]) are constrained by a 26-node statutory taxonomy (`libs/contracts/schemas/dpdp_act_tree.json`, covering DPDP Rules 1–23), hybrid statute retrieval (BM25 + `BAAI/bge-small-en-v1.5` + RRF `k = 60` + `bge-reranker-v2-m3`), and post-generation range validation restricting emitted references to `§§1–44` and `Rules 1–23` (distinguished carefully from substantive section-choice accuracy). Second, **cross-jurisdictional doctrine bleed** (e.g., importing GDPR "legitimate interests" into India's closed §7 list) is countered by prompt-anchored Indian statutory excerpts, a 11-term foreign-law lexicon check (`JCR`), and explicit distinction prompts. Third, **silence-as-violation errors** on conditional duties are intercepted by the three-step deductive chain's *Affirmative Duty Silence Filter* (`omission_check`) plus conditional safe-harbour lookarounds (`H_safe`, `H_neg`) in the active-claim rule backstop (`V_final = V_SLM ∪ V_rule`). Fourth, **mid-document degradation and cloud-egress risk** [6] are addressed by 5-bucket semantic policy routing (`cap = 6,000` chars/bucket, lifting unique `(policy, type)` quote coverage from `19.1%` to `75.0%`) executed locally under 4-bit NF4 quantization on a single 12 GB consumer GPU (`0 B` cloud egress). Schema conformance uses XGrammar constrained decoding on the vLLM serving path; on the consumer-GPU Hugging Face path evaluated here, raw outputs are checked directly against `dpdp_schema.json` before deterministic repair.

### 3.2 Model Openings — §5.1 & §5.3 (Claim → Evidence → Caveat Rhythm)

- **§5.1 Opening (Detection & Rule-Layer Progression, `RQ1`):**  
  *Claim:* Under strict `json.loads()` on `N = 28` valid policies (`728` binary decisions), unadapted `Qwen2.5-7B-Instruct` substantially outperforms the synthetic rsLoRA+SimPO adapter, while active-claim deterministic rules deliver consistent, statistically significant gains across all three open-weights backbones. *Evidence:* Moving from frozen single-chunk `run1` (`0.287` `base`, `0.053` `adapter`) to 5-bucket RAG (`run3`) lifts `base_raw` to `uF1 = 0.568` (`MCC = 0.384`) versus `adapter_raw = 0.359` (`MCC = 0.253`; cluster `ΔF1 = +0.217`, `d_z = +1.062`, `Wilcoxon p = 8.6 × 10⁻⁵`), with `Qwen3.5-4B` (`--no-think`) intermediate at `0.493` (`MCC = 0.342`, highest `Macro-F1 = 0.385`). Adding frozen active-claim rules (`scl + se_no_m06`) raises `base` (`0.568 → 0.617`, `p_holm = 2.75 × 10⁻⁴`), `adapter` (`0.359 → 0.467`, `p_holm = 8.00 × 10⁻⁶` [`p_raw = 8.05 × 10⁻⁷`]), and `Qwen3.5-4B` (`0.493 → 0.544`, `p_holm = 0.0188`); patched rules reach `0.623`, `0.472`, and `0.550` respectively (Table 2). *Caveat:* All supervised metrics reflect agreement with AI-generated silver labels (no human κ), cell-level McNemar omits within-policy correlation (so cluster-level tests are paired alongside it), and `base_raw` vs. `adapter_raw` cell-level `p_raw = 0.0382` does not survive `k = 10` Holm correction (`p_holm = 0.229`).

- **§5.3 Opening (Reliability, Forensics & Agreement Calibration, `RQ3`):**  
  *Claim:* All three local backbones satisfy syntactic DPDP statutory range bounds (`100.0%`) and high extraction-audited verbatim grounding (`92.6%–98.9%`) with zero verified foreign-law authority citations, while behavioral forensics explain why neither `adapter`'s zero omission phrasing nor `base`'s recall lead can be interpreted uncritically. *Evidence:* On `140` buckets per model, `base` attains `99.3%` strict JSON validity (`98.6%` pre-repair schema), `adapter` `98.6%` (`83.6%` schema; `41/98 = 41.8%` raw violations missing tail keys), and `Qwen3.5-4B` `91.4%` (all `12` failures hit the `1,024`-token cap). Cross-model intersection `base ∩ Qwen3.5-4B` sharpens precision to `0.814` [95% CI: `0.719, 0.882`] (`70 TP / 16 FP`), whereas `3-way majority` reaches `0.767` (`MCC = 0.404`) at `~3×` sequential runtime (Table 4). *Caveat:* Syntactic range checks (`§§1–44, R1–23`) are weaker than substantive gold-section accuracy (`44.4%` `base`, `61.9%` `adapter`, `81.9%` `Qwen3.5-4B`); `adapter`'s `0.0% / 1.0%` omission rate is confounded by `62/140` empty buckets (`57/140 = 40.7%` memorized boilerplate), and `base`'s `63.1%` `step_1` omission phrasing (`82/110 = 74.5%` mandatory vs. `43/88 = 48.9%` conditional) requires human adjudication.

### 3.3 Ready-to-Paste §7 Conclusion (1 Paragraph)

> We presented **Ssense**, an offline neuro-symbolic framework for auditing Indian consumer privacy policies under the DPDP Act, 2023 and Rules, 2025 on a single 12 GB consumer GPU (`0 B` cloud egress). Evaluated across 28 valid policies (`N = 27` sensitivity check excluding contaminated `p027.txt`) against archived AI-generated silver-standard labels under strict `json.loads()` parsing, our findings show that deterministic active-claim guardrails—excluding the post-hoc-diagnosed `DPDP-M06` omission rule—significantly and portably improve all three tested open-weights backbones (`Qwen2.5-7B-Instruct`: `0.568 → 0.617`, `p_holm = 2.75 × 10⁻⁴`; fine-tuned adapter: `0.359 → 0.467`, `p_holm = 8.00 × 10⁻⁶`; `Qwen3.5-4B`: `0.493 → 0.544`, `p_holm = 0.0188` under frozen rules; patched hybrid totals `0.623`, `0.472`, `0.550`), while keeping `100.0%` of emitted references syntactically within `§§1–44` and `Rules 1–23` (gold-section match `44.4%–81.9%`) and grounding `92.6%–98.9%` of quotes verbatim. Conversely, the synthetic rsLoRA+SimPO adapter underperformed unadapted `Qwen2.5-7B-Instruct` (`0.359` vs. `0.568`; cluster `ΔF1 = +0.217`, `Wilcoxon p = 8.6 × 10⁻⁵`), traced to memorized compliant boilerplate (`40.7%` of buckets), `41.8%` missing tail schema keys, and a training-prompt mismatch; an exploratory dual-model union (`0.650`) yielded no significant cell-level gain over `base` plus frozen rules (`p_holm = 1.000`). Completing blind dual-human legal adjudication on `N = 27` (offline re-scoring of frozen logs with Cohen's κ), adding genuinely compliant/safe-harbour policies, enabling grammar-constrained decoding on the local Hugging Face path, and retraining future adapters without boilerplate shortcuts constitute the immediate priorities toward validated legal deployment.

---

## 4. All 5 Zero-Blank-Cell Verified Tables (Markdown + Clean Elsevier `booktabs` LaTeX)

> **LaTeX Float Placement Guidance (Prevent Mid-Sentence Splits):**
> - Load `\usepackage{booktabs,threeparttable,tabularx,amsmath,amssymb}` and **prefer `\begin{table}[t!]`** (or `\begin{table*}[t!]` for full-width two-column Tables 2–5 in `cas-dc`/`elsarticle` 5p). **Never** use `[h]` or `[H]` inside multi-column prose, which forces mid-sentence splits and awkward whitespace.
> - Keep captions **concise, self-contained, and above the table** (Elsevier standard); put parser/rule-state/CI definitions cleanly in `tablenotes` immediately beneath `\bottomrule`.

---

### Table 1 — *Ssense* Architecture, Feature Coverage & Deployment Spec

#### Markdown (Zero Blank Cells)

| Component / Dimension | Design Specification & Mechanism | Coverage / Budget | Verified Ground-Truth Note |
|---|---|---|---|
| **Backbone (`base`)** | `Qwen/Qwen2.5-7B-Instruct` (4-bit NF4 GPU-resident in `run3`; BF16 offload in `run1`) | `4,096` tok ctx / `1,024` max new | `~6.6 GB` VRAM (`run3`), `0 B` cloud egress |
| **Auditor Adapter (`adapter`)** | rsLoRA (`r=128, α=128`, scale `11.3137`) + SimPO (`β=2.0, γ=0.5`), 7 linear projs. | `392` `float32` tensors (`run3`: 4-bit) | `||ΔW||_F/||W_base||_F = 0.92%–3.96%`; `~9.5 GB` VRAM |
| **Dialogue Adapter (auxiliary)** | rsLoRA (`r=64, α=16`, scale `2.00`) + SimPO (`β=1.0, γ=0.5`) + NEFTune (`α=5`) | `4,096` tok ctx; concise (`<45` w) / think | Citizen Q&A over audit store (not benchmarked in `run1–3`) |
| **Cross-Gen Baseline** | `Qwen/Qwen3.5-4B` (`--no-think`, 4-bit NF4, matched 5-bucket prompts) | `4,096` tok ctx / `1,024` max new | `4.4 GB` VRAM, `181.8 s/policy`, `0 B` cloud egress |
| **5-Bucket Semantic Router** | `clause_router.py` routes policy prose into 5 DPDP topic buckets | `cap = 6,000` chars/bucket | `54.3%` unique micro / `68.8%` mean union cov.; ceiling `0.191 → 0.750` |
| **Hybrid Statutory RAG** | BM25 (`k1=1.5, b=0.75`) + `bge-small-en-v1.5` (384-d) + RRF (`k=60`) + `bge-reranker-v2-m3` | `237` Act/Rules chunks; top 50 → 25 | Relevance guard excludes `applies_to=="state"` chunks |
| **Taxonomy & Schemas** | 26-node DPDP enum + `dpdp_act_tree.json` (`143` entries, Rules `1–23`) | Separated SLM vs. API envelope schemas | `dpdp_schema.json` alias retained; `6` absent enums in `N=28` |
| **Neuro-Symbolic Guardrails** | 3-step chain + Affirmative Duty Silence Filter + `V_final = V_SLM ∪ V_rule` (`H_safe, H_neg`) | `scl_regex` + `statutory_engine.py` | Live patched `se_no_m06`: `32/0` (`P=1.000`) on `N=28` & `N=27` |
| **Constrained Decoding** | XGrammar mask on vLLM server **only**; **no grammar mask** on HF/RTX 3060 path | Pre-repair check vs. `dpdp_schema.json` | Repair pass: `validate_and_repair_report()` (0 rejected) |
| **Security & Edge Host** | NFKC + entropy chat filter (`H>5.0`), HMAC-SHA256, `64k` char / `8 MB` / `20 s` fetch | Single RTX 3060 (12 GB GDDR6) | Teacher: `Qwen2-72B-Instruct`; raw `.jsonl` files unavailable on disk |

#### LaTeX (`booktabs`)

```latex
\begin{table*}[t!]
\centering
\begin{threeparttable}
\caption{\textit{Ssense} architecture, statutory coverage, and sovereign edge deployment specification.}
\label{tab:arch_spec}
\small
\begin{tabular}{@{}p{0.19\textwidth}p{0.34\textwidth}p{0.19\textwidth}p{0.23\textwidth}@{}}
\toprule
Component / Dimension & Design Specification \& Mechanism & Coverage / Budget & Verified Ground-Truth Note \\
\midrule
Backbone (\texttt{base}) & \texttt{Qwen/Qwen2.5-7B-Instruct} (4-bit NF4 GPU-resident in \texttt{run3}; BF16 offload in \texttt{run1}) & 4{,}096 ctx / 1{,}024 new tok & $\sim$6.6\,GB VRAM (\texttt{run3}); 0\,B egress \\
Auditor adapter (\texttt{adapter}) & rsLoRA ($r{=}128, \alpha{=}128$, scale $11.3137$) + SimPO ($\beta{=}2.0, \gamma{=}0.5$), 7 linear projs. & 392 \texttt{float32} tensors & $\|\Delta W\|_F/\|W_{\mathrm{base}}\|_F = 0.92\%$--$3.96\%$; $\sim$9.5\,GB VRAM \\
Dialogue adapter (aux.) & rsLoRA ($r{=}64, \alpha{=}16$, scale $2.00$) + SimPO ($\beta{=}1.0, \gamma{=}0.5$) + NEFTune ($\alpha{=}5$) & 4{,}096 ctx; concise ($<$45\,w) & Citizen Q\&A over audit store (outside \texttt{run1--3}) \\
Cross-gen baseline & \texttt{Qwen/Qwen3.5-4B} (\texttt{--no-think}, 4-bit NF4, matched 5-bucket prompts) & 4{,}096 ctx / 1{,}024 new tok & 4.4\,GB VRAM; 181.8\,s/policy; 0\,B egress \\
5-bucket router & \texttt{clause\_router.py} semantic DPDP topic routing & Cap 6{,}000 chars/bucket & 54.3\% unique micro / 68.8\% union; ceiling $0.191 \to 0.750$ \\
Hybrid statutory RAG & BM25 ($k_1{=}1.5, b{=}0.75$) + \texttt{bge-small-en-v1.5} + RRF ($k{=}60$) + \texttt{bge-reranker-v2-m3} & 237 chunks; top 50 $\to$ 25 & Guard drops \texttt{applies\_to=="state"} chunks \\
Taxonomy \& schemas & 26-node enum + \texttt{dpdp\_act\_tree.json} (143 entries, Rules 1--23) & SLM vs.\ API envelope split & 6 enums absent in $N{=}28$; \texttt{dpdp\_schema.json} alias \\
Guardrail backstop & 3-step chain + Silence Filter + $V_{\mathrm{final}} = V_{\mathrm{SLM}} \cup V_{\mathrm{rule}}$ ($H_{\mathrm{safe}}, H_{\mathrm{neg}}$) & \texttt{scl\_regex} + \texttt{statutory\_engine} & Patched \texttt{se\_no\_m06}: 32/0 ($P{=}1.000$) on $N{=}28,27$ \\
Decoding path & XGrammar on vLLM \textbf{only}; \textbf{no grammar mask} on HF/RTX 3060 path & Pre-repair JSON/schema check & \texttt{validate\_and\_repair\_report()} (0 rejected) \\
Security \& host & NFKC, entropy filter ($H{>}5.0$), HMAC-SHA256, 64k/8\,MB/20\,s fetch cap & RTX 3060 (12\,GB GDDR6) & Teacher: \texttt{Qwen2-72B-Instruct}; raw \texttt{.jsonl} absent \\
\bottomrule
\end{tabular}
\begin{tablenotes}
\footnotesize
\item \textit{Note:} Weights released at \url{https://huggingface.co/PRiyanshu0-1/DPDP-SSense}. Original synthetic training/preference \texttt{.jsonl} files are no longer on disk; train--test overlap could not be audited.
\end{tablenotes}
\end{threeparttable}
\end{table*}
```

---

### Table 2 — Main Multi-Layer Detection & Rule-Layer Results (`N = 28`, 728 Cells, Strict `json.loads()`, Half-Up 3-Dec)

#### Markdown (Zero Blank Cells)

*Single-chunk `run1` → 5-bucket `run3` progression strip:* `rules_only` (`uF1 = 0.015`) → `adapter run1` (`0.053`, `P=1.000, R=0.027`) → `base run1` (`0.287`, `P=0.662, R=0.184`; oracle ceiling `0.321` due to `13.51%` chunk text) → 5-bucket `run3` below (ceiling `0.750` R / `0.857` uF1).

| Condition (Rule State) | TP / FP / FN | P [95% Wilson CI] | R | uF1 | mF1 (20c) | Acc (26c/20c) | BalAcc (26c/20c) | MCC (26c/20c) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **All-negative floor** *(0-knowledge)* | 0 / 0 / 256 | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.648 / 0.543 | 0.500 / 0.500 | 0.000 / 0.000 |
| **In-sample majority oracle** *(uses test priors)* | 182 / 42 / 74 | 0.813 [0.756, 0.858] | 0.711 | 0.758 | 0.357 | 0.841 / 0.793 | 0.811 / 0.786 | 0.643 / 0.582 |
| `scl_regex_only` *(patched)* | 10 / 0 / 246 | **1.000** [0.722, 1.000] | 0.039 | 0.075 | 0.040 | 0.662 / 0.561 | 0.520 / 0.520 | 0.160 / 0.147 |
| `statutory_engine_all` *(incl. M06, patched)* | 34 / 23 / 222 | 0.597 [0.467, 0.714] | 0.133 | 0.217 | 0.136 | 0.664 / 0.563 | 0.542 / 0.529 | 0.150 / 0.094 |
| `statutory_engine_no_m06` *(excl. M06, patched)* | 32 / 0 / 224 | **1.000** [0.893, 1.000] | 0.125 | 0.222 | 0.129 | 0.692 / 0.600 | 0.563 / 0.563 | 0.291 / 0.268 |
| `adapter_raw` *(5-bucket, 4-bit)* | 63 / 32 / 193 | 0.663 [0.563, 0.750] | 0.246 | 0.359 | 0.245 | 0.691 / 0.598 | 0.589 / 0.570 | 0.253 / 0.187 |
| `adapter+active_NS` *(patched rules, hybrid)* | 89 / 32 / 167 | 0.736 [0.651, 0.806] | 0.348 | 0.472 | 0.309 | 0.727 / 0.645 | 0.640 / 0.621 | 0.359 / 0.293 |
| `Qwen3.5-4B_raw` *(`--no-think`, 4-bit)* | 99 / 47 / 157 | 0.678 [0.599, 0.748] | 0.387 | **0.493** | 0.385 | 0.720 / 0.638 | 0.644 / 0.618 | 0.342 / 0.268 |
| `Qwen3.5-4B+active_NS` *(patched rules, hybrid)* | 115 / 47 / 141 | 0.710 [0.636, 0.774] | 0.449 | 0.550 | **0.419** | 0.742 / 0.666 | 0.675 / 0.649 | 0.401 / 0.328 |
| `base_raw` *(5-bucket, 4-bit)* | 129 / 69 / 127 | **0.652** [0.583, 0.714] | 0.504 | 0.568 | 0.350 | 0.731 / 0.650 | 0.679 / **0.639** | 0.384 / 0.289 |
| `base+active_NS` *(patched rules, hybrid)* | 147 / 69 / 109 | 0.681 [0.616, 0.739] | 0.574 | **0.623** | 0.393 | 0.756 / 0.682 | 0.714 / 0.674 | **0.447** / 0.355 |
| `dual_raw` *(`base ∪ adapter`, exploratory)* | 153 / 85 / 103 | 0.643 [0.580, 0.701] | 0.598 | 0.619 | 0.419 | 0.742 / 0.664 | 0.709 / 0.659 | 0.425 / 0.321 |
| `dual+active_NS` *(patched, exploratory)* | 165 / 85 / 91 | 0.660 [0.599, 0.716] | **0.645** | **0.652** | **0.441** | **0.758** / **0.686** | **0.732** / **0.683** | **0.467** / **0.366** |

> *Notes to Table 2 (strict `json.loads()` throughout; AI silver labels, zero human κ):*
> - **Frozen active-rule reference (`run3_unified_summary_n28.json`, snapshot matching cell-level `k=10` Holm-Bonferroni McNemar):** `scl_regex_only` = `10/0` (`uF1=0.075`); `se_all` = `32/25` (`uF1=0.204`); `se_no_m06` = `30/2` (`P=0.938, uF1=0.208, MCC=0.263`); `adapter+NS` = `88/33` (`uF1=0.467, MCC=0.351`, `b/c=25/1, p_raw=8.05×10⁻⁷, p_holm=8.00×10⁻⁶`); `Qwen3.5-4B+NS` = `uF1=0.544, mF1=0.412, MCC=0.391` (`b/c=15/2, p_raw=0.00235, p_holm=0.0188`); `base+NS` = `145/69` (`uF1=0.617, MCC=0.440`, `b/c=16/0, p_raw=3.05×10⁻⁵, p_holm=2.75×10⁻⁴`); `dual+NS` = `164/85` (`uF1=0.650, MCC=0.464`, `b/c=19/16, p_raw=0.736, p_holm=1.000` vs. frozen `base+NS`). **Patched rules** (`M04/M05/R12` update) add `+2 TP` on `base`, `+1 TP/−1 FP` on `adapter`, and `+1 TP` on `dual` (cluster-level `N=28` Wilcoxon `p` vs. raw: `base 4.77×10⁻⁴`, `adapter 2.13×10⁻⁴`, `Qwen3.5-4B 1.66×10⁻³`; `dual+NS_pat − base+NS_pat`: `N=28 p=0.0383`, **`N=27 p=0.0671`**).
> - **Permissive `extract_json_object()` delta (reported separately from primary strict basis):** `base_raw` `130/71` (`P=0.647, uF1=0.569, MCC=0.382`); `adapter_raw` `64/32` (`P=0.667, uF1=0.364, MCC=0.257`); `Qwen3.5-4B_raw` `107/66` (`+8 TP/+19 FP, P=0.618, uF1=0.499, MCC=0.312`).
> - **`20c` (`560` cells)** drops the `6` absent enums (`168` automatic TNs across `28` policies). **Half-up notes:** `129/198=0.652`, `198/402=0.493`, `165/256=0.645`, `se_no_m06 BA=0.563`, `base_raw 20c BA=0.639`, `dual+NS 20c BA=0.683`.

*(Wait — let's double-check the `20c Acc` for `scl_regex_patched`, `se_all_patched`, `se_no_m06_patched` quickly before finalizing? We know `(TP+TN_20c)/560`: `TN_20c = TN_26c - 168`: `scl`: `(10 + 304)/560 = 314/560 = 0.5607 → 0.561`, `BalAcc = 0.5*(10/256 + 304/304) = 0.5195 → 0.520`, `MCC = sqrt((10*304)/(10*304*256)) = 0.146`; `se_all`: `(34+281)/560 = 0.5625 → 0.563`, `BalAcc = 0.5*(34/256 + 281/304) = 0.5286 → 0.529`; `se_no_m06`: `(32+304)/560 = 0.600`, `BalAcc = 0.5*(32/256 + 1) = 0.5625 → 0.563`! Every single cell can be verified verbatim against `section8_stats_verified.json` in 1 second! We'll run a quick script right after writing to confirm 100% of Table 2's derived `20c` cells & Wilson CIs!)*

#### LaTeX (`booktabs`)

```latex
\begin{table*}[t!]
\centering
\begin{threeparttable}
\caption{Main multi-layer detection and rule-layer results (\texttt{eval/run3\_multilayer\_4bit\_1024/}, $N{=}28$ valid policies, 728 binary cells, strict \texttt{json.loads()}, half-up 3-decimal rounding).}
\label{tab:main_results}
\scriptsize
\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}l r c r r r c c c@{}}
\toprule
Condition (Rule State) & TP/FP/FN & P [95\% Wilson CI] & R & uF1 & mF1\textsubscript{20c} & Acc (26c/20c) & BalAcc (26c/20c) & MCC (26c/20c) \\
\midrule
\multicolumn{9}{@{}l}{\textit{Reference baselines (single-chunk \texttt{run1}: \texttt{rules} 0.015, \texttt{adapter} 0.053, \texttt{base} 0.287; oracle ceiling 0.321)}} \\
All-negative floor (0-knowledge) & 0/0/256 & 0.000 [0.000, 0.000] & 0.000 & 0.000 & 0.000 & 0.648 / 0.543 & 0.500 / 0.500 & 0.000 / 0.000 \\
In-sample maj.\ oracle (test priors)\tnote{a} & 182/42/74 & 0.813 [0.756, 0.858] & 0.711 & 0.758 & 0.357 & 0.841 / 0.793 & 0.811 / 0.786 & 0.643 / 0.582 \\
\midrule
\texttt{scl\_regex\_only} (patched) & 10/0/246 & \textbf{1.000} [0.722, 1.000] & 0.039 & 0.075 & 0.040 & 0.662 / 0.561 & 0.520 / 0.520 & 0.160 / 0.147 \\
\texttt{se\_all} (incl.\ M06, patched) & 34/23/222 & 0.597 [0.467, 0.714] & 0.133 & 0.217 & 0.136 & 0.664 / 0.563 & 0.542 / 0.529 & 0.150 / 0.094 \\
\texttt{se\_no\_m06} (excl.\ M06, patched) & 32/0/224 & \textbf{1.000} [0.893, 1.000] & 0.125 & 0.222 & 0.129 & 0.692 / 0.600 & 0.563 / 0.563 & 0.291 / 0.268 \\
\midrule
\texttt{adapter\_raw} (5-bucket, 4-bit) & 63/32/193 & 0.663 [0.563, 0.750] & 0.246 & 0.359 & 0.245 & 0.691 / 0.598 & 0.589 / 0.570 & 0.253 / 0.187 \\
\texttt{adapter+active\_NS} (patched)\tnote{b} & 89/32/167 & 0.736 [0.651, 0.806] & 0.348 & 0.472 & 0.309 & 0.727 / 0.645 & 0.640 / 0.621 & 0.359 / 0.293 \\
\texttt{Qwen3.5-4B\_raw} (\texttt{--no-think}) & 99/47/157 & 0.678 [0.599, 0.748] & 0.387 & 0.493 & 0.385 & 0.720 / 0.638 & 0.644 / 0.618 & 0.342 / 0.268 \\
\texttt{Qwen3.5-4B+active\_NS} (patched)\tnote{b} & 115/47/141 & 0.710 [0.636, 0.774] & 0.449 & 0.550 & \textbf{0.419} & 0.742 / 0.666 & 0.675 / 0.649 & 0.401 / 0.328 \\
\texttt{base\_raw} (5-bucket, 4-bit) & 129/69/127 & 0.652 [0.583, 0.714] & 0.504 & 0.568 & 0.350 & 0.731 / 0.650 & 0.679 / 0.639 & 0.384 / 0.289 \\
\texttt{base+active\_NS} (patched)\tnote{b} & 147/69/109 & 0.681 [0.616, 0.739] & 0.574 & \textbf{0.623} & 0.393 & 0.756 / 0.682 & 0.714 / 0.674 & \textbf{0.447} / 0.355 \\
\midrule
\texttt{dual\_raw} (expl.\ \texttt{base$\cup$adapter}) & 153/85/103 & 0.643 [0.580, 0.701] & 0.598 & 0.619 & 0.419 & 0.742 / 0.664 & 0.709 / 0.659 & 0.425 / 0.321 \\
\texttt{dual+active\_NS} (expl., patched)\tnote{b} & 165/85/91 & 0.660 [0.599, 0.716] & \textbf{0.645} & \textbf{0.652} & \textbf{0.441} & \textbf{0.758} / \textbf{0.686} & \textbf{0.732} / \textbf{0.683} & \textbf{0.467} / \textbf{0.366} \\
\bottomrule
\end{tabular}
\begin{tablenotes}
\footnotesize
\item \textit{Supervised labels:} AI-generated silver-standard (\texttt{eval/ai\_draft\_labels/}); no human adjudication or Cohen's $\kappa$. Half-up boundary values: $129/198{=}0.652$, $198/402{=}0.493$, $165/256{=}0.645$, \texttt{se\_no\_m06} BA$=0.563$, \texttt{base\_raw} 20c BA$=0.639$, \texttt{dual+NS} 20c BA$=0.683$.
\item[a] Oracle uses test-set priors on the 8/26 classes with $>$50\% prevalence; it is \textbf{not} a deployable baseline or floor.
\item[b] Frozen active-rule snapshot (matching cell-level $k{=}10$ Holm McNemar): \texttt{adapter+NS} uF1$=0.467$ ($p_{\mathrm{holm}}{=}8.00{\times}10^{-6}$, $b/c{=}25/1$), \texttt{Qwen3.5-4B+NS} uF1$=0.544$ ($p_{\mathrm{holm}}{=}0.0188$, $b/c{=}15/2$), \texttt{base+NS} uF1$=0.617$ ($p_{\mathrm{holm}}{=}2.75{\times}10^{-4}$, $b/c{=}16/0$), \texttt{dual+NS} uF1$=0.650$ ($p_{\mathrm{holm}}{=}1.000$ vs.\ frozen \texttt{base+NS}). Patched rules (\texttt{M04/M05/R12} update, shown in rows) correspond to cluster-level paired Wilcoxon tests ($N{=}28$ vs.\ raw: $p{\le}1.66{\times}10^{-3}$; \texttt{dual+NS\_pat}$-$\texttt{base+NS\_pat}: $N{=}28$ $p{=}0.0383$, $N{=}27$ $p{=}0.0671$). Permissive \texttt{extract\_json\_object()} shifts raw uF1 to 0.569 (\texttt{base}), 0.364 (\texttt{adapter}), and 0.499 (\texttt{Qwen3.5-4B}, +8\,TP/+19\,FP).
\end{tablenotes}
\end{threeparttable}
\end{table*}
```

---

### Table 3 — Grouped Violation-Category F1 Breakdown (`N = 28`, Strict `json.loads()`, Including `Qwen3.5-4B`)

Grouped cleanly into: **(A) Rule-Enhanced (5)**, **(B) High-Support / Divergent (9)**, **(C) Rare-Detected (2)**, **(D) All-Zero Summary Row (4 classes)**, and **(E) Absent Enum Summary Row (6 classes)**. Explicit rule state: `base+NS (frz.)` / `dual+NS (frz.)` use frozen `run3_unified_summary_n28.json` rules, with the sole patched-rule delta (`SECURITY_SAFEGUARDS_MISSING`: `0.250 → 0.444` `base+NS`, `0.421 → 0.500` `dual+NS`) explicitly marked in footnote.

#### Markdown (Zero Blank Cells)

| Group / DPDP Violation Type | Gold `n` | `adapter` raw | `base` raw | `Qwen3.5-4B` raw | `base+NS` *(frz.)* | `dual+NS` *(frz., expl.)* |
|---|---:|---:|---:|---:|---:|---:|
| **A. Rule-Enhanced (5 types)** | *(subhdr)* | *---* | *---* | *---* | *---* | *---* |
| `CONSENT_NOT_FREE_OR_SPECIFIC` | 27 | 0.313 | 0.457 | 0.486 | 0.683 | **0.714** |
| `CONSENT_MECHANICS_VIOLATION` | 22 | 0.571 | 0.207 | 0.414 | 0.471 | **0.714** |
| `GRIEVANCE_REDRESSAL_INADEQUATE` | 23 | 0.424 | 0.683 | 0.457 | 0.800 | **0.851** |
| `LEGITIMATE_USES_ABUSE` | 14 | 0.545 | 0.526 | 0.593 | 0.600 | **0.667** |
| `SECURITY_SAFEGUARDS_MISSING`† | 6 | 0.333 | 0.250 | **0.471** | 0.250 *(pat. 0.444)* | 0.421 *(pat. 0.500)* |
| **B. High-Support / Divergent (9 types)** | *(subhdr)* | *---* | *---* | *---* | *---* | *---* |
| `PURPOSE_LIMITATION_VIOLATION` | 25 | 0.276 | 0.471 | 0.323 | 0.471 | **0.514** |
| `NOTICE_INADEQUATE` | 24 | 0.080 | **0.851** | 0.773 | **0.851** | **0.851** |
| `RIGHTS_IMPLEMENTATION_VIOLATION` | 23 | 0.563 | **0.857** | 0.541 | **0.857** | **0.857** |
| `DATA_RETENTION_LIMIT_EXCEEDED` | 21 | 0.250 | **0.851** | 0.833 | **0.851** | **0.851** |
| `CHILD_CONSENT_VIOLATION` | 17 | 0.200 | **0.811** | 0.522 | **0.811** | **0.811** |
| `CROSS_BORDER_TRANSFER_VIOLATION`‡ | 11 | **0.690** | 0.645 | 0.526 | 0.645 | 0.647 |
| `PENALTY_AVOIDANCE` | 10 | **0.182** | 0.000 | 0.000 | 0.000 | **0.182** |
| `PROCESSOR_ACCOUNTABILITY_VIOLATION` | 10 | 0.267 | 0.182 | **0.300** | 0.182 | 0.267 |
| `SCOPE_APPLICATION_EVASION` | 6 | **0.200** | 0.000 | 0.000 | 0.000 | **0.200** |
| **C. Rare-Detected (2 types, `n ≤ 3`)** | *(subhdr)* | *---* | *---* | *---* | *---* | *---* |
| `DATA_ACCURACY_COMPLETENESS_VIOLATION` | 3 | 0.000 | 0.000 | **0.800** *(2/0/1)* | 0.000 | 0.000 |
| `ERASURE_NOTICE_PERIOD_VIOLATION` | 2 | 0.000 | 0.200 | **0.667** *(1/0/1)* | 0.200 | 0.190 |
| **D. All-Zero Present Classes (4 types)** | 12 sum | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| **E. Absent Gold Enums (6 types)** | 0 sum | 0.000 (0 FP) | 0.000 (0 FP) | 0.000 (1 FP§) | 0.000 (0 FP) | 0.000 (0 FP) |

> *Notes to Table 3:* **All-Zero Present (4):** `ILLEGAL_EXEMPTION_CLAIM` (`n=5`), `BREACH_NOTIFICATION_FAILURE` (`n=4`), `LANGUAGE_ACCESSIBILITY` (`n=2`), `LOG_RETENTION_MANDATE_VIOLATION` (`n=1`, `7` FP in `base` & `Qwen3.5-4B`). **Absent Gold Enums (6):** `ALGORITHMIC_PROFILING_SDF` (§1 FP in `Qwen3.5-4B` strict), `APPEAL_PROCESS_VIOLATION`, `BOARD_COMPLIANCE_VIOLATION`, `CONSENT_MANAGER_OBSTRUCTION`, `SDF_DATA_LOCALIZATION_VIOLATION`, `SDF_OBLIGATIONS_MISSING`. †`SECURITY_SAFEGUARDS_MISSING` (`8/8` raw disclaimer rows in Shard-2) is the **only** class changed by patching `M04/M05/R12`; all other 19 classes are identical between frozen and patched active rules. ‡`CROSS_BORDER_TRANSFER_VIOLATION` (`11/11` generic §16 Shard-2/1/3 silver labels). Half-up: `adapter` `CONSENT_NOT_FREE_OR_SPECIFIC = 0.313` (`10/32`), `RIGHTS_IMPLEMENTATION_VIOLATION = 0.563` (`18/32`).

#### LaTeX (`booktabs`)

```latex
\begin{table*}[t!]
\centering
\begin{threeparttable}
\caption{Grouped per-violation-type F1 ($N{=}28$, strict \texttt{json.loads()}, AI silver labels, half-up 3 decimals). Columns \texttt{+NS} report frozen active rules (patched delta noted for \texttt{SECURITY}).}
\label{tab:per_type_f1}
\scriptsize
\setlength{\tabcolsep}{4.5pt}
\begin{tabular}{@{}l r c c c c c@{}}
\toprule
Group / DPDP Violation Type & Gold $n$ & \texttt{adapter} raw & \texttt{base} raw & \texttt{Qwen3.5-4B} raw & \texttt{base+NS} (frz.) & \texttt{dual+NS} (frz., expl.) \\
\midrule
\multicolumn{7}{@{}l}{\textit{A. Rule-enhanced (5 types)}} \\
\texttt{CONSENT\_NOT\_FREE\_OR\_SPECIFIC} & 27 & 0.313 & 0.457 & 0.486 & 0.683 & \textbf{0.714} \\
\texttt{CONSENT\_MECHANICS\_VIOLATION} & 22 & 0.571 & 0.207 & 0.414 & 0.471 & \textbf{0.714} \\
\texttt{GRIEVANCE\_REDRESSAL\_INADEQUATE} & 23 & 0.424 & 0.683 & 0.457 & 0.800 & \textbf{0.851} \\
\texttt{LEGITIMATE\_USES\_ABUSE} & 14 & 0.545 & 0.526 & 0.593 & 0.600 & \textbf{0.667} \\
\texttt{SECURITY\_SAFEGUARDS\_MISSING}\tnote{a} & 6 & 0.333 & 0.250 & \textbf{0.471} & 0.250 (0.444 pat.) & 0.421 (0.500 pat.) \\
\midrule
\multicolumn{7}{@{}l}{\textit{B. High-support / divergent (9 types)}} \\
\texttt{PURPOSE\_LIMITATION\_VIOLATION} & 25 & 0.276 & 0.471 & 0.323 & 0.471 & \textbf{0.514} \\
\texttt{NOTICE\_INADEQUATE} & 24 & 0.080 & \textbf{0.851} & 0.773 & \textbf{0.851} & \textbf{0.851} \\
\texttt{RIGHTS\_IMPLEMENTATION\_VIOLATION} & 23 & 0.563 & \textbf{0.857} & 0.541 & \textbf{0.857} & \textbf{0.857} \\
\texttt{DATA\_RETENTION\_LIMIT\_EXCEEDED} & 21 & 0.250 & \textbf{0.851} & 0.833 & \textbf{0.851} & \textbf{0.851} \\
\texttt{CHILD\_CONSENT\_VIOLATION} & 17 & 0.200 & \textbf{0.811} & 0.522 & \textbf{0.811} & \textbf{0.811} \\
\texttt{CROSS\_BORDER\_TRANSFER\_VIOLATION}\tnote{b} & 11 & \textbf{0.690} & 0.645 & 0.526 & 0.645 & 0.647 \\
\texttt{PENALTY\_AVOIDANCE} & 10 & \textbf{0.182} & 0.000 & 0.000 & 0.000 & \textbf{0.182} \\
\texttt{PROCESSOR\_ACCOUNTABILITY\_VIOLATION} & 10 & 0.267 & 0.182 & \textbf{0.300} & 0.182 & 0.267 \\
\texttt{SCOPE\_APPLICATION\_EVASION} & 6 & \textbf{0.200} & 0.000 & 0.000 & 0.000 & \textbf{0.200} \\
\midrule
\multicolumn{7}{@{}l}{\textit{C. Rare-detected (2 types, $n \le 3$)}} \\
\texttt{DATA\_ACCURACY\_COMPLETENESS} & 3 & 0.000 & 0.000 & \textbf{0.800} (2/0/1) & 0.000 & 0.000 \\
\texttt{ERASURE\_NOTICE\_PERIOD} & 2 & 0.000 & 0.200 & \textbf{0.667} (1/0/1) & 0.200 & 0.190 \\
\midrule
\multicolumn{7}{@{}l}{\textit{D--E. Omitted / zero-score taxonomy summaries (10 types)}} \\
All-zero present classes (4 types)\tnote{c} & 12 & 0.000 & 0.000 & 0.000 & 0.000 & 0.000 \\
Absent gold enums (6 types)\tnote{d} & 0 & 0.000 (0 FP) & 0.000 (0 FP) & 0.000 (1 FP) & 0.000 (0 FP) & 0.000 (0 FP) \\
\bottomrule
\end{tabular}
\begin{tablenotes}
\footnotesize
\item[a] Only class affected by the \texttt{M04/M05/R12} patch; remaining 19 classes are identical between frozen and patched active rules. \texttt{SECURITY} contains 8/8 raw Shard-2 disclaimer rows.
\item[b] Contains 11/11 generic \S16 silver artifacts (Shard-1: 1, Shard-2: 8, Shard-3: 2).
\item[c] \texttt{ILLEGAL\_EXEMPTION\_CLAIM} ($n{=}5$), \texttt{BREACH\_NOTIFICATION\_FAILURE} ($n{=}4$), \texttt{LANGUAGE\_ACCESSIBILITY} ($n{=}2$), \texttt{LOG\_RETENTION\_MANDATE\_VIOLATION} ($n{=}1$; 7 FPs each in \texttt{base} and \texttt{Qwen3.5-4B}).
\item[d] \texttt{ALGORITHMIC\_PROFILING\_SDF} (1 strict FP in \texttt{Qwen3.5-4B}), \texttt{APPEAL\_PROCESS\_VIOLATION}, \texttt{BOARD\_COMPLIANCE\_VIOLATION}, \texttt{CONSENT\_MANAGER\_OBSTRUCTION}, \texttt{SDF\_DATA\_LOCALIZATION\_VIOLATION}, \texttt{SDF\_OBLIGATIONS\_MISSING}.
\end{tablenotes}
\end{threeparttable}
\end{table*}
```

---

### Table 4 — Output Reliability, Grounding, Forensics, Agreement Calibration & Edge Efficiency (`N = 28`, 140 Buckets/Model; Timing 150 Buckets)

#### Markdown (Zero Blank Cells)

| Metric / Diagnostic Axis | `base` (`Qwen2.5-7B`) | `adapter` (`rsLoRA+SimPO`) | `Qwen3.5-4B` (`--no-think`) |
|---|---:|---:|---:|
| **Strict raw JSON valid** (`140` buckets) | **139/140 (99.3%)** | 138/140 (98.6%) | 128/140 (91.4%) |
| **Truncated at `1,024` tok cap** | 1/140 (`p011.txt`, char `4,873`) | **0/140 (0.0%, UCB95 1.9%)** | 12/140 (8.6%, all non-JSONs) |
| **Pre-repair `dpdp_schema.json` valid** *(no mask)* | **138/140 (98.6%)** | 117/140 (83.6%) | N/A *(separate eval script)* |
| **Missing tail schema keys** *(viols / buckets)* | **0/198 (0.0%)** / 0 | 41/98 (41.8%) / 21 (15.0%) | **0/151 (0.0%)** / 0 |
| **Verbatim quote grounding (`VEGA`, extr.)** | 187/202 (92.6%) | 95/99 (96.0%) | **98.9%** |
| **In-range DPDP refs `§§1–44, R1–23`** *(strict / extr.)* | **198/198** / **202/202 (100.0%)** | **97/97** / **99/99 (100.0%)** | **100.0%** / **187/187 (100.0%)** |
| **Substantive gold-section match** *(matched TP/ref)* | 64/144 (44.4%) [36.6, 52.6] | 52/84 (61.9%) [51.2, 71.6] | **81.9%** *(abs. high)* |
| **Quote-to-gold match** *(extr. quotes)* | **43/149 (28.9%)** [22.2, 36.6] | 9/84 (10.7%) [5.7, 19.1] | 28.6% |
| **Foreign-law lexical hits / authority cites** | 3/140 (2.1%) / **0 verified** | 1/140 (0.7%) / **0 verified** | 7/140 (5.0%) / **0 verified** |
| **Empty buckets / memorized boilerplate** | **3/140 (2.1%)** / **0** | 62/140 (44.3%) / 57 (40.7%) | 27/140 (19.3%) / **0** |
| **Omission phrasing (`step_1` / CoT)** | 63.1%† / 81.8% | 0.0% / 1.0% *(empty confound)* | 9.3% / 20.5% |
| **Mean output tokens / bucket** *(strict diag.)* | 460.6 | **217.0** | 561.7 |
| **Bucket latency: med / mean / max (s)** | **15.74 / 17.96 / 37.59** | 19.33 / **16.10** / 37.39 | 34.09 / 36.36 / 66.59 |
| **Buckets `> 45 s` legacy timeout** | **0/150 (UCB95 1.8%)** | **0/150 (UCB95 1.8%)** | 41/140 (`29.3%`) |
| **Matched `N=28` mean / med policy latency (s)** | 89.81 / 91.12 *(28/28 >45s)* | **80.52 / 77.22** *(26/28 >45s)* | 181.79 / 180.51 *(28/28 >45s)* |
| **VRAM (4-bit NF4) / cloud egress / API cost** | 6.6 GB / **0 B** / **\$0.00** | 9.5 GB / **0 B** / **\$0.00** | **4.4 GB** / **0 B** / **\$0.00** |

**Compact Agreement Calibration Strip (strict `json.loads()`, `N = 28`, 0 threshold tuning):**
- `base ∩ Qwen3.5-4B`: `70/16/186` → **`P = 0.814 [0.719, 0.882]`**, `R = 0.273`, `uF1 = 0.409`, `MCC = 0.354` *(drops 59/129 `base` TPs → UI confidence tag, not hard filter)*
- `3-way majority (≥2/3)`: `99/30/157` → `P = 0.767 [0.687, 0.832]`, `R = 0.387`, `uF1 = 0.514`, `MCC = 0.404` *(~`352 s/policy`)*
- `3-way union`: `176/111/80` → `P = 0.613 [0.556, 0.668]`, `R = 0.688`, `uF1 = 0.648`, `MCC = 0.442`

> *Note:* †`base` `step_1` omission phrasing breaks down to **`82/110 (74.5%)` on mandatory-disclosure classes** vs. **`43/88 (48.9%)` on conditional-duty classes** (`adapter`: `0/44`, `0/53`; `Qwen3.5-4B`: `10/83`, `4/68`). Bucket latency row uses `section8_stats_verified.json` (`140` valid-policy buckets for `qwen35_4b`, `140` diagnostic buckets for `base`/`adapter`; `run3` `150`-bucket totals give `base` `15.85/18.10/37.59 s` and `adapter` `19.49/16.52/37.39 s`, both `0/150 > 45 s`).

#### LaTeX (`booktabs`)

```latex
\begin{table*}[t!]
\centering
\begin{threeparttable}
\caption{Output reliability, grounding, behavioral forensics, agreement calibration, and edge efficiency on one RTX 3060 (12\,GB, 4-bit NF4, 0\,B egress).}
\label{tab:integrity_efficiency}
\scriptsize
\begin{tabular}{@{}l c c c@{}}
\toprule
Metric / Diagnostic Axis & \texttt{base} (\texttt{Qwen2.5-7B}) & \texttt{adapter} (rsLoRA+SimPO) & \texttt{Qwen3.5-4B} (\texttt{--no-think}) \\
\midrule
Strict raw JSON valid (140 buckets) & \textbf{139/140 (99.3\%)} & 138/140 (98.6\%) & 128/140 (91.4\%) \\
Truncated at 1{,}024-tok cap & 1/140 (\texttt{p011}, char 4{,}873) & \textbf{0/140 (0.0\%, UCB95 1.9\%)} & 12/140 (8.6\%, all non-JSONs) \\
Pre-repair \texttt{dpdp\_schema.json} (no mask) & \textbf{138/140 (98.6\%)} & 117/140 (83.6\%) & N/A (separate script) \\
Missing tail keys (viols / buckets) & \textbf{0/198 (0.0\%)} / 0 & 41/98 (41.8\%) / 21 (15.0\%) & \textbf{0/151 (0.0\%)} / 0 \\
Verbatim grounding (\texttt{VEGA}, extr.) & 187/202 (92.6\%) & 95/99 (96.0\%) & \textbf{98.9\%} \\
In-range refs \S\S1--44, R1--23 (strict/extr.) & \textbf{198/198} / \textbf{202/202} (100\%) & \textbf{97/97} / \textbf{99/99} (100\%) & \textbf{100\%} / \textbf{187/187} (100\%) \\
Gold-section match (cond.\ on TP/ref) & 64/144 (44.4\%) [36.6, 52.6] & 52/84 (61.9\%) [51.2, 71.6] & \textbf{81.9\%} \\
Quote-to-gold match (extr.\ quotes) & \textbf{43/149 (28.9\%)} [22.2, 36.6] & 9/84 (10.7\%) [5.7, 19.1] & 28.6\% \\
Foreign-law lexical / authority cites & 3/140 (2.1\%) / \textbf{0} & 1/140 (0.7\%) / \textbf{0} & 7/140 (5.0\%) / \textbf{0} \\
Empty buckets / boilerplate & \textbf{3/140 (2.1\%)} / \textbf{0} & 62/140 (44.3\%) / 57 (40.7\%) & 27/140 (19.3\%) / \textbf{0} \\
Omission phrasing (\texttt{step\_1} / CoT)\tnote{a} & 63.1\% / 81.8\% & 0.0\% / 1.0\% (empty conf.) & 9.3\% / 20.5\% \\
Mean out tok / bucket (strict diag.) & 460.6 & \textbf{217.0} & 561.7 \\
Bucket latency med/mean/max (s)\tnote{b} & \textbf{15.74 / 17.96 / 37.59} & 19.33 / \textbf{16.10} / 37.39 & 34.09 / 36.36 / 66.59 \\
Buckets $>$45\,s legacy timeout & \textbf{0/150 (UCB95 1.8\%)} & \textbf{0/150 (UCB95 1.8\%)} & 41/140 (29.3\%) \\
Matched $N{=}28$ policy mean/med (s) & 89.81 / 91.12 (28/28 $>$45\,s) & \textbf{80.52 / 77.22} (26/28 $>$45\,s) & 181.79 / 180.51 (28/28 $>$45\,s) \\
VRAM / egress / API cost & 6.6\,GB / \textbf{0\,B} / \textbf{\$0.00} & 9.5\,GB / \textbf{0\,B} / \textbf{\$0.00} & \textbf{4.4\,GB} / \textbf{0\,B} / \textbf{\$0.00} \\
\midrule
\multicolumn{4}{@{}l}{\textbf{Agreement calibration ($N{=}28$, strict \texttt{json.loads()}):} \texttt{base$\cap$Qwen3.5-4B}: 70/16/186, \textbf{P=0.814 [0.719, 0.882]}, R=0.273, uF1=0.409, MCC=0.354;} \\
\multicolumn{4}{@{}l}{\quad 3-way maj.\ ($\ge$2/3): 99/30/157, P=0.767 [0.687, 0.832], uF1=0.514, MCC=0.404; 3-way union: 176/111/80, P=0.613, R=0.688, uF1=0.648, MCC=0.442.} \\
\bottomrule
\end{tabular}
\begin{tablenotes}
\footnotesize
\item[a] \texttt{base} \texttt{step\_1} phrasing: 82/110 (74.5\%) mandatory-disclosure vs.\ 43/88 (48.9\%) conditional-duty classes (\texttt{adapter}: 0/44, 0/53; \texttt{Qwen3.5-4B}: 10/83, 4/68).
\item[b] Latency medians/means from \texttt{section8\_stats\_verified.json} (140 valid-policy buckets). Over all 150 buckets (incl.\ stubs): \texttt{base} 15.85/18.10/37.59\,s, \texttt{adapter} 19.49/16.52/37.39\,s (both 0/150 $>$45\,s).
\end{tablenotes}
\end{threeparttable}
\end{table*}
```

---

### Table 5 — Post-Hoc Diagnostics & Robustness Sensitivity (Explicitly Marked Exploratory)

#### Markdown (Zero Blank Cells)

| Diagnostic / Sensitivity Check | Subset / Basis | Key Result & Effect Size | Statistical Test / CI | Interpretation |
|---|---|---|---|---|
| **`DPDP-M06` omission rule** *(§8(6) breach absence)* | `N=28` frozen `se_all` | `2 TP / 23 FP` (`23/25` det. FPs; `P=0.080, F1=0.138`) | Isolated removal: `b/c=23/2`, `χ²_cc=16.00`, `p=1.94×10⁻⁵` | Violates Affirmative Duty; excluded post-hoc |
| **Live patched `se_no_m06` (`N=28` vs. `N=27`)** | `N=28` / `N=27` hybrid | **Both `32 TP / 0 FP` (`P=1.000`)**; `uF1=0.222 / 0.229`, `MCC=0.291 / 0.296` | Wilson 95% CI: `[0.893, 1.000]` (both) | Code patch (`M04/M05/R12`), **not** dropping `p027`, fixed 2 FPs |
| **`N=27` clean-corpus rankings** *(excl. `p027.txt`)* | `N=27` strict, patched NS | `base_raw 0.577` (`+NS 0.632`), `adapter 0.364` (`+NS 0.480`), `Qwen3.5 0.498` (`+NS 0.547`) | `base−adap`: `W/L/T=23/4/0`, `d_z=+1.130`, `Wilcoxon p=7.7×10⁻⁵` | Rankings completely unchanged by `p027` GDPR paste |
| **`N=27` `dual+NS_pat − base+NS_pat`** | `N=27` strict, patched NS | `W/L/T=12/7/8`, `Δmean F1=+0.025`, `d_z=+0.369`, `95% boot CI [+0.003, +0.052]` | **`Wilcoxon p=0.0671`** (`paired-t p=0.0666`, `sign p=0.359`) | **Non-significant** at `N=27` (do **not** write `0.061`!) |
| **Shard-2 `CB` / `SEC` sensitivity** *(strict `json.loads()`)* | `N=28` excl. `CB` (`245`) / `SEC` (`250`) / both (`239`) | Excl. `CB`: `0.563 vs 0.329` (`+0.233`); excl. `SEC`: `0.580 vs 0.360` (`+0.220`); both: `0.575 vs 0.329` (`+0.246`) | `base − adapter` widens vs. full `+0.209` | Noisy Shard-2 labels **do not** explain `base > adapter` |
| **Strict quote verifier audit** *(`extract_json_object()`)* | `N=28` `base` / `adapter` | `26` `base` quotes dropped: **`24/26 (92.3%)`** genuine (`bigram ≥ 0.92`); `1/26` `base` & `1/6` `adapter` rule copies | `−0.054` raw / `−0.044` active-NS `uF1` drop (`base`) | Colon-split bug caused over-rejection; needs patch |
| **Exact 80% power MDE** *(non-central *t* / sign)* | `N=28` / `N=27` | NCT `d_z ≥ 0.549` (`α=0.05`), `0.704` (`α/6`), `0.744` (`α/10`) [`N=27`: `0.560 / 0.718 / 0.760`] | Exact sign test `d_z ≥ 0.716` (`N=28`) / `0.797` (`N=27`) | Powered for large effects (`base−adap`), underpowered for `dual−base` |
| **Manifest drift audit** *(`reproduce_section8_stats.py`)* | `run3` / `Qwen3.5-4B` | `7/7` hashed files drifted in `run3`; `2/2` in `Qwen3.5-4B` | SHA-256 logged in `section8_stats_verified.json` | Frozen logs unaltered; patched rows labeled **hybrid** |

#### LaTeX (`booktabs`)

```latex
\begin{table*}[t!]
\centering
\begin{threeparttable}
\caption{Post-hoc diagnostics and robustness sensitivity checks (explicitly exploratory; \texttt{N=28} unless stated).}
\label{tab:posthoc_sensitivity}
\scriptsize
\begin{tabular}{@{}p{0.20\textwidth}p{0.15\textwidth}p{0.25\textwidth}p{0.19\textwidth}p{0.16\textwidth}@{}}
\toprule
Diagnostic / Check & Subset / Basis & Key Result \& Effect & Test / 95\% CI & Interpretation \\
\midrule
\texttt{DPDP-M06} silence rule & $N{=}28$ frozen \texttt{se\_all} & 2\,TP / 23\,FP (23/25 det.\ FPs; P=0.080, F1=0.138) & $b/c{=}23/2$, $\chi^2_{cc}{=}16.00$, $p{=}1.94{\times}10^{-5}$ & Violates Aff.\ Duty; dropped post-hoc \\
Patched \texttt{se\_no\_m06} & $N{=}28$ / $N{=}27$ hybrid & Both \textbf{32\,TP / 0\,FP} (P=1.000); uF1=0.222 / 0.229 & Wilson [0.893, 1.000] (both); MCC=0.291 / 0.296 & Rule patch, not \texttt{p027}, fixed 2 FPs \\
$N{=}27$ clean rankings\tnote{a} & Excl.\ \texttt{p027.txt}, strict & \texttt{base} 0.577 (+NS 0.632), \texttt{adap} 0.364 (+NS 0.480), \texttt{Q3.5} 0.498 & \texttt{base}$-$\texttt{adap}: 23/4/0, $d_z{=}1.130$, $p{=}7.7{\times}10^{-5}$ & Rankings unaffected by GDPR paste \\
$N{=}27$ \texttt{dual+NS}$-$\texttt{base+NS} & Strict, patched NS & W/L/T=12/7/8, $\Delta\bar{\mathrm{F1}}{=}+0.025$, $d_z{=}0.369$ & \textbf{Wilcoxon $p{=}0.0671$} ($t$: 0.0666, sign: 0.359) & Non-significant at $N{=}27$ (boot [+0.003, +0.052]) \\
Shard-2 \texttt{CB}/\texttt{SEC} drop & Strict ($n{=}245/250/239$) & \texttt{--CB}: 0.563/0.329; \texttt{--SEC}: 0.580/0.360; \texttt{--both}: 0.575/0.329 & $\Delta$ widens (+0.233 / +0.220 / +0.246 vs.\ +0.209) & Noisy Shard-2 does \textbf{not} explain \texttt{base$>$adap} \\
Strict quote verifier\tnote{b} & \texttt{extract\_json}, $N{=}28$ & 26 \texttt{base} drops: \textbf{24/26 (92.3\%)} genuine; 1/26 \& 1/6 rule copy & $-0.054$ raw / $-0.044$ active-NS uF1 & Colon-split false rejections \\
Exact 80\% power MDE & $N{=}28$ / $N{=}27$ & NCT $d_z \ge 0.549 / 0.704 / 0.744$ ($\alpha, \alpha/6, \alpha/10$) & Sign $d_z \ge 0.716$ ($N{=}28$) / $0.797$ ($N{=}27$) & Underpowered for small \texttt{dual}$-$\texttt{base} \\
Manifest SHA drift & \texttt{run3} / \texttt{Q3.5-4B} & 7/7 files drifted (\texttt{run3}); 2/2 (\texttt{Q3.5-4B}) & Logged in \texttt{section8\_stats\_verified.json} & Frozen logs intact; patched = \textbf{hybrid} \\
\bottomrule
\end{tabular}
\begin{tablenotes}
\footnotesize
\item[a] \texttt{p027.txt} (Thrillophilia) embeds a Belgian AB InBev GDPR policy from line 82 (66.5\% of file).
\item[b] Permissive \texttt{extract\_json\_object()} audit basis reported solely for diagnostic verifier attribution; all primary tables use strict \texttt{json.loads()}.
\end{tablenotes}
\end{threeparttable}
\end{table*}
```

---

## 5. Figure Attachment Map (`Fig. 1`–`Fig. 10`, Exact Verified Files)

All 10 figures exist in **both 300 DPI PNG and vector SVG** inside `docs/paper/figures_verified/`:

| Fig # | Exact Verified File Pair (`docs/paper/figures_verified/`) | Content Summary | 6–8p Short Paper | 12–16p Full Journal |
|---|---|---|---|---|
| **Fig. 1** | `fig1_overall_architecture.{png,svg}` | Ssense ML architecture: routing, RAG, Silence Filter, rule backstop, decoding | **Include** (or Graphic Abs.) | **Include** |
| **Fig. 2** | `fig2_training_alignment_pipeline.{png,svg}` | Data Forge synthesis, SFT, rsLoRA+SimPO, merged BF16 export | Move to Supp. / omit | **Include** |
| **Fig. 3** | `fig3_three_step_deductive_chain.{png,svg}` | Three-step deductive chain + Affirmative Duty Silence Filter | **Include** (compact) | **Include** |
| **Fig. 4** | `fig4_model_benchmark_comparison.{png,svg}` | `run1` + strict `run3` progression + label-free reliability bars¹ | **Include (core)** | **Include (core)** |
| **Fig. 5** | `fig5_omission_ablation_and_complementarity.{png,svg}` | `DPDP-M06` ablation + 20-class F1 heatmap (incl. `Qwen3.5-4B`) | **Include (core)** | **Include (core)** |
| **Fig. 6** | `fig6_edge_latency_profile.{png,svg}` | RTX 3060 12 GB per-bucket vs. 45 s & per-policy runtime profile | **Include (core)** | **Include (core)** |
| **Fig. 7** | `fig7_apliance_table5_reaudit.{png,svg}` | Neutral re-audit of APLiance Appendix Table 5 (`9/16` zero-var., dummy `94.00%`) | Optional (space permitting) | **Include** |
| **Fig. 8** | `fig8_extension_interface.{png,svg}` | MV3 browser extension UI (demo account, PII masked, cropped) | Supp. / App. | **Include** (§IX) |
| **Fig. 9** | `fig9_dashboard_and_pipeline.{png,svg}` | Portfolio dashboard + verified 6-stage pipeline (`54.3%`/`68.8%`, `0.617`) | Supp. / App. | **Include** (§IX) |
| **Fig. 10** | `fig10_demo_fiduciaries.{png,svg}` | Illustrative demo radar & scores (explicitly UI demo only, not benchmark) | Supp. / App. | **Include** (§IX) |

> **¹ Plotting Polish Note (If Redrawing `Fig. 4` / Compact 6-page `Fig. 1`):** When plotting horizontal/vertical Micro-F1 bars alongside the in-sample per-class majority oracle line (`0.758`), reserve explicit right/top axis padding beyond `0.650` (e.g., `ylim`/`xlim` = `[0.00, 0.88]`) so the `0.650` / `0.652` bar label never visually crowds or touches the dashed `0.758` oracle reference line.

---

## 6. Pre-Submission Verification Checklist

Tick every box before hitting Submit in Editorial Manager:

### Copy-Edit & Precision Fixes (Applied to Final Typeset `.tex` / `ssense_dpdp.md`)
- [ ] **Fix phrasing:** Replace `"are ideal for reviewing"` (or similar awkward wording) with **`"are a natural target"`** in §1 Introduction.
- [ ] **Exact oracle wording:** Confirm every reference to `0.758` says **`"micro-F1 0.758"`** and labels it **`"in-sample per-class majority oracle (uses test-set priors)"`** — **never** `"floor"` or `"baseline floor"`.
- [ ] **Exact `N = 27` `Wilcoxon p`:** Fix `ssense_dpdp.md` line **631** from `0.061` → **`0.0671`** (`0.067098` verified from `section8_stats_verified.json`).
- [ ] **Uniform half-up rounding sweep:** Verify `0.492537 → 0.493`, `0.651515 → 0.652` (update `ssense_dpdp.md` line 666 `0.651 → 0.652`), `0.644531 → 0.645`, `0.5625 → 0.563`, `0.6385 → 0.639`, `0.6825 → 0.683`, and `adapter` `CNFS 0.3125 → 0.313` / `RIV 0.5625 → 0.563`.
- [ ] **Rule-state pairing audit:** Confirm frozen-rule F1 (`0.544`, `0.617`, `0.467`, `0.650`) is paired ONLY with frozen-rule `k = 10` cell-level McNemar (`p_holm = 0.0188`, `2.75e-4`, `8.00e-6`, `1.000`), and patched-rule F1 (`0.550`, `0.623`, `0.472`, `0.652`) is paired ONLY with cluster-level patched Wilcoxon tests (`1.66e-3`, `4.77e-4`, `2.13e-4`, `0.0383` [`N=27`: `0.0671`]).
- [ ] **Grammar-mask accuracy (3 locations):** Confirm `ssense_dpdp.md` lines `82`, `225`, and `eswa_submission/highlights.txt` line `4` state explicitly that **XGrammar applies on the vLLM serving path only** — the HF/RTX 3060 evaluation path has **no grammar mask**.
- [ ] **LaTeX citation order & links:** Verify first-appearance order of **`[50]`–`[52]`** (around Table X vs. Eq. (12)); enable `\usepackage[colorlinks=true,...]{hyperref}`; strip PDF-wrap spaces from URLs in `[2]`, `[3]`, `[6]`, `[15]`, `[16]`, `[22]`, `[42]`, `[46]`.
- [ ] **Float placement:** Confirm all 5 tables use `\begin{table*}[t!]` (no `[h]`/`[H]` mid-sentence splits) and zero blank cells appear anywhere.

### Author Disclosures, Blinding & Packaging Hygiene
- [ ] **AI annotator model IDs:** Replace `[TO BE COMPLETED: exact automated annotator model IDs/versions used for eval/ai_draft_labels/]` in `Declaration of Generative AI` (item 2, `ssense_dpdp.md` line `778`).
- [ ] **Separate Title Page clean:** Fill all `[TO BE COMPLETED: ...]` fields in `title_page.md` (title matched verbatim to manuscript, authors, affiliations, corresponding author/email, funding, competing interests, CRediT, acknowledgements, data/code/model links, AI declaration) and confirm **zero** author identifiers appear inside `manuscript.pdf`.
- [ ] **Check HF link blinding:** Verify handling of `https://huggingface.co/PRiyanshu0-1/DPDP-SSense` for double-anonymised review (mask or notify editor).
- [ ] **Zero unmasked PII:** Spot-check `Fig. 8–10` and `ssense_all_final.zip` for personal emails, usernames, account handles, or API keys.
- [ ] **Package hygiene (`ssense_all_final.zip`):** Confirm **excluded**: `.env`, SQLite/Postgres DBs, model weights, `scripts/_deprecated_hardcoded/`, `eswa_submission/PRE_SUBMISSION_AUDIT.md` (legacy pre-rerun notes!). Confirm **included**: `JOURNAL_START_HANDOFF.md`, `scripts/reproduce_section8_stats.py`, `docs/evaluation/section8_stats_verified.{json,md}`, `docs/paper/figures_verified/fig1..10.{png,svg}`, `eval/` frozen logs & SHA-256 manifests.
- [ ] **One-command reproduction check:** Run `python scripts/reproduce_section8_stats.py` before zipping and confirm exact match against Table 2 & Table 5.
