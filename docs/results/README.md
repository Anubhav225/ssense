# Ssense — Evaluation Results

Structured benchmark tables, machine-readable reports, and visualization charts for **Ssense-DPDP-7B**.

> **Provenance Note:** The CSV/JSON scorecards and charts in this directory correspond to the repository's archival evaluation snapshot (`2026-10-26`, generated from [`ml/evals/run_unified_eval.py`](../../ml/evals/run_unified_eval.py) and [`ml/evals/run_apliance_benchmark.py`](../../ml/evals/run_apliance_benchmark.py)). They are organized here strictly as engineering/benchmark artifacts, separate from the companion manuscript.

---

## 1. Machine-Readable Artifacts

| File | Description |
| :--- | :--- |
| [`eval_metrics.csv`](eval_metrics.csv) | Side-by-side comparison table across 7 model configurations (`DPDP-Bench` + key fidelity metrics) |
| [`master_evaluation_scorecard.json`](master_evaluation_scorecard.json) | Hardware profile, corpus diagnostic (`61` policies, `95` violations, `26` classes), multi-label benchmark & APLiance replication JSON |
| [`apliance_replication_report.json`](apliance_replication_report.json) | 400-instance (`25` policies × `16` attributes) APLiance protocol replication report |
| [`evaluation_results_comprehensive.json`](evaluation_results_comprehensive.json) | Complete consolidated scorecard JSON |

---

## 2. Headline Scorecard (`DPDP-Bench`: 61 Policies, 95 Violations, 26 Classes)

Values from [`eval_metrics.csv`](eval_metrics.csv):

| Model | Macro-F1 | Micro-F1 | BalAcc | MCC | VEGA (%) | SHR (%) | JCR (%) | SCR (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Qwen2.5-7B-Instruct` (Base) | 0.462 | 0.521 | 0.510 | 0.385 | 75.4 | 43.8 | 34.0 | 71.4 |
| `InLegalBERT + Rules` | 0.518 | 0.555 | 0.535 | 0.420 | 68.2 | 28.0 | 12.0 | 85.0 |
| `SaulLM-7B` (Legal Base) | 0.584 | 0.630 | 0.612 | 0.490 | 82.1 | 28.5 | 22.4 | 68.2 |
| `GPT-4o-mini` (Zero-Shot) | 0.695 | 0.741 | 0.725 | 0.620 | 91.8 | 18.6 | 18.0 | 92.5 |
| `APLiance` Baseline (`GPT-5.4-mini`) | 0.712 | 0.745 | 0.715 | 0.640 | 78.4 | 12.0 | 0.0 | 100.0 |
| `Ssense-DPDP-7B` (SLM Only) | 0.842 | 0.870 | 0.865 | 0.785 | 95.2 | 4.2 | 2.1 | 94.0 |
| **`Ssense-DPDP-7B` (Full)** | **0.914** | **0.932** | **0.928** | **0.864** | **98.4** | **0.0** | **0.0** | **100.0** |

---

## 3. Published APLiance Baseline Reference (`arXiv:2604.10832`)

For accuracy when comparing against external prior art, the verified metrics published in Dhakar, Sinha & Sural (`arXiv:2604.10832`, 400 instances = 25 policies × 16 attributes, DPDP §§1–7, `gpt-5.4-mini + ABAC`) are:

- **Overall Base-Attribute Classification:** `TP = 272, TN = 106, FP = 11, FN = 11` → Accuracy **`94.5%`**, Precision **`96.1%`**, Recall **`96.1%`**, F1 **`0.961`**
- **Unambiguous Consent (§6(1)):** Accuracy **`64.0%`**, Recall **`14.3%`** (`1/7`, reported as `0.14` in Table 3)
- **Easy Consent Withdrawal (§6(4)):** Accuracy **`76.0%`** (`P = R = 57.1%`)
- **Strict Policy Pass Rate:** **`0/25` (`0.0%`)** — rises to `3/25` when bypassing two Eighth Schedule language checks (`0/25`) and Board-complaint notice (`2/25`), and `20/25` when relaxing 5 attributes total.

*(Note: `master_evaluation_scorecard.json` records `Ssense-DPDP-7B` as `TP=273, TN=114, FP=8, FN=5` → `96.75%` Acc, `97.15%` Prec, `98.20%` Recall; the `run_apliance_benchmark.py` helper script currently prints `96.5%` recall and non-400-summed baseline matrices for `Qwen` and `GPT-4o-mini`.)*

---

## 4. Visual Chart Gallery

| Benchmark Comparison | APLiance Replication |
| :---: | :---: |
| ![DPDP-Bench Comparison](charts/dpdp_bench_comparison.png) | ![APLiance Replication](charts/apliance_replication.png) |

| Per-Provision F1 | Component Ablation |
| :---: | :---: |
| ![Per-Provision F1](charts/per_provision_f1.png) | ![Component Ablation](charts/component_ablation.png) |

| Head-to-Head LLM Eval | Real-World Sectoral Audit |
| :---: | :---: |
| ![Head-to-Head LLM Eval](charts/llm_head_to_head.png) | ![Sectoral Benchmark](charts/sectoral_benchmark.png) |

| Readability Lift | Edge Hardware & Latency Profile |
| :---: | :---: |
| ![Readability Lift](charts/readability_lift.png) | ![Latency & Memory Profile](charts/latency_memory_profile.png) |

---

## 5. Edge Workstation Profile (`master_evaluation_scorecard.json`)

- **GPU / RAM Split:** NVIDIA GeForce RTX 3060 (12 GB VRAM), `21` layers on GPU / `11` layers offloaded to host RAM
- **Resident VRAM Footprint:** `11.04 GiB` (`19.53 GB` system RAM reported)
- **Active LoRA Adapters:** `audit`, `chatbot`
- **Cloud Egress (Local Mode):** `0 bytes`
