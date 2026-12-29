# Ssense: A Neuro-Symbolic Framework and Empirical Analysis of Domain Adaptation for DPDP Act Compliance Auditing

Abstract—India’s Digital Personal Data Protection (DPDP) Act, 2023 imposes penalties up to INR 250 crore and applies extraterritorially, yet general-purpose language models fabricate legal citations, import foreign doctrines, conflate silence with non-compliance, and degrade on long policies. We introduce **Ssense**, an offline neuro-symbolic compliance auditing framework running 4-bit inference on a single 12 GB consumer GPU (zero cloud egress) paired with a 26-node statutory taxonomy, an Affirmative Duty Silence Filter, a deterministic rule backstop, and schema validation. We evaluate unadapted `Qwen2.5-7B-Instruct` (`base`), a synthetic rsLoRA+SimPO auditor adapter (`adapter`), and `Qwen/Qwen3.5-4B` across 28 valid Indian consumer privacy policies (two scrape artifacts analyzed separately) against automated, AI-generated silver-standard reference labels (no human adjudication or Cohen’s κ). Two main findings emerge under strict JSON parsing. First, `adapter` **underperforms** `base` in both single-chunk (`Micro-F1 = 0.053` vs. `0.287`) and 5-bucket RAG evaluations (`0.359` vs. `0.568`; cluster per-policy `ΔF1 = +0.217`, `p = 0.0009`; cell-level Holm-adjusted McNemar `p_holm = 0.229`, `p_raw = 0.0382`), traced to memorized compliant boilerplate (`40.7%` of buckets) and a training-prompt mismatch. Second, active-claim deterministic rules yield consistent, significant gains across every tested backbone—`base` (`0.568 → 0.617`, `p_holm = 2.75 × 10⁻⁴`), `adapter` (`0.359 → 0.467`, `p_holm = 8.05 × 10⁻⁶`), and `Qwen3.5-4B` (`0.493 → 0.544`, `p_holm = 0.0188`)—while bounding `100.0%` of emitted references syntactically within §§1–44 and Rules 1–23 (gold-section match `44.4%`–`81.9%`), grounding `92.6%–98.9%` of quotes verbatim (extraction-based audit), and transferring zero bytes to the cloud. An exploratory post-hoc dual-model union (`0.650`) does not significantly exceed `base` plus active rules (`0.617`, `p_holm = 1.000`, `p_raw = 0.736`). Upgrading to a newer long-context open-weights Transformer backbone and completing blind dual-human legal review constitute the primary future-work milestones.

Index Terms—Legal language models, data protection compliance, DPDP Act, policy auditing, neuro-symbolic systems, preference optimisation, performance measures.

## I. Introduction

Following recognition of privacy as a basic right by the Supreme Court of India in Puttaswamy (2017) [1], India’s Parliament enacted the DPDP Act, 2023 [2], along with the DPDP Rules, 2025 [3]. Section 3(b) requires non-Indian firms that process digital personal data to provide goods and/or services to Data Principals in India to follow these rules. Fines under the Act’s Schedule [See Section 33(1)] of up to INR 250 crore (about USD 30 million) may be imposed.

Companies produce ‘privacy policies’ to detail how they process personal information, and these are ideal for reviewing companies’ compliance. However, as noted in a PwC India report [4], 69% of Indian consumers do not realise that they can revoke consent. Common non-compliant provisions include: English-only policies (Section 5(3)); more difficult revocation of consent than provision (Section 6(4)); use of ‘legitimate interests’ for business purposes when Section 7 allows only specific permitted uses; unlimited data storage (Section 8(7)); and monitoring of children (Section 9).

While language models may be used to review policies, existing models have four key shortfalls:

1) Fabricated references. For 58%–88% of verifiable questions about U.S. federal court cases, models invent legal references and statements [5].
2) Cross-jurisdictional influence. Models trained mainly on Western material import concepts from the EU’s GDPR, such as broad ‘legitimate interests’, into Indian law.
3) Non-disclosure misinterpretation. Under the Doctrine of Affirmative Duty, not mentioning an optional activity is no breach, yet uncustomised models flag it.
4) Mid-document loss. Accuracy declines for lengthy text (‘lost in the middle’ [6]), and sending contracts to cloud APIs raises further data-control concerns.

No prior methods address all four problems. Moreover, the sole other DPDP tool, APLiance [7], encodes Sections 1–7 as access-control rules and identifies any absent information as non-compliant. None of the 25 policies it analysed passed, and Sections 9, 10 and 16 were not addressed. Indian legal tools such as InLegalBERT [8] and Aalap [9] analyse judicial decisions, not companies’ contractual adherence.

### A. Contributions

1) **Offline neuro-symbolic DPDP auditing architecture.** Ssense combines 5-bucket semantic policy routing (`54.3%` unique micro / `68.8%` mean union coverage under frozen 6,000-character buckets, raising the quote-coverage ceiling from `19.1%` to `75.0%`), local 4-bit NF4 inference, verbatim evidence verification, a 26-node statutory taxonomy tied to the Act’s Schedule, an Affirmative Duty Silence Filter, and a deterministic rule backstop (`Vfinal = VSLM ∪ Vrule`), operating entirely on a single 12 GB consumer GPU.
2) **Portable deterministic guardrail gains.** With model weights frozen, adding active-claim statutory rules and regex backstops yields statistically significant Micro-F1 gains across three distinct open-weights models on the same corpus (Table XVIII, `k = 10` Holm-adjusted `p_holm ≤ 0.0188`), while bounding `100.0%` of emitted references syntactically within §§1–44 and Rules 1–23 (reported separately from substantive gold-section match).
3) **Diagnostic negative finding on synthetic preference-tuned adaptation.** Controlled comparison shows that the rsLoRA [11] + SimPO [12] auditor adapter underperforms unadapted `Qwen2.5-7B-Instruct` [10] in recall and Micro-F1 (`0.053` vs. `0.287` single-chunk; `0.359` vs. `0.568` strict 5-bucket RAG; cluster `ΔF1 = +0.217`, `p = 0.0009`; cell-level `p_holm = 0.229`). Forensics confirm healthy weight norms and link the deficit to memorized compliant boilerplate (`40.7%` of buckets), missing tail schema keys (`41.8%` of raw violations), and a training-prompt mismatch.
4) **Reproducible evaluation & transparent post-hoc reporting.** We release `scripts/reproduce_section8_stats.py` alongside the inference and scoring harnesses, separating label-free structural reliability from silver-standard agreement (Wilson CIs, cluster-bootstrap CIs, Wilcoxon signed-rank, paired *t*, and unified Holm-Bonferroni correction), and clearly marking post-hoc diagnostics (`DPDP-M06` removal, exploratory dual-model union `0.650`, `p_holm = 1.000` vs. `base` plus active rules).

The rest of the paper (pipeline in Fig. 1) covers: context (Section II); related work (III); research gaps and novelty (IV); legal formalisation (V); our model (VI); evaluation and new measures (VII); results (VIII); the client tool (IX); lessons and limitations (X); and conclusions (XI).

## II. Legal and Technical Background

### A. Overview of the DPDP Act, 2023

Three ‘players’ are recognised under the Act: the Data Principal (data subject), the Data Fiduciary (organisation that determines data processing) and the Significant Data Fiduciary (SDF), a large or high-risk fiduciary with further duties including conducting audits and appointing a Data Protection Officer (DPO) in India. There are four categories of normative modalities:

$$M = \langle O, P, P_{erm}, S\rangle \tag{1}$$

where O are obligations (for example, provide notice), P are proscriptions (for example, do not track children), Perm are permissions (non-consensual processing; Section 7 identifies nine such permitted activities) and S are safe harbours (for example, mandatory archiving, Sections 8(7) and 17). Table I associates key provisions with issues identified on actual sites.

Hereafter, § refers to Sections of the DPDP Act, 2023, and R to Rules contained in the DPDP Rules, 2025.

**Table I. Key DPDP provisions and problems commonly found on websites** (§ = Section; R = Rule)

| Provision | Modality | Legal requirement | Common lapses |
|---|---|---|---|
| §3(b) | Scope | Applies to foreign firms offering goods or services to people in India | Generic US/EU policy; “Indian law does not apply” |
| §5(1), §5(3), R3 | O | Itemized notice of data and purposes; option for 22 Eighth Schedule languages | Vague purposes; English only |
| §6(1), §6(4) (Consent Managers: §6(7)–(9), R4) | O, P | Consent must be free, specific, and unbundled; withdrawal as easy as giving | Bundled consent; withdrawal by postal mail |
| §7 | P_erm | Closed list of nine legitimate uses; no commercial profiling | Broad “legitimate interest” claim |
| §8(5), §8(7), R6, R8 | O | Reasonable security safeguards; erase data when purpose ends | “We retain data indefinitely” |
| §9(1)–(3), R10 | P, O | Verifiable parental consent; no tracking or targeted ads for minors | Ad trackers on minor-accessible apps |
| §13, R9, R14(3) | O | Published contact person and grievance channel (India-based DPO is an SDF duty under §10) | Offshore contact only |
| §16, R15 (SDF localization: §10, R13(4)) | P | Restrict transfers to notified countries/foreign-State orders | Unrestricted offshore transfer clause |

### B. Legal Silence in Compliance Auditing

Access-control (ABAC) auditors check a combination of subject, object and action together with environmental information and apply a ‘fail-safe closed’ principle: if any value of an unknown attribute would result in denial, deny [7]. This works well for computer systems but not for policies, which specify what firms do, not all that they do not do. For example, firms with no child users will not include a section on child data. Interpreting this as non-compliance led to APLiance’s 100% failure rate.

By contrast, Ssense applies the Doctrine of Affirmative Duty. Liability arises in only two situations: (a) a policy specifies an unlawful practice (for example, indefinite archiving); or (b) a policy omits a mandatory disclosure which all fiduciaries must provide, such as DPO/grievance contact details. Conditional requirements (for example, child consent and cross-border provisions) are breached only when firms actually perform the relevant activity.

### C. Technical Preliminaries

Base model. Qwen2.5-7B-Instruct [10] is a 28-layer decoder-only Transformer that uses grouped-query attention, SwiGLU activations and rotary position embeddings.

LoRA and rsLoRA. Full fine-tuning updates all model weights. LoRA [13] instead learns a low-rank update ∆W = sBA, with A ∈Rr×din and B ∈Rdout×r, where rank r ≪d. Standard LoRA sets s = 𝛼/r, which shrinks gradients as r increases [11]. Rank-stabilised LoRA defines

$$\Delta W = \frac{\alpha}{\sqrt{r}}\,BA \tag{2}$$

so that update variance does not depend on r. Large ranks (r = 128, 𝛼= 128; effective scale 11.31 in the released auditor adapter) can then encode cross-clause legal relations without causing training problems.

SimPO. Supervised fine-tuning (SFT) trains a model for a given task but tends to over-flag harmless clauses and produce wordy, courteous errors. Simple Preference Optimisation [12] evaluates a desirable response yw and an undesirable one yl using length-normalised log-likelihoods, without a reference model:

$$\mathcal{L}_{SimPO} = -\mathbb{E}\left[\log\sigma\left(\frac{\beta}{|y_w|}\log\pi_\theta(y_w|x) - \frac{\beta}{|y_l|}\log\pi_\theta(y_l|x) - \gamma\right)\right] \tag{3}$$

Here 𝛽scales the reward and 𝛾is a minimum required margin. Unlike DPO [14], no frozen model copy is stored, and division by |y| prevents the model exploiting length as a proxy for quality [12]. FLAME [15] separately analyses wordiness and factuality in alignment.

Grammar-constrained decoding. An output schema is compiled into a pushdown automaton using XGrammar [16]. At each step t, only those vocabulary tokens u permitted by the automaton state St (not the Subtlety Score S in Eq. (9)) retain their logit values:

$$M_t(u) = \begin{cases}0 & u \in \mathcal{V}_{valid}(S_t)\\ -\infty & \text{otherwise}\end{cases} \tag{4}$$

As a result, neither malformed JSON nor invented violation names can be produced, giving 100.0% schema validity.

## III. Related Work

Legal language models. Dahl et al. found hallucinations in 58% (GPT-4) and 88% (Llama 2) of verifiable U.S. federal court-case queries [5]. LegalBench [17], covering 162 reasoning tasks, identifies poor multi-step reasoning in general models. Specialised legal language models and question-answering tools include SaulLM-7B [18], DISC-LawLLM (LawLLM) [19] and an interpretable statutory question-answering system [20]. Indian work draws upon court text and general legal tasks: In-LegalBERT [8], Aalap [9] and the multi-task benchmark IL-TUR [21]. None of these audits contracts against the DPDP Act.

Synthetic data, alignment and robustness. As there is no labelled DPDP corpus, we employ teacher-synthesised data. We use Self-Instruct [22], explanation-trace distillation [23] and reflexion-style loops [24] to do so. However, recursive synthetic training can cause model collapse [25], so we retain real text and remove overlap between training and test sets [26]. For alignment we use reference-free SimPO [12], avoiding the reference model copy that DPO [14] requires. As shown by FLAME [15], standard alignment can lead models to hallucinate unfamiliar facts and to prefer verbosity over factuality. Web-retrieved text may also carry indirect prompt injection [27], though preference-based training can reduce that risk [28].

Privacy-policy analysis. OPP-115 [29] and Polisis [30] analyse organisations’ data practices but do not verify legal compliance. More recently, some tools check GDPR [31], [32] and CCPA [33] policies. Again, none addresses open-world silence.

DPDP auditing. APLiance [7] (GPT-5.4-mini + ABAC, Sections 1–7) achieved 94.5% base-attribute accuracy (precision and recall 96.1%; TP = 272, TN = 106, FP = 11, FN = 11) across 25 policies and 16 attributes (400 decisions). However, it achieved only 64.0% accuracy on unambiguous consent (recall 14.3%, 1/7; printed as 0.14 in Table 3 of [7]) and 76.0% on easy withdrawal. Under strict rules none of the 25 policies passed; 3 passed after bypassing two Eighth Schedule language attributes and the Board-complaint notice, and 20 passed after also relaxing unambiguous consent and easy withdrawal. Table II compares capabilities.

Evaluation. LLM judges [34], [35] lean towards favourable verdicts and require calibration against experts. Significance tests [36], Wilson intervals for small samples [37] and paired bootstrap [38] provide confidence ranges. Reading burden [39] assesses how easy an explanation is to understand.

Cross-Domain Synthesis. Table III summarises what each research area contributes to Ssense and where transfer to statutory DPDP auditing stops.

## IV. Research Gap and Novelty

### A. Research Gaps

As shown in Table III, there is evidence to support each component of Ssense, but previous work has not combined them for statutory auditing. We identify six research gaps (G1–G6) in Table IV, with our response and evaluation metric for each. Table V lists those we do not address.

### B. Novelty Statement

Table VI details the novel aspects of this work and how they differ from the closest existing system. Novelty arises from integrating statute-based training, a silence-aware reasoning rule, deterministic checks and a set of metrics to evaluate each of these; none of the constituent libraries (LoRA, SimPO and XGrammar) is claimed as novel.

## V. Legal Formalization

### A. From Statute to a 26-Node Taxonomy

Not every legal provision can be breached by a firm in a public policy. Sections 18–26 (Data Protection Board), 29– 32 (Appellate Tribunal, ADR and voluntary undertakings) and 34–44 (miscellaneous and government powers), with Rules 17– 22 (Board constitution, digital office, appeals and government information requests; the notified Rules also include Rule 23), govern state machinery. Let S = {1, . . . , 44} be the Act’s sections and R = {1, . . . , 23} the notified Rules checked by the evaluator (procedural state provisions R17–23 are excluded from fiduciary-binding liability where applicable). The ‘fiduciary’ universe excludes these state provisions:

$$\mathcal{U}_{fid} = \big(\mathcal{S}\setminus(\mathcal{S}_{18\text{–}26}\cup\mathcal{S}_{29\text{–}32}\cup\mathcal{S}_{34\text{–}44})\big)\cup(\mathcal{R}\setminus\mathcal{R}_{17\text{–}22}) \tag{5}$$

From Ufid a 26-class violation taxonomy V26 is defined, enforced by the output schema. Each class is expressed conceptually as a quadruple:

$$v = \langle\sigma(v), \rho(v), \mu(v), \omega(v)\rangle \tag{6}$$

where 𝜎is the governing section, 𝜌the enforcing rule or schedule, µ ∈{O, P, Perm, S} the modality and 𝜔 ∈{30, 20, 10, 5} the conceptual risk weight aligned with the Act’s Schedule [See Section 33(1)]. (The statutory retrieval tree spans 143 entries across DPDP Rules 1–23 mapping to 18 of the 26 types; the output schema enforces all 26 types.) Table VII lists all 26 violation types.

### B. Extraterritorial Scope

Sites outside India are also bound by Section 3(b) where they process digital personal data to provide goods or services to Data Principals in India. Four common problems have been recognised on global sites: (1) ‘legitimate interest’ used to justify commercial tracking (LEGITIMATE_ USES_ABUSE); (2) one-click acceptance with ‘ticket’-based opt-out (CONSENT_MECHANICS_VIOLATION); (3) ‘retain indefinitely’ clauses (DATA_RETENTION_LIMIT_ EXCEEDED); and (4) English-only notices (LANGUAGE_ ACCESSIBILITY).

### C. Computing Legal Silence

There are two types of obligations. Mandatory affirmative disclosures Taff (notice §5, withdrawal §6(4), erasure §8(7), safeguards §8(5), grievance §13) must always appear. Conditional duties Tcond apply only where triggered. The omission risk of a policy P is:

$$\text{OmRisk}(P) = \sum_{t\in T_{aff}} w_t\,\mathbb{I}(t\notin P) + \sum_{s\in T_{cond}} w_s\,\mathbb{I}\big(s\notin P \wedge \text{Trigger}(s,P)\big) \tag{7}$$

where I(·) is the indicator function and wt, ws ≥0 are omission-risk weights (distinct from the violation weights 𝜔(v) in Eq. (6)). Each finding undergoes a three-part process: (1) Active claim: quote verbatim evidence E from the policy; (2) Statute mapping: map E to v ∈V26 and 𝜎(v); (3) Legal justification: derive 𝛿 = Deduce(E |= ¬DPDP(𝜎)). If E = ∅, or a finding rests only on unstated practice under a conditional rule, omission_check is set to true and the finding is removed before the report is returned. This constitutes the Affirmative Duty Silence Filter.

### D. Trust and Subtlety Scores

Each report carries two bounded integer scores in [0, 100]. Conceptually, the Trust Score begins at 100 and is reduced by the weight of each confirmed violation vk:

$$T = \max\left(0,\ 100 - \sum_{k=1}^{|V_{final}|}\omega(v_k)\right) \tag{8}$$

**Table II. What Ssense can do compared with earlier systems**

| System | Legal scope | Domain-tuned | Open weights | Decision method | Silence handling | Rule backstop | On-device |
|---|---|---|---|---|---|---|---|
| OPP-115 / Polisis [29], [30] | None (descriptive) | No | N/A (corpus / CNN) | Practice labels | Not applicable | No | No |
| Liu et al. [31] | GDPR Art. 13 | Fine-tuned BERT | No | Rule layer | Yes/no disclosure test | No | No |
| CompLicy [32] | GDPR | No (rules) | N/A (rule parser) | 89 terms | None | No | No |
| C3PA [33] | CCPA | N/A (corpus) | N/A (dataset) | Category tree | None | No | No |
| APLiance [7] | DPDP §1–7 | No (GPT) | No | ABAC rules | Conservative unknown rule; 0/25 pass (incl. 8th-Sched./Board rules) | Rule engine | No (cloud API) |
| Ssense (ours) | DPDP, 26 types (Rules 1–23) | Yes (rsLoRA + SimPO) | Yes | 26-node taxonomy + RAG | Affirmative Duty Silence Filter | Yes | Yes |

**Table III. Evidence map: what the literature supports and where transfer stops**

| Research line | Key techniques | Role in Ssense | Limitations |
|---|---|---|---|
| Legal LMs and benchmarks [5], [8], [9], [17]–[21] | Domain pre-training, legal syllogism prompting, statutory QA, hallucination profiling | Adapter design, legal reasoning format, citation-fidelity evaluation | Prior models target court judgments, foreign law, or general QA rather than DPDP policy auditing |
| Privacy-policy analysis [7], [29]–[33] | Practice corpora, classifiers, GDPR/CCPA rule extractors, ABAC compliance | Clause categorization, regulatory mapping, replication baseline design | OPP-115/Polisis are descriptive; GDPR/CCPA differ from DPDP; APLiance penalizes silence |
| Synthetic data & decontamination [22]–[26] | Self-Instruct, explanation traces, feedback retries, collapse control, deduplication | Data Forge generation, deterministic retry checks, train–test isolation | Teacher traces inherit bias and are not ground truth without deterministic validation |
| Preference alignment & robustness [12], [14], [15], [27], [28] | Reference-free SimPO, factuality-aware alignment, injection-hardening optimization | Reducing over-calling, citation fabrication, and indirect prompt injection | Alignment alone cannot guarantee valid schemas or zero hallucinations at inference |
| Long context & structured decoding [6], [16] | Position-aware prompt placement, pushdown-automaton grammar masking | Edge placement of retrieved statutes and 100% schema conformance | Grammar guarantees syntax and valid enums, not substantive legal correctness |
| Evaluation & readability [34]–[39] | Paired significance tests, Wilson CIs, bootstrap intervals, reading burden | Reproducible real-policy evaluation protocol (McNemar, Wilson CIs, bootstrap) | Generic NLP metrics miss statute hallucination, foreign-law bleed, and coverage limits |

**Table IV. Research gaps (G1–G6) and Ssense’s responses**

| Gap | Prior shortfall | Our solution | Evidence |
|---|---|---|---|
| G1 | No open-weights model evaluated on DPDP compliance; Indian legal NLP covers court text [8], [9] and DPDP audits use unadapted cloud models [7] | Controlled comparison of unadapted `Qwen2.5-7B-Instruct` vs. rsLoRA/SimPO `audit-model-final-adapter` under a shared neuro-symbolic stack | Negative finding on aggregate F1: `adapter` trails `base` (`0.053` vs. `0.287` single-chunk; `0.359` vs. `0.568` strict 5-bucket RAG; cluster `p = 0.0009`, `p_holm = 0.229`, Tables XI, XVIII) |
| G2 | Silence cannot be separated from breach; APLiance flags conservative unknowns | Three-step chain with Affirmative Duty Silence Filter + active-claim rules | Post-hoc `DPDP-M06` omission rule accounts for 23/25 deterministic FPs; removing it lifts precision `0.561 → 0.938` (isolated `p = 1.94×10⁻⁵`, §VIII-D) |
| G3 | Long policies cause missed explicit clauses [6] | 5-bucket RAG (`54.3%` unique / `68.8%` union) + Symbolic Rule Backstop, `V_final = V_SLM ∪ V_rule` | `base` + active rules vs. `base`: **+16 TP, 0 FP** (`p_holm = 2.75×10⁻⁴`); `adapter`: **+25 TP, +1 FP** (`p_holm = 8.05×10⁻⁶`, Table XVIII) |
| G4 | Invented enums and invalid JSON in free-form output | Pushdown-automaton decoding [16] (vLLM path only) + explicit 4-key template + repair | Single-chunk `0/28` → 5-bucket **99.3% raw JSON / 98.6% strict schema** (`base`), **98.6% / 83.6%** (`adapter`, Table XIX; no grammar mask on RTX 3060 path) |
| G5 | Extraterritorial evasion under §3(b): generic GDPR/US notices hide Indian breaches | Taxonomy tied to Indian sections; closed §7 list; statute & foreign-law verifier | **100.0%** syntactically in-range DPDP citations (`198/198` strict base, `97/97` strict adapter); **0** verified foreign-law citations (Table XIX) |
| G6 | Citizen-facing DPDP explanations lack statutory provenance (hallucination risks [5] beyond non-Indian QA [20]) | Dialogue adapter grounded in hybrid retrieval and stored audit summaries | Implemented in serving stack; dedicated citizen-QA evaluation is future work |

In the serving runtime, clean policies score 100, and non-empty violation sets use discrete deductions d(vk) ∈{15, 12, 10, 8} (15 for major breaches, 12 for LEGITIMATE_USES_ABUSE, 10 for notice/retention/security/grievance/processor, 8 default) with a floor of 5:

$$T_{rt} = \begin{cases}100 & |V_{final}| = 0\\ \max\left(5,\ 100-\sum_k d(v_k)\right) & \text{otherwise}\end{cases} \tag{8a}$$

while evaluation scoring weights the severity-weighted F₁^ω via {CRITICAL: 1.0, HIGH: 0.8, MEDIUM: 0.6, LOW: 0.4}.

The Subtlety Score measures how well a breach is hidden within dense wording. It uses the normalised parse-tree depth, Depth(Ev) ∈ [0, 1], and the proportion of modal and hedging words, Hedge(Ev) ∈ [0, 1]:

$$S = \begin{cases}0 & |V_{final}| = 0\\ \min(100,\bar{s}) & |V_{final}| > 0\end{cases},\qquad \bar{s} = \frac{1}{|V_{final}|}\sum_{v\in V_{final}}\big(50\,\text{Depth}(E_v) + 25\,\text{Hedge}(E_v)\big) \tag{9}$$

Since 50 · Depth + 25 · Hedge does not exceed 75 on [0, 1]2, the effective range of S is [0, 75] ⊂[0, 100] (consistent with the runtime fallback of 75 when subtlety_score == 0 on a violating policy).

As set out in the Act’s Schedule [See Section 33(1)], maximum penalties are INR 250 crore for failing to maintain reasonable security safeguards (§8(5)); INR 200 crore each for breach notification (§8(6)) and children’s data (§9); INR 150 crore for SDF obligations (§10); INR 50 crore for any other provision or Rule (e.g., §5–§7, §8(7), §11–§13, §16); INR 10,000 for Data Principal duties (§15); and up to the applicable §28 penalty for breaching a voluntary undertaking (§32).

**Table V. Limits of scope: gaps Ssense does not close**

| Limit | Boundary | Status |
|---|---|---|
| Other languages | Only English text is audited; non-Latin scripts (≥ 30% per line) are filtered out | Study E6 |
| What firms say versus what they do | We audit published terms, not backend data flows or hidden sharing | Built-in limit |
| Later circulars | Taxonomy follows the Act and Rules as notified; later circulars are not hard-coded | Re-index; no retraining |
| Policy changes | One-time snapshots; later revisions are not tracked | Study E4 |
| How citizens respond | Readability is quantified automatically; broader citizen comprehension trials remain | Study E5 |

**Table VI. What is new compared with the closest earlier work**

| No. | Contribution | Type | Prior approach | Our advance |
|---|---|---|---|---|
| N1 | Ssense-DPDP-7B, open-weights DPDP Law-LM | Model | Prompted cloud GPT [7]; Indian legal models target court text [8], [9] | First DPDP-aligned 7B model, auditor plus dialogue PEFT adapters (optional BF16 merge) |
| N2 | 26-node taxonomy with Schedule weights | Formalization | Sections 1–7, 16 attributes [7] | Fiduciary-facing Act and Rules (Rules 1–23) mapped to section, rule, modality, and penalty tier |
| N3 | Affirmative Duty Silence Filter | Method | Closed-world rule: unknown means violation [7] | Three-step chain + empirical omission ablation (`DPDP-M06`: 23/25 deterministic FPs; active-claim precision `0.938`) |
| N4 | Rule backstop with safe-harbor lookarounds | Method | Pure model or pure rules | Union `V_final = V_SLM ∪ V_rule` (`scl_regex`: `10 TP / 0 FP`; `statutory_engine_no_m06`: `30 TP / 2 FP` in `run3`) |
| N5 | Preference data from injected legal defects | Training | General preference optimization [12] and factuality-aware alignment [15] | Over-call, under-call, and fake-citation outputs as rejected pairs |
| N6 | Log-backed evaluation harness | Evaluation | Synthetic tests or unlogged point estimates | `run_real_eval.py`, `eval_multi_layer.py`, `eval_sota_baselines.py`, `generate_industry_benchmark_report.py` with SHA-256 manifests |
| N7 | Transparent uncertainty & failure reporting | Evaluation | Bare point estimates (contrary to NLP testing guidance [36]) | Bootstrap 95% CIs, Wilson 95% CIs / UCB95 [37], exact two-sided McNemar tests, real error analysis |
| N8 | Client interface with citation-linked scores | System | Remote pass/fail output | Browser extension showing tiered findings and a grounded dialogue co-pilot (Sec. IX) |

**Table VII. The 26-node violation taxonomy V₂₆** (conceptual weight ω: Critical 30, High 20, Medium 10, Low 5)

| Area | Violation types (weight) | Governing provisions (§, R) |
|---|---|---|
| Consent | `CONSENT_NOT_FREE_OR_SPECIFIC` (20), `CONSENT_MECHANICS_VIOLATION` (20), `CONSENT_MANAGER_OBSTRUCTION` (10), `PENALTY_AVOIDANCE` (20) | §6(1), §6(4), §6(7)–(9); R4 (penalties: §33) |
| Notice & Board orders | `NOTICE_INADEQUATE` (10), `LANGUAGE_ACCESSIBILITY` (5), `BOARD_COMPLIANCE_VIOLATION` (10) | §5(1), §5(3), §6(10); R3 (Board inquiries: §27–§28) |
| Purpose & retention | `PURPOSE_LIMITATION_VIOLATION` (20), `DATA_RETENTION_LIMIT_EXCEEDED` (20), `ERASURE_NOTICE_PERIOD_VIOLATION` (10), `LEGITIMATE_USES_ABUSE` (20), `ILLEGAL_EXEMPTION_CLAIM` (20) | §7, §8(7), §12(3), §17; R8 (Third Schedule), R16 (Second Schedule) |
| Vulnerable & cross-border | `CHILD_CONSENT_VIOLATION` (30), `CROSS_BORDER_TRANSFER_VIOLATION` (30), `SCOPE_APPLICATION_EVASION` (30), `SDF_DATA_LOCALIZATION_VIOLATION` (30), `SDF_OBLIGATIONS_MISSING` (20), `ALGORITHMIC_PROFILING_SDF` (20) | §3(b), §9, §10, §16; R10–R13, R15 (localization: R13(4)) |
| Security & accountability | `SECURITY_SAFEGUARDS_MISSING` (10), `BREACH_NOTIFICATION_FAILURE` (20), `LOG_RETENTION_MANDATE_VIOLATION` (10), `PROCESSOR_ACCOUNTABILITY_VIOLATION` (10), `DATA_ACCURACY_COMPLETENESS_VIOLATION` (5) | §8(2), §8(3), §8(5), §8(6); R6, R7, R8(3) |
| Rights & grievance | `GRIEVANCE_REDRESSAL_INADEQUATE` (10), `RIGHTS_IMPLEMENTATION_VIOLATION` (10), `APPEAL_PROCESS_VIOLATION` (5) | §11–§14; R9, R14 (appeals: §29, R22) |

## VI. Model Architecture and Training

### A. System Overview

Our system comprises four parts (Fig. 1): (i) a policy normaliser which processes web text; (ii) the fine-tuned Ssense-DPDP-7B with retrieved statute context; (iii) a Symbolic Rule Backstop of deterministic rules; and (iv) a grammar-constrained writer that emits JSON verdicts. A second, separate dialogue adapter explains the findings to citizens.

![Fig. 1](docs/paper/figures_verified/fig1_overall_architecture.png)

*Fig. 1. Ssense architecture (ML view): the Silence Filter, Rule Backstop union, and constrained decoding produce the verified report.*

### B. Statutory Retrieval

The Act, Rules and Schedules are divided at legislative boundaries into 237 chunks, each keeping its parent section. Two indices run in parallel: BM25 [40] (k1=1.5, b=0.75) for exact terms such as “Section 6(4)”, and dense BGE embeddings (BAAI/bge-small-en-v1.5, 384-dim [41]) for paraphrases such as “withdraw without friction”. This follows retrieval-augmented generation [42]. Before fusion, a relevance guard requires max Sdense ≥0.52 and either max SBM25 ≥ 4.5 or max Sdense ≥0.60, and excludes applies_to == "state" chunks from commercial audits. Results are combined by Reciprocal Rank Fusion [43] with krrf = 60, using zero-indexed ranks:

$$\text{RRF}(c) = \sum_{m\in\{BM25,\,Dense\}}\frac{1}{k_{rrf}+\text{rank}_m(c)+1} \tag{10}$$

Fusion processes the top 50 candidates, truncated to 25, which a cross-encoder (BAAI/bge-reranker-v2-m3 [44]) then re-ranks. Retrieved provisions are inserted within <retrieved_statutes> tags at the prompt edges, where attention is strongest [6]. Retrieval-augmented fine-tuning (RAFT) [45] informs the retrieval-grounded dialogue setup.

### C. Data Forge: Synthetic Training Data

As there is no public DPDP-labelled policy corpus, we built one in three stages (Fig. 2):

1) Generate. A Qwen2-72B-Instruct ‘teacher’ [46] reads real policy excerpts with retrieved statutes and writes audits in the three-step format, following self-instruction [22], explanation-trace distillation [23] and legal syllogism prompting [19], with legal-domain adaptation [18].
2) Filter and regenerate. A deterministic checker discards outputs with invalid JSON, incorrect omission logic or non-existent sections. Failures are regenerated with feedback on their errors [24].
3) Decontaminate. Real text is retained to prevent collapse [25], and MinHash [47] 7-gram word-shingle LSH eliminates train–test overlap [26].

For preference pairs, hidden defects (buried indefinite retention, bundled consent) were designed to yield rejected outputs yl paired with verified chosen audits yw. A preserved format-check record notes 399/399 SFT and 399/399 preference records were structurally well formed; however, the original `.jsonl` training files are no longer on disk, so overlap with test policies could not be checked.

### D. Two-Adapter Training

We train two rsLoRA adapters on all seven linear projections (q, k, v, o, gate, up, down) and align each with SimPO. The auditor needs strict factuality (high 𝛽), while the dialogue adapter needs fluency (lower 𝛽). After training, the auditor adapter is merged into the base weights and released as Ssense-DPDP-7B (BF16 safetensors). Table VIII lists the exact specifications.

![Fig. 2](docs/paper/figures_verified/fig2_training_alignment_pipeline.png)

*Fig. 2. Training pipeline: Data Forge synthesis, SFT, SimPO alignment, and merged open-weights export.*

**Table VIII. Architecture, training, and retrieval specifications for the two adapters**

| Property | Forensic auditor | Citizen dialogue |
|---|---|---|
| Base model | Qwen2.5-7B-Instruct [10] | Same |
| Context window | 8,192 tokens (training); 4,096 tokens (`run3` 4-bit inference) | 4,096 tokens |
| Output format | Schema JSON (vLLM path only; HF RTX 3060 path has no grammar mask) | Markdown reasoning |
| rsLoRA r/α | 128 / 128 (scale 11.31) | 64 / 16 (scale 2.00) |
| SimPO β/γ | 2.0 / 0.5 | 1.0 / 0.5 |
| Optimizer | AdamW (fused, wd = 0.05), LR 1.5 × 10⁻⁵ (SFT, 4 ep.) / 5 × 10⁻⁶ (SimPO, 2 ep.), cosine decay (min_lr_rate=0.1) | Same + NEFTune (α = 5) [48] |
| Teacher model | Qwen2-72B-Instruct (FP8) [46] | Same |
| Retrieval stack | BM25 [40] + BAAI/bge-small-en-v1.5 (384-dim, 237 chunks) [41], RRF k = 60 [43], bge-reranker-v2-m3 [44] | Same |
| Decontamination | Designed for MinHash [47] 7-gram filtering; original `.jsonl` files unavailable, so test overlap could not be checked | Same |
| Release artifact | Merged BF16 weights + PEFT adapter | LoRA adapter + merged |

### E. Output Contract and Rule Backstop

The auditor returns JSON with four top-level fields: global_ legal_reasoning, violations, dpdp_trust_score and subtlety_score. Each violation includes the three-step chain and an omission_check flag (Fig. 3).

A neural model can miss a plainly worded clause in a long text. For each type v, the Symbolic Rule Backstop therefore applies a regular expression Rv, guarded by negation and conditional safe-harbour lookarounds Hv (for example, permitting retention tied to legal compliance mandates). The final verdict is the union:

$$V_{final} = V_{SLM}\cup\big\{v\in V_{SCL}\setminus V_{SLM} : \text{match}(\mathcal{T},R_v)\wedge\neg H_{safe}(\mathcal{T}_s)\wedge\neg H_{neg}(\mathcal{T}_p)\big\} \tag{11}$$

where Ts is the matched sentence and Tp is the clause prefix (where negation checking is enabled for pattern v).

The two layers fail in different ways. The model can hallucinate from silence but reads context; the rules ignore context but never overlook explicit text. The Silence Filter and constrained decoding suppress false positives, the union prevents false negatives, and the safe-harbour lookarounds stop the rules raising new false alarms.

### F. Worked Example (Illustrative)

Clause A: “We may keep your order history and location data for as long as needed to improve our services.” Retrieval returns §8(7) and Rule 8 (erase when the purpose ends). Step 1: the quote is extracted verbatim. Step 2: it maps to DATA_RETENTION_LIMIT_EXCEEDED (conceptual High, 𝜔= 20) and the relevant section is noted. Step 3: the explanation is that “as long as needed to improve services” has no end, contradicting the legal requirement to erase data once its purpose is met. As the quote exists, it passes the filter and updates T = 100 −20 = 80.

Clause B: the policy makes no reference to children. The Section 9 duty is conditional and no child processing is claimed, so omission_check is true and any candidate finding is deleted. Clause C: “Transaction data is kept for five years as required under the PMLA.” A naive retention rule would match here, but the safe-harbour guard recognises the legal requirement and raises no flag.

![Fig. 3](docs/paper/figures_verified/fig3_three_step_deductive_chain.png)

*Fig. 3. Three-step deductive chain with the Affirmative Duty Silence Filter.*

### G. Constrained Output, Dialogue, and Security

Constrained decoding (Eq. (4)) is available on the vLLM serving path; on the consumer-GPU Hugging Face path (RTX 3060, evaluated in `eval/run1/`), no grammar mask is applied, so raw outputs are checked directly against `dpdp_schema.json` before `validate_and_repair_report()` runs (Table XV). The dialogue adapter reads precomputed audit summaries and answers in a concise mode (under 45 words) or a thinking mode (step by step over relevant sections). Policies are obtained from untrusted web pages, so input is cleaned by NFKC normalisation, control-character removal and adversarial-pattern detection, and a Shannon entropy filter screens chat prompts longer than 40 characters (flagging payloads with H(x) > 5.0 bits):

$$H(x) = -\sum_{c\in\Sigma(x)}\frac{\text{count}(c)}{|x|}\log_2\left(\frac{\text{count}(c)}{|x|}\right) \tag{11a}$$

Fetching enforces a 64,000-character extraction cap, 8 MB response cap, 20 s timeout, 6-redirect limit, private/metadata IP blocking and HMAC-SHA256 signed requests. For request coalescing and multi-tenant isolation, each job is deterministically keyed by TaskKey = SHA256(Op ∥UserID ∥Domain ∥ PromptState). Hybrid GPU/CPU latency follows:

$$T_{infer} = \sum_{i=1}^{L_{GPU}}T_{VRAM}(l_i) + \sum_{j=L_{GPU}+1}^{L_{total}}T_{RAM}(l_j) + \text{Overhead}_{transfer} \tag{11b}$$

Deployment note. Ssense-DPDP-7B runs locally on one consumer GPU (NVIDIA GeForce RTX 3060, 12 GB GDDR6) with BF16 `device_map="auto"` CPU/RAM offloading and 0 bytes cloud egress. In the frozen 9 GiB evaluation (`eval/run1/`, one audited section per policy, N = 30), measured generation times were min 198.4 s, median 229.3 s, mean 260.0 s, max 412.0 s (adapter) and min 67.4 s, median 193.2 s, mean 185.4 s, max 318.5 s (base). An 8 GiB smoke run (`prac02.txt`) finished in 353.73 s wall time (peak VRAM 9,617 MiB, min free 2,497 MiB across 171 `nvidia-smi` samples).

## VII. Evaluation Design and Novel Metrics

### A. Research Questions

- RQ1: How do the fine-tuned adapter (`audit-model-final-adapter`), unadapted `Qwen2.5-7B-Instruct`, and the deterministic regex backstop (`rules_only`) perform—each with and without rules—on real Indian consumer privacy policies across all 26 violation types?
- RQ2: How much full-policy recall loss comes from the frozen single-chunk server configuration (~2,800 chars), and how often do systems flag non-policy scrape artifacts?
- RQ3: Are extracted quotes grounded verbatim in the policy, do citations stay within DPDP Act/Rules bounds with no foreign-law bleed, and do raw outputs satisfy JSON syntax and `dpdp_schema.json` before repair?
- RQ4: What generation time, token count, and VRAM footprint occur on a single RTX 3060 (12 GB, CPU offload) relative to the frozen server’s 45 s timeout?

### B. Corpora and Isolation

We pre-registered and locked 30 real Indian consumer services (`eval/selected_companies_locked.csv`) across seven sectors (E-commerce/D2C: 5, Fintech: 5, Health/Fitness: 5, Education: 4, Social: 4, Travel: 4, Gaming: 3; large, mid, and small companies) **before** fetching any text, with zero content-based swaps (`eval/policy_sources.csv`). Independent QC flagged two scrape artifacts—`p008.txt` (Groww landing/TOC stub, 8,298 chars) and `p010.txt` (smallcase HTTP 404 page, 5,436 chars)—plus **one contaminated scrape (`p027.txt`, Thrillophilia)**, where line 82 (`char 9,976 / 29,809`, 66.5% of the file) contains an embedded third-party **Anheuser-Busch InBev (Belgium)** GDPR policy. Primary tables report **`N = 28`** (256 unique `(policy, type)` pairs, 357 findings across 20/26 enums) to match the frozen inference logs; Section VIII-C reports an isolated `N = 27` sensitivity check excluding `p027.txt` separately from post-audit deterministic-rule updates (under patched `statutory_engine.py`, active-claim precision reaches `32/32 = 1.000` [95% CI: `0.893, 1.000`] on **both** `N = 28` and `N = 27`, confirming that the 2 resolved false positives stem from the rule patch rather than excluding `p027.txt`). All **`N = 30`** frozen files appear in Table XIII. *(Supervised metrics measure agreement with the automated, AI-generated silver-standard reference set archived in `eval/ai_draft_labels/`; no human review was performed.)*

Contamination check. The original `.jsonl` training and preference-pair files are no longer present on disk, so overlap between training text and `eval/policies/` **could not be checked**, and no similarity score is claimed.

### C. Reference Annotations and Baselines

Supervised classification metrics are evaluated against **automated, LLM-assisted silver-standard reference annotations** (30/30 policies, 357 findings, 357/357 valid 26-enum types, 357/357 alphanumeric-normalized verbatim quotes, 0 duplicates, generated without access to `eval/run1/`, `eval/run2_option_a/`, `eval/run3_multilayer_4bit_1024/`, or `eval/sota_baselines/` outputs). No human inter-annotator agreement ($\kappa$) is reported. Evaluated baselines execute the deployed server code (`apps/slm-server/`): `rules_only` / `scl_regex_only`, `statutory_engine`, `Qwen2.5-7B-Instruct` (`base`), `audit-model-final-adapter` (`adapter`), and `Qwen/Qwen3.5-4B` (`--no-think`, 4-bit NF4). Commercial cloud APIs (`gpt-6-luna`, `gemini-3.8-flash`) and external corpora (`LegalBench`, `APLiance` private 25-policy set) were not executed on this corpus.

### D. Rationale for the Novel Metrics

Over 90% of text in a policy audit is compliant, so raw accuracy rewards predicting “no violation”, while overlap metrics (BLEU/ROUGE) disregard legal validity. Tables IX and X define the six-part legal evaluation suite.

Standard classification & violation matching. Conceptually, predicted findings pi = ⟨vi, ci, qi⟩are matched to gold findings gj by maximum-weight bipartite matching (Hungarian algorithm [52]):

$$\max_\pi\sum_i W_{i,\pi(i)},\qquad W_{ij}=\mathbb{I}(v_i=g_j.v)\,\text{Sim}_{cite}(c_i,g_j.c)\,\omega'(g_j) \tag{12}$$

where 𝜔′(gj) ∈(0, 1] is the normalised risk weight and Simcite ∈[0, 1] indicates agreement on citations. (The released evaluator performs greedy one-to-one matching on type and section, with severity weights 1.0, 0.8, 0.6 and 0.4.) We report Macro-F1, Micro-F1, Balanced Accuracy, MCC and Severity-Weighted F1:

$$F_1^\omega = \frac{2\sum_k\omega_k TP_k}{2\sum_k\omega_k TP_k+\sum_k\omega_k(FP_k+FN_k)} = \frac{2P_\omega R_\omega}{P_\omega+R_\omega} \tag{13}$$

Silence and safe harbours. Silence accuracy and Safe-Harbour Recognition Rate (SHRR) are defined as:

$$\text{Acc}_{sil}=\frac{TN_{sil}}{TN_{sil}+FP_{sil}},\qquad \text{SHRR}=\frac{1}{|S|}\sum_{s\in S}\mathbb{I}(\text{Recognized}(s)) \tag{14}$$

**Table IX. New metrics for evaluating legal compliance audits**

| Metric | Purpose | Failure it reveals | Gap in usual metrics |
|---|---|---|---|
| Severity-weighted F₁^ω | Detection quality weighted by Schedule-aligned risk weight | Missing a child-data breach counts the same as a minor notice defect | Plain F1 treats all classes alike |
| Silence accuracy (Acc_sil), OFA, SHRR | Staying quiet on lawful omissions; recognizing lawful overrides | Silence penalty; flagging PMLA or SEBI retention | Accuracy hides it in the compliant majority |
| VEGA / EQHR | Share of quotes found verbatim in the policy | Invented evidence | BLEU and ROUGE reward fluent fabrication |
| SHR / PCVR | Citations outside Sections 1–44 and Rules 1–23 | Invented section numbers | No notion of a valid legal universe |
| JCR | Foreign-law terms in Indian rationales | GDPR bleed (e.g., Art. 6(1)(f)) | Needs a jurisdiction-aware lexicon |
| SCR | Valid, parseable structured output | Broken JSON, invalid enums | Not a language-quality property |
| Trust / Subtlety Score | Penalty-weighted posture; evasive wording | Hidden breaches in dense legalese | Single-label scores cannot rank documents |
| Judge Bias, MAE, ρ, r | Judge generosity versus experts | Over-lenient automatic grading | Correlation alone ignores offset |

**Table X. The six-part evaluation framework**

| Part | Focus area (RQ) | Key metrics | Guiding question | Source |
|---|---|---|---|---|
| 1 | Finding violations (RQ1) | Macro/Micro-F1, F₁^ω, BalAcc, MCC | Does the system find the right violations, weighted by legal risk? | [17], [18] |
| 2 | Silence and safe harbors (RQ2) | Acc_sil, OFA, SHRR | Does it stay quiet when the law does not require speech? | [7] |
| 3 | Quote grounding (RQ3) | VEGA, EQHR | Is every quote really in the policy? | [29], [30] |
| 4 | Citation accuracy (RQ3) | SHR, PCVR, JCR, SCR | Are citations real, Indian, and well-formed? | [5], [19] |
| 5 | Judge reliability (RQ4) | MAE, bias, r, ρ, κ | Can the automatic grader be trusted? | [34], [35] |
| 6 | Readability gain (RQ5) | FRE, FKGL, reading time | Is the explanation easier to read? | [39], [50], [51] |

Evidence grounding. Every quote qi (length ≥3 characters in VEGA, ≥4 in EQHR) must appear in the source policy T after lowercase alphanumeric normalisation 𝜙(s):

$$\text{VEGA}=\frac{1}{M}\sum_{i=1}^{M}\mathbb{I}\big(\phi(q_i)\subseteq\phi(\mathcal{T})\big),\qquad \text{EQHR}=1-\text{VEGA} \tag{15}$$

Statute fidelity and jurisdiction. With $\mathcal{U}_{DPDP} = \{\text{Sections 1--44}\} \cup \{\text{Rules 1--23}\}$ and the 11-term foreign-law regex lexicon Cforeign (gdpr, ccpa, hipaa, article 17, article 22, right to be forgotten, california consumer, european union, general data protection regulation, copa, coppa):

$$\text{SHR}=\frac{1}{K}\sum_k\mathbb{I}(\text{ref}_k\notin\mathcal{U}_{DPDP}),\qquad \text{JCR}=\frac{1}{N}\sum_i\mathbb{I}(\exists c\in C_{foreign}: c\subseteq out_i) \tag{16}$$

with PCVR = 1−SHR and Schema Conformance Rate (SCR) quantifying parseable JSON with valid enums.

Judge calibration (planned, not executed in `eval/run1/`). Context faithfulness and statutory reasoning can be compared against human legal ratings by MAE, bias, Pearson r and Spearman 𝜌:

$$\text{MAE}=\frac1N\sum_{i=1}^N|s_{judge,i}-s_{human,i}|,\qquad \text{Bias}=\frac1N\sum_{i=1}^N(s_{judge,i}-s_{human,i}) \tag{17}$$

Cognitive lift. Flesch Reading Ease (FRE) [50] and Flesch– Kincaid Grade Level (FKGL) [51] compare original policies with Ssense summaries:

$$FRE = 206.835 - 1.015\,W/Se - 84.6\,Sy/W,\qquad FKGL = 0.39\,W/Se + 11.8\,Sy/W - 15.59 \tag{18}$$

where W, Se and Sy count words, sentences and syllables.

### E. Statistical Protocol

Paired comparisons use the exact two-sided binomial McNemar test [36] (plus continuity-corrected χ²_cc = (max(0, |b − c| − 1))² / (b + c)) via `scripts/mcnemar_and_timing.py`. Classification F1 bounds use 2,000-resample policy-level bootstrap 95% CIs (`seed = 0`). Proportions use 95% Wilson score intervals [37] (and one-sided 95% upper confidence bounds UCB95 for zero-error rows):

$$CI=\frac{\hat p+\frac{z^2}{2N}\pm z\sqrt{\frac{\hat p(1-\hat p)}{N}+\frac{z^2}{4N^2}}}{1+\frac{z^2}{N}} \tag{19}$$

Here z = 1.96 for 95% two-sided confidence, and bounds are clamped to [0, 1].

## VIII. Results

> **Evaluation Protocol & Single-Parser Convention:** All empirical figures in Section VIII are computed deterministically from archived RTX 3060 (12 GB) inference logs (`0 B` cloud egress) via `scripts/reproduce_section8_stats.py`, `ml/evals/run_real_eval.py`, and `scripts/eval_multi_layer.py`. We separate **(i) label-free structural and systems metrics** (verbatim grounding, syntactic citation range bounds, schema conformance, truncation, latency), **(ii) reference-scored comparisons** against the archived AI-generated silver-standard labels (`eval/ai_draft_labels/`; no human adjudication performed), and **(iii) post-hoc diagnostic ablations** (omission-rule removal, boilerplate forensics, verifier audits, and the exploratory dual-model union). **Strict `json.loads()` parsing serves as the single primary convention throughout prose and summary claims**; permissive JSON-extraction deltas appear only in explicit table footnotes. All 7 code/schema files hashed in the frozen `run3` manifests (and both entries in `Qwen3.5-4B`, which used an intermediate `clause_router.py` SHA) evolved during post-run audits; accordingly, post-audit deterministic-layer re-scores are explicitly labeled **hybrid** (frozen model JSONLs scored with patched deterministic code).

**Principal Findings (`N = 28`, 5-bucket RAG, 4-bit NF4, strict `json.loads()`):**
1. **Structural reliability (label-free):** `100.0%` of emitted DPDP references fall syntactically within §§1–44 and Rules 1–23 (`198/198` strict `base`, `97/97` strict `adapter`; `202/202` and `99/99` extracted; Wilson 95% CIs `≥ 0.963`). Note that syntactic range validity is distinct from substantive gold-section accuracy (`44.4%` `base` [`64/144`], `61.9%` `adapter` [`52/84`]). Raw pre-repair schema validity reaches `98.6%` (`base`) and `83.6%` (`adapter`) **without** grammar masking (enabled only on the vLLM serving path). Per-bucket latency stays `≤ 37.6 s` (`0/150` > 45 s; UCB95 `1.8%`), while sequential per-policy runtime averages `89.8 s` (`base`) and `80.5 s` (`adapter`) across matched `N = 28` valid policies (`28–30/30 > 45 s`).
2. **Primary backbone comparison (`base` vs. `adapter`, silver-standard):** Unadapted `base` substantially exceeds `adapter` on recall and Micro-F1 (`0.568` vs. `0.359`; cluster per-policy `ΔF1 = +0.217`, `d_z = +1.062`, Wilcoxon `p = 8.6 × 10⁻⁵`, sign `p = 0.00091`; cell-level McNemar `p_raw = 0.0382`, Holm-adjusted `p_holm = 0.229`). Forensics confirm healthy weight norms and trace `adapter`’s deficit to memorized compliant boilerplate (`40.7%` of buckets) and a training-prompt mismatch.
3. **Portable deterministic guardrail gains:** Removing the post-hoc-diagnosed `DPDP-M06` omission rule (`2 TP / 23 FP`) yields statistically significant Micro-F1 gains across every evaluated backbone under unified Holm correction (`k = 10`, `base`: `0.568 → 0.617`, `p_holm = 2.75 × 10⁻⁴`; `adapter`: `0.359 → 0.467`, `p_holm = 8.05 × 10⁻⁶`; `Qwen3.5-4B`: `0.493 → 0.544`, `p_holm = 0.0188`). An exploratory post-hoc dual-model union (`0.650`) does **not** significantly exceed `base` plus active rules (`0.617`, `p_holm = 1.000`, `p_raw = 0.736`).

### A. Overall Classification Results (N = 28 Valid Policies & Diagnostics)

**Table XI. Full-policy multi-label results (`eval/run1/`)** (N = 28 valid policies, 728 binary decisions, 256 positive pairs)

| Condition | TP | FP | FN | Precision | Recall | Micro-F1 [95% CI] | Macro-F1 (20 types) [95% CI] | BalAcc | MCC |
|---|---|---|---|---|---|---|---|---|---|
| `rules_only` (7 regexes) | 2 | 1 | 254 | 0.667 | 0.008 | 0.015 [0.000, 0.038] | 0.008 [0.000, 0.018] | 0.503 | 0.042 |
| `adapter_production/model` | 7 | 0 | 249 | **1.000** | 0.027 | 0.053 [0.023, 0.087] | 0.035 [0.015, 0.054] | 0.514 | 0.134 |
| `adapter_production/model+rules` | 9 | 1 | 247 | 0.900 | 0.035 | 0.068 [0.032, 0.101] | 0.042 [0.021, 0.062] | 0.517 | 0.136 |
| `base_production/model` | 47 | 24 | 209 | 0.662 | 0.184 | 0.287 [0.254, 0.326] | 0.145 [0.129, 0.171] | 0.566 | 0.214 |
| `base_production/model+rules` | 49 | 25 | 207 | 0.662 | **0.191** | **0.297** [0.260, 0.338] | **0.151** [0.131, 0.181] | **0.569** | **0.219** |

Notes: Mean trust scores (N = 28): `adapter/model` 95.71 (21/28 = 100); `adapter/model+rules` 94.46 (18/28 = 100); `base/model` 69.46 (1/28 = 100); `base/model+rules` 68.21 (1/28 = 100).

**Table XII. Chunk-scoped diagnostic** (N = 28, 49 unique gold pairs inside the single audited chunk only)

| Condition | TP | FP | FN | TN | Precision | Recall | Micro-F1 [95% CI] | Macro-F1 | BalAcc | MCC |
|---|---|---|---|---|---|---|---|---|---|---|
| `rules_only` | 0 | 3 | 49 | 676 | 0.000 | 0.000 | 0.000 | 0.000 | 0.498 | −0.017 |
| `adapter_production/model` | 3 | 4 | 46 | 675 | **0.429** | 0.061 | 0.107 [0.000, 0.222] | 0.052 | 0.528 | 0.142 |
| `adapter_production/model+rules` | 3 | 7 | 46 | 672 | 0.300 | 0.061 | 0.102 [0.000, 0.218] | 0.048 | 0.525 | 0.110 |
| `base_production/model` | 16 | 55 | 33 | 624 | 0.225 | **0.327** | **0.267** [0.165, 0.371] | **0.134** | **0.623** | **0.207** |
| `base_production/model+rules` | 16 | 58 | 33 | 621 | 0.216 | **0.327** | 0.260 [0.159, 0.365] | 0.129 | 0.621 | 0.200 |

Notes: The frozen `hybrid` server audited only 1 chunk per policy (mean 3,008 chars, range 2,483–3,584), covering 13.51% mean policy text (median 12.30%, 4.78%–27.21%, 0/28 fully covered) and 57/357 (15.97%) reference findings.

**Table XIII. Appendix — all frozen corpus files** (N = 30, including 2 scrape artifacts `p008.txt` and `p010.txt`)

| Condition | TP | FP | FN | Precision | Recall | Micro-F1 | Macro-F1 | MCC | Flags on 2 Artifacts |
|---|---|---|---|---|---|---|---|---|---|
| `rules_only` | 2 | 1 | 254 | 0.667 | 0.008 | 0.015 | 0.008 | 0.045 | 0 / 2 |
| `adapter_production/model` | 7 | 0 | 249 | 1.000 | 0.027 | 0.053 | 0.035 | 0.136 | 0 / 2 |
| `adapter_production/model+rules` | 9 | 1 | 247 | 0.900 | 0.035 | 0.068 | 0.042 | 0.139 | 0 / 2 |
| `base_production/model` | 47 | 27 | 209 | 0.635 | 0.184 | 0.285 | 0.145 | 0.212 | 2 / 2 (+3 FP) |
| `base_production/model+rules` | 49 | 28 | 207 | 0.636 | 0.191 | 0.294 | 0.150 | 0.217 | 2 / 2 (+3 FP) |

Notes: Matches unmodified `ml/evals/run_real_eval.py score` bit-for-bit. Neither `p008.txt` nor `p010.txt` is a genuine compliant policy; adapter’s 0/2 flags reflects its overall low firing rate (21/28 empty on valid policies), while base’s 2/2 flags show false alarms on non-policy boilerplate.

### B. Per-Violation-Type F1 and Counts (N = 28)

The 6 absent conditional/SDF enums (`ALGORITHMIC_PROFILING_SDF`, `APPEAL_PROCESS_VIOLATION`, `BOARD_COMPLIANCE_VIOLATION`, `CONSENT_MANAGER_OBSTRUCTION`, `SDF_DATA_LOCALIZATION_VIOLATION`, `SDF_OBLIGATIONS_MISSING`) had 0 gold examples and 0 predictions across all conditions.

**Table XIV. Per-violation-type counts and F1** (N = 28 valid policies, full policy)

| Violation Type | Gold (N) | In Chunk | `rules_only` (TP/FP/F1) | `base/model` (TP/FP/F1) | `adapter/model` (TP/FP/F1) | `adapter+rules` (TP/FP/F1) |
|---|---|---|---|---|---|---|
| `CONSENT_NOT_FREE_OR_SPECIFIC` | 27 | 5 | 0/0/0.000 | 15/1/0.698 | 0/0/0.000 | 0/0/0.000 |
| `PURPOSE_LIMITATION_VIOLATION` | 25 | 5 | 0/0/0.000 | 5/2/0.313 | 2/0/0.148 | 2/0/0.148 |
| `NOTICE_INADEQUATE` | 24 | 1 | 2/0/0.154 | 1/0/0.080 | 0/0/0.000 | 2/0/0.154 |
| `GRIEVANCE_REDRESSAL_INADEQUATE` | 23 | 1 | 0/0/0.000 | 2/1/0.154 | 0/0/0.000 | 0/0/0.000 |
| `RIGHTS_IMPLEMENTATION_VIOLATION` | 23 | 5 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 |
| `CONSENT_MECHANICS_VIOLATION` | 22 | 6 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 |
| `DATA_RETENTION_LIMIT_EXCEEDED` | 21 | 9 | 0/0/0.000 | 15/3/0.769 | 3/0/0.250 | 3/0/0.250 |
| `CHILD_CONSENT_VIOLATION` | 17 | 3 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 |
| `LEGITIMATE_USES_ABUSE` | 14 | 4 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 |
| `CROSS_BORDER_TRANSFER_VIOLATION` | 11 | 3 | 0/1/0.000 | 5/1/0.588 | 2/0/0.308 | 2/1/0.286 |
| `PENALTY_AVOIDANCE` | 10 | 0 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 |
| `PROCESSOR_ACCOUNTABILITY_VIOLATION` | 10 | 2 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 |
| `SCOPE_APPLICATION_EVASION` | 6 | 2 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 |
| `SECURITY_SAFEGUARDS_MISSING` | 6 | 0 | 0/0/0.000 | 4/16/0.308 | 0/0/0.000 | 0/0/0.000 |
| `ILLEGAL_EXEMPTION_CLAIM` | 5 | 0 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 |
| `BREACH_NOTIFICATION_FAILURE` | 4 | 2 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 |
| `DATA_ACCURACY_COMPLETENESS_VIOLATION` | 3 | 0 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 |
| `ERASURE_NOTICE_PERIOD_VIOLATION` | 2 | 1 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 |
| `LANGUAGE_ACCESSIBILITY` | 2 | 0 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 |
| `LOG_RETENTION_MANDATE_VIOLATION` | 1 | 0 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 | 0/0/0.000 |

Notes: Both `base` and `adapter` achieved **0 TP across all 18 violation types omitted from the frozen 8-type prompt** (`_DPDP_VIOLATION_TAXONOMY`).

### C. Grounding, Citations, Foreign-Law Bleed, JSON/Schema, and Agreement

**Table XV. Pre-repair output integrity with 95% Wilson CIs** (N = 28 real policies)

| Check | `adapter_production` | `base_production` |
|---|---|---|
| Quotes found verbatim in audited chunk / full policy | 9/11 (81.8%) [52.3%, 94.9%] | 68/75 (90.7%) [82.0%, 95.4%] |
| Valid DPDP citations (§§1–44, Rules 1–23) | 14/14 (100.0%) [78.5%, 100.0%] | 75/75 (100.0%) [95.1%, 100.0%] |
| Out-of-range / invalid citations | 0/14 (0.0%, UCB95 16.2%) | 0/75 (0.0%, UCB95 3.5%) |
| Raw outputs containing foreign-law terms | 0/28 (0.0%, UCB95 8.8%) | 0/28 (0.0%, UCB95 8.8%) |
| Strict raw JSON valid (no prefill `{`) | 0/28 (0.0%) — all omit `{` | 0/28 (0.0%) — all omit `{` |
| JSON valid after prompt prefill `{` (pre-repair) | 27/28 (96.4%) [82.3%, 99.4%] | 26/28 (92.9%) [77.4%, 98.0%] |
| Strict `dpdp_schema.json` valid (pre-repair) | 0/28 (0.0%) [0.0%, 12.1%] | 0/28 (0.0%) [0.0%, 12.1%] |
| Reports accepted after `validate_and_repair_report()` | 28/28 (0 rejected) | 28/28 (0 rejected) |
| Human inter-annotator agreement ($\kappa$) | Not reported (automated silver-standard reference annotations) | — |

Notes: Schema errors across all 30 chunks (`run1_schema_audit.json`): `adapter` had 1 JSON decode error (`p016.txt`), 26 omitting `subtlety_score`, 2 omitting `global_legal_reasoning`, and 1 disallowed root property reported as first schema error (`statute_reference` on `p012.txt`; `p002.txt` also carries root `statute_reference` alongside missing `subtlety_score`); `base` had 2 JSON decode errors (`p001.txt`, `p003.txt`) and 28/28 valid JSONs omitting `global_legal_reasoning`.

### D. McNemar Significance Tests

**Table XVI. Paired McNemar tests — single-chunk baseline** (N = 28 real policies, 728 binary decisions; frozen `docs/evaluation/metrics/run1_score_n28.json` — note re-running `scripts/mcnemar_and_timing.py` against patched working-tree rules removes the `p029.txt` regex FP and shifts `adapter vs. base` to `b=27, c=41, p=0.114` and `adapter+rules vs. rules_only` to `b=6, c=0, p=0.0313`)

| Comparison (A vs. B) | Scope | Only A right (b) | Only B right (c) | χ²_cc | Exact two-sided p |
|---|---|---|---|---|---|
| `adapter/model` vs. `base/model` | Full policy | 27 | 43 | 3.214 | 0.0722 (n.s.) |
| `adapter/model+rules` vs. `base/model+rules` | Full policy | 27 | 43 | 3.214 | 0.0722 (n.s.) |
| `adapter/model+rules` vs. `rules_only` | Full policy | 7 | 0 | 5.143 | 0.0156 |
| `adapter/model+rules` vs. `adapter/model` | Full policy | 2 | 1 | 0.000 | 1.0000 (n.s.) |
| `base/model+rules` vs. `base/model` | Full policy | 2 | 1 | 0.000 | 1.0000 (n.s.) |
| `adapter/model` vs. `base/model` | Chunk-scoped | 54 | 16 | — | 5.85 × 10⁻⁶ |

### E. Time per Section and Hardware Telemetry

**Table XVII. Measured generation time and VRAM on RTX 3060** (12 GB, BF16 + CPU offload)

| Run | VRAM cap | Sections | Min / Med / Mean / Max (s) | Total (s) | Avg In / Out tok | > 45 s timeout |
|---|---|---|---|---|---|---|
| `run1` `adapter_production` | 9 GiB | 30 | 198.37 / 229.27 / 260.04 / 412.00 | 7,801.21 | 1,103.0 / 105.0 | 30 / 30 |
| `run1` `base_production` | 9 GiB | 30 | 67.44 / 193.15 / 185.40 / 318.49 | 5,562.07 | 1,103.0 / 246.6 | 30 / 30 |
| `smoke` `adapter` (`prac01`, `prac02`) | 9 GiB | 2 | 194.88 / — / 236.66 / 278.43 | 473.31 | 1,086.0 / 57.0 | 2 / 2 |
| `smoke_8gb` `adapter` (`prac02`) | 8 GiB | 1 | WALL_SEC = 353.73 (EXIT = 0) | 353.73 | peak 9,617 MiB / min free 2,497 MiB | 1 / 1 |

Notes: 100% (30/30) of sections in both `run1` runs exceeded the frozen server’s 45 s timeout, which in the unpatched server returned a hardcoded fallback score of 75. Zero bytes were sent to external APIs.

### F. Error Analysis (Verbatim Examples from `eval/run1/`)

1) *Adapter misses inside audited chunk (FN):* `p001.txt` (Flipkart, `CONSENT_NOT_FREE_OR_SPECIFIC`, §6(1): *"By visiting our Platform or by providing your personal data, you consent..."*), `p011.txt` (Tata 1mg, §6(1): *"...deemed to have accepted... on your first use..."*), and `p014.txt` (BeatO, `PROCESSOR_ACCOUNTABILITY_VIOLATION`, §8(2), omitted from the 8-type prompt).
2) *Base false alarms (FP):* silence-fallacy fabrication on `p004.txt` and `p015.txt` (`"No mention of security measures or breach notification."`); affirmative-security inversion on `p006.txt` and `p007.txt` (driving 16 FPs on `SECURITY_SAFEGUARDS_MISSING`); and artifact flags on `p008.txt` (`"All rights reserved.Version: 8.3.4"`) and `p010.txt` (footer links).
3) *Ungrounded quotes:* both ungrounded `adapter` quotes (2/11) occurred in `p023.txt` (Reddit), where non-contiguous list items were joined with ellipses (`"..."`).
4) *JSON/schema defects:* `adapter` `p016.txt` (`"omission_check": False`), `p002.txt`/`p012.txt` (extra root key `"statute_reference"`), `base` `p001.txt` (`Unterminated string` truncation at 384 tokens), `base` `p003.txt` (unescaped `"cookies"`).
5) *Regex backstop FP:* `p029.txt` (Nazara) triggered `CROSS_BORDER_TRANSFER_VIOLATION` on a generic international-transfer clause with no restricted §16(1) country.

### G. Summary of Findings & Option A Re-Run (`eval/run2_option_a/`)

On the frozen production baseline (`eval/run1/`, N = 28 valid policies), `adapter/model` records Precision 1.000 (7/7), Recall 0.027, Micro-F1 0.053 and MCC 0.134 vs. `base/model` Precision 0.662, Recall 0.184, Micro-F1 0.287 and MCC 0.214 (McNemar p = 0.0722 full policy; p = 5.85 × 10⁻⁶ chunk-scoped favoring adapter on accuracy via FP suppression). Both models achieve 100.0% valid DPDP citations (14/14 adapter; 75/75 base) and 0/28 foreign-law mentions (UCB95 8.8%), while failing strict pre-repair schema checks (0/28) and exceeding the 45 s timeout (30/30).

*Why recall is bounded — single-chunk oracle ceiling.* Because the frozen `hybrid` server reads only 1 chunk (`13.51%` mean chars), only 49/256 unique `(policy, type)` pairs (57/357 findings) appear in the audited chunk. Even a 100%-perfect oracle inside that chunk is mathematically capped at **Recall = 0.191** and **Micro-F1 = 0.321**. Unadapted `base` `run1` (`0.287` Micro-F1) already reached ~89% of that ceiling.

*26-type single-chunk diagnostic (`eval/run2_option_a/`, `merge_and_unload()`, `max_new_tokens = 1024`, cleaned `eval/policies_v2/`):* Key verified outcomes on the single-chunk configuration:
- **Speed:** `base` averaged **90.9 s/section across `N = 28`** (`91.5 s` across all `N = 30`, 2.0× faster than `run1`’s `N = 30` mean of `185.4 s` despite a 70% longer 26-type prompt).
- **Grounding & citations:** `adapter` quote grounding rose from 81.8% (9/11) to **100.0% (12/12)** (12/12 non-empty DPDP citations syntactically in-range; 1 empty root `""`); `base` prefill JSON validity hit **100.0% (28/28)** with **97.3% (36/37)** grounded quotes, **100.0% (37/37)** in-range citations, and 0/28 foreign-law mentions.
- **Regex backstop fix:** `rules_only` dropped the `p029.txt` cross-border FP (`2 TP / 1 FP` → **`2 TP / 0 FP`**, Precision = 1.000).
- **Base key-format bug & gain:** Because the initial 26-type prompt omitted an explicit JSON template, unadapted `base` emitted flat root keys (22/30) or `"violation_details"` (7/30) rather than `"violations"` (strict scorer dropped findings to `0`); key-normalized `base` moved from Precision 0.662 (24 FP, MCC 0.214) to **Precision 0.919 (3 FP, MCC 0.275)** full-policy and **Micro-F1 = 0.349, Macro-F1 = 0.226, MCC = 0.312** chunk-scoped. An explicit 4-key JSON template was added before the 5-bucket evaluation.
- **Adapter conservatism root cause:** Inspection of the earlier training-data generator explains why `adapter` returned empty arrays on **21/28 (`run1`)** and **24/28 (`run2`)** valid policies: compliant SFT targets shared a fixed boilerplate prefix (`"No explicit, active..."`), and training used a 1-line system prompt rather than the stricter inference prompt. That prefix appeared in **21/30 (`20/28` valid; `run1`)** and **19/30 (`18/28` valid; `run2`)** adapter outputs.

### H. Multi-Layer 5-Bucket RAG-Grounded Neuro-Symbolic Evaluation (`eval/run3_multilayer_4bit_1024/`)

With model weights frozen (inference-time and deterministic-layer updates only; no retraining), we addressed all three single-chunk bottlenecks—13.51% single-chunk ceiling, CPU-offloaded latency, and missing explicit JSON template—by running `Qwen2.5-7B-Instruct` (`base`) and `audit-model-final-adapter` (`adapter`) in 4-bit NF4 (100% GPU-resident on the same RTX 3060 12 GB; ~6.6 GB VRAM base / ~9.5 GB adapter) over five semantic DPDP buckets (`max_chars_per_bucket = 6000`, `max_new_tokens = 1024`, `max_length = 4096`), grounded with statutory excerpts from `dpdp_act_tree.json` and paired with the expanded regex backstop (`scl_regex`) and full-policy deterministic rule engine (`statutory_engine.py`).

Across `eval/policies_v2/` (30/30 policies, 150/150 buckets), five-bucket routing produced a raw sum ratio of `102.5%` (due to paragraphs shared across buckets); **true unique paragraph coverage** is **`54.3%` micro (`68.8%` mean union across `N = 27`, `min = 42.4%` on `p005.txt`)**, raising the `N = 28` oracle unique `(policy, type)` quote-coverage ceiling from **49/256 = 0.191** in single-chunk runs to **192/256 = 0.750** (`max Micro-F1 = 0.857`; `173/343 = 50.4%` of quotes land in their target bucket). Both inference jobs completed normally (`base`: 45 m 30 s, 2,714.4 s; `adapter`: 40 m 19 s, 2,478.5 s). *(Subsequent post-run deterministic patches fixed RAG bucket starvation, contact-block scrubbing, exact-verbatim silence filtering on `p023.txt`, and `M04`/`M05`/`R12` regexes; offline hybrid scoring of the frozen JSONLs with those patched deterministic layers lifts `statutory_engine_no_m06` to **`32/32 = 1.000` [95% CI: `0.893, 1.000`]** on **both** `N = 28` and `N = 27`, confirming that the 2 resolved FPs came from the rule patch rather than excluding `p027.txt`.)*

**Table XVIII. Full-policy multi-layer neuro-symbolic results (`eval/run3_multilayer_4bit_1024/`, N = 28 valid policies, 728 binary decisions)**

| Condition | TP | FP | FN | Precision | Recall | Micro-F1 [95% CI] | Macro-F1 (20 types) [95% CI] | BalAcc | MCC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `scl_regex_only` (expanded backstop) | 10 | 0 | 246 | **1.000** | 0.039 | 0.075 [0.040, 0.110] | 0.040 [0.022, 0.060] | 0.520 | 0.160 |
| `statutory_engine_only` (incl. `DPDP-M06`) | 32 | 25 | 224 | 0.561 | 0.125 | 0.204 [0.146, 0.267] | 0.110 [0.082, 0.144] | 0.536 | 0.128 |
| `statutory_engine_no_m06` (excl. silence `M06`) | 30 | 2 | 226 | 0.938 | 0.117 | 0.208 [0.147, 0.277] | 0.103 [0.076, 0.137] | 0.556 | 0.263 |
| `adapter_raw` (5-bucket RAG, 4-bit) | 63 | 32 | 193 | 0.663 | 0.246 | 0.359 [0.292, 0.428] | 0.245 [0.193, 0.304] | 0.589 | 0.253 |
| `adapter_ver + scl + se_all` (harness default) | 85 | 54 | 171 | 0.612 | 0.332 | 0.430 [0.376, 0.485] | 0.298 [0.248, 0.359] | 0.609 | 0.264 |
| `adapter_raw + scl + se_no_m06` | 88 | 33 | 168 | 0.727 | 0.344 | 0.467 [0.413, 0.522] | 0.301 [0.255, 0.361] | 0.637 | 0.351 |
| `base_raw` (5-bucket RAG, 4-bit) | 129 | 69 | 127 | 0.652 | 0.504 | 0.568 [0.522, 0.612] | 0.350 [0.321, 0.396] | 0.679 | 0.384 |
| `base_ver + scl + se_all` (harness default) | 129 | 85 | 127 | 0.603 | 0.504 | 0.549 [0.493, 0.602] | 0.356 [0.322, 0.411] | 0.662 | 0.339 |
| `base_raw + scl` | 132 | 69 | 124 | 0.657 | 0.516 | 0.578 [0.528, 0.625] | 0.357 [0.328, 0.407] | 0.685 | 0.395 |
| `base_raw + scl + se_no_m06` | 145 | 69 | 111 | 0.678 | 0.566 | 0.617 [0.566, 0.664] | 0.384 [0.353, 0.437] | 0.710 | 0.440 |
| `dual_raw` (`base` ∪ `adapter`) | 153 | 85 | 103 | 0.643 | 0.598 | 0.619 [0.571, 0.667] | 0.419 [0.379, 0.484] | 0.709 | 0.425 |
| `dual_raw + scl + se_no_m06` *(exploratory post-hoc)* | 164 | 85 | 92 | 0.659 | 0.641 | 0.650 [0.603, 0.695] | 0.437 [0.398, 0.502] | 0.730 | 0.464 |
| `dual_inter` (`base` ∩ `adapter`, *exploratory*) | 39 | 16 | 217 | 0.709 | 0.152 | 0.251 [0.194, 0.307] | 0.154 [0.120, 0.195] | 0.559 | 0.214 |

Notes: Table XVIII uses **strict `json.loads()`** per bucket across all 13 rows (26-class `728`-cell denominator for `BalAcc`/`MCC`, 20 present classes for `Macro-F1`; see Table XXII-B for 20-class `560`-cell comparisons and majority dummies). Permissive JSON extraction (`extract_json_object()`, salvaging truncated buckets) shifts `base` raw to `TP=130, FP=71, P=0.647, R=0.508, uF1=0.569, mF1=0.351, MCC=0.382`, `adapter` raw to `TP=64, FP=32, P=0.667, R=0.250, uF1=0.364, mF1=0.247, MCC=0.257`, and `Qwen3.5-4B` raw to `TP=107, FP=66 (+8 TP / +19 FP), P=0.618, R=0.418, uF1=0.499, mF1=0.376, MCC=0.312`. **Post-hoc disclosure:** Both the `dual_raw` ensemble, exclusion of `DPDP-M06`, and subsequent verifier/rule updates were introduced **after** inspecting initial 5-bucket outputs and represent exploratory ablations rather than pre-registered confirmatory results. On all `N = 30` files (incl. `p008.txt`/`p010.txt`), `extract_json` yields `base` raw `uF1 = 0.551` (`adapter`: `0.354`).

![Fig. 4](docs/paper/figures_verified/fig4_model_benchmark_comparison.png)

*Fig. 4. Multi-layer evaluation summary (`N = 28`, RTX 3060 12 GB, 4-bit NF4): (a) classification progression using **frozen single-chunk `run1`** (Table XI) and **strict `json.loads()` 5-bucket runs** paired with unified active deterministic rules (`scripts/reproduce_section8_stats.py`; frozen-rule `base+NS = 0.617`, `Dual+NS = 0.650`; patched-rule `0.623` / `0.652`; `*exploratory, n.s. vs. Q2.5+NS`); (b) label-free structural reliability across 140 buckets per model (extraction-based audit).*

*Two diagnostic findings from the post-run verifier & omission-rule audit (permissive `extract_json_object()` basis; strict equivalents in Table XVIII):*
1) **Silence-omission rule (`DPDP-M06`):** Note that §V-C omits §8(6) breach notification from mandatory policy disclosures `T_aff`, yet `DPDP-M06` fires on policies lacking affirmative §8(6) text — producing **23/25 deterministic FPs** (`2 TP / 23 FP`, `P = 0.080`, `F1 = 0.138`; the 2 TPs reflect AI silver labels flagging §8(6) absence). The remaining active-claim rules score **`30 TP / 2 FP` (`P = 0.938` [95% CI: `0.799, 0.983`], `MCC = 0.263`)** on frozen rules (`32 TP / 0 FP`, `P = 1.000` [95% CI: `0.893, 1.000`] after patching `M04`/`M05`/`R12`). Isolated removal of `DPDP-M06` yields exact McNemar **`b = 23, c = 2, χ²_cc = 16.00, p = 1.94 × 10⁻⁵`**. *(Note: the raw active vs. full-verified contrast `b = 40, c = 8, p = 3.31 × 10⁻⁶` changes both `DPDP-M06` and the quote verifier simultaneously.)*
2) **Verifier quote-rejection audit (`extract_json_object()`):** Re-scoring frozen 5-bucket logs with compound-range citation checks, foreign-law rejection tracking, and ordered multi-span quote checks yields `base` `slm_verified = 0.515` (`MCC = 0.333`), `ssense_full_neuro_symbolic = 0.552` (`Macro-F1 = 0.361`, `MCC = 0.339`), `ssense_active_neuro_symbolic = 0.617` (`P = 0.673, R = 0.570, Macro-F1 = 0.385, MCC = 0.438`), and `ssense_active_neuro_symbolic_verified = 0.573` (`MCC = 0.395`); `adapter` yields `slm_verified = 0.341`, `ssense_full_neuro_symbolic = 0.434` (`MCC = 0.268`), `ssense_active_neuro_symbolic = 0.471` (`P = 0.730, R = 0.348, Macro-F1 = 0.303, MCC = 0.355`), and `ssense_active_neuro_symbolic_verified = 0.452` (`MCC = 0.340`). Crucially, `base`'s strict substring verifier dropped **`26` quotes** (vs. `15` ungrounded in `VEGA`'s full-policy check; the 11-item gap comes from colon-delimited sub-clauses split out before removing `:\s+` from multi-span matching) — **`24/26` (`92.3%`)** match real policy text (`bigram ≥ 0.92`), explaining the **`−0.054` raw / `−0.044` active-NS** Micro-F1 drop! Only `1/26` (`base`) and `1/6` (`adapter`) rejections were genuine `<statutory_rules>` copies. Schema-error breakdowns confirm `1/140` `base` violation (`minLength 'evidence_quote'`) and `41/98` (`41.8%`) raw `adapter` violations missing `network_action`/`offending_entities` across `21/140` (`15.0%`) buckets. Per-policy latency over matched `N = 28` valid policies averages **`89.81 s` (`base`)** and **`80.52 s` (`adapter`)** (`N = 30` incl. stubs: `90.48 s` / `82.62 s`).

*(See Table XXII-B for the unified Holm-Bonferroni corrected family `k = 10` and cluster-level tests; raw cell-level McNemar p-values alone are not interpreted without correction.)*

**Table XIX. Output integrity and 4-bit NF4 GPU timing (`eval/run3_multilayer_4bit_1024/`, N = 28 / 140 buckets; timing over all 150 buckets)**

| Check / Metric | `base_bucket_4bit` | `adapter_bucket_4bit` |
|---|---|---|
| Strict raw JSON valid (no repair) | **139 / 140 (99.3%)** | **138 / 140 (98.6%)** |
| Exact 4 top-level keys (`global_legal_reasoning`, `violations`, `dpdp_trust_score`, `subtlety_score`) | **139 / 140 (99.3%)** | **138 / 140 (98.6%)** |
| Full `dpdp_schema.json` valid (pre-repair, `eval_multi_layer.py`) | **138 / 140 (98.6%)** | 117 / 140 (83.6%) |
| Verbatim quotes found in full policy text (`eval_multi_layer.py` v3) | 187 / 202 (92.6%) | **95 / 99 (96.0%)** |
| Syntactically in-range DPDP citations (§§1–44, R1–23; extraction basis) | **202 / 202 (100.0%) [98.1%, 100.0%]** | **99 / 99 (100.0%) [96.3%, 100.0%]** |
| Out-of-range / invalid citations | **0 / 202 (0.0%, UCB95 1.3%)** | **0 / 99 (0.0%, UCB95 2.7%)** |
| Quote-to-gold match rate (extracted quotes) | **43 / 149 (28.9%) [22.2%, 36.6%]** | 9 / 84 (10.7%) [5.7%, 19.1%] |
| Substantive gold-section match rate (conditional on matched TP/ref) | 64 / 144 (44.4%) [36.6%, 52.6%] | **52 / 84 (61.9%) [51.2%, 71.6%]** *(abs. 52 < 64)* |
| Buckets mentioning foreign-law terms (raw lexical) | 3 / 140 (2.1%) | **1 / 140 (0.7%)** |
| Foreign-law citation flag (automated prefix check; 0 actual foreign citations) | 2 / 140 (1.4%) | **1 / 140 (0.7%)** |
| Buckets truncated at `max_new_tokens = 1024` | 1 / 140 (`p011.txt`) | **0 / 140 (0.0%, UCB95 1.9%)** |
| Bucket latency: min / med / mean / p95 / max (s, 150 buckets) | 4.41 / **15.85** / 18.10 / 28.16 / **37.59** | 4.52 / **19.49** / 16.52 / 34.92 / **37.39** |
| Mean input / output tokens per bucket | 1,825.7 / 463.1 | 1,825.7 / 223.7 |
| Per-bucket > 45 s / per-policy > 45 s (`N = 30`) | **0 / 150 (UCB95 1.8%)** / 30 / 30 | **0 / 150 (UCB95 1.8%)** / 28 / 30 |

Notes: All 3 raw lexical foreign-law hits in `base` (`p021.txt` quoting policy `"CCPA"`, `p025.txt` rejecting GDPR, `p029.txt` distinguishing CCPA) and the 1 hit in `adapter` (`p019.txt` quoting `"We are committed to helping our customers meet the data subject rights requirements of GDPR."` while citing Indian §3(b) scope) were verified not to invoke foreign law as governing DPDP authority. `adapter` bucket latency is left-skewed (median `19.49 s` > mean `16.52 s`) because `62/140` empty boilerplate buckets terminate early (`223.7` vs. `463.1` mean output tokens). Only 1/140 `base` buckets failed JSON decoding (`p011.txt` `retention_and_erasure`, truncated mid-4th violation at **char 4,873**, hitting `max_new_tokens = 1,024`). Under strict `json.loads()` (without partial extraction), in-range citation counts are `198/198` (`base`) and `97/97` (`adapter`).

**Table XX. Per-violation-type F1 across the 20 types present in reference annotations (`eval/run3_multilayer_4bit_1024/`, N = 28)**

| Violation Type | Gold (N) | `adapter_raw` F1 | `base_raw` F1 | `base_raw+scl+se_no_m06` F1 | `dual_raw+scl+se_no_m06` F1 |
|---|---:|---:|---:|---:|---:|
| `CONSENT_NOT_FREE_OR_SPECIFIC` | 27 | 0.312 | 0.457 | 0.683 | **0.714** |
| `PURPOSE_LIMITATION_VIOLATION` | 25 | 0.276 | 0.471 | 0.471 | **0.514** |
| `NOTICE_INADEQUATE` | 24 | 0.080 | **0.851** | **0.851** | **0.851** |
| `GRIEVANCE_REDRESSAL_INADEQUATE` | 23 | 0.424 | 0.683 | 0.800 | **0.851** |
| `RIGHTS_IMPLEMENTATION_VIOLATION` | 23 | 0.562 | **0.857** | **0.857** | **0.857** |
| `CONSENT_MECHANICS_VIOLATION` | 22 | 0.571 | 0.207 | 0.471 | **0.714** |
| `DATA_RETENTION_LIMIT_EXCEEDED` | 21 | 0.250 | **0.851** | **0.851** | **0.851** |
| `CHILD_CONSENT_VIOLATION` | 17 | 0.200 | **0.811** | **0.811** | **0.811** |
| `LEGITIMATE_USES_ABUSE` | 14 | 0.545 | 0.526 | 0.600 | **0.667** |
| `CROSS_BORDER_TRANSFER_VIOLATION` | 11 | **0.690** | 0.645 | 0.645 | 0.647 |
| `PENALTY_AVOIDANCE` | 10 | **0.182** | 0.000 | 0.000 | **0.182** |
| `PROCESSOR_ACCOUNTABILITY_VIOLATION` | 10 | **0.267** | 0.182 | 0.182 | **0.267** |
| `SCOPE_APPLICATION_EVASION` | 6 | **0.200** | 0.000 | 0.000 | **0.200** |
| `SECURITY_SAFEGUARDS_MISSING` | 6 | 0.333 | 0.250 | 0.250 | **0.421** |
| `ILLEGAL_EXEMPTION_CLAIM` | 5 | 0.000 | 0.000 | 0.000 | 0.000 |
| `BREACH_NOTIFICATION_FAILURE` | 4 | 0.000 | 0.000 | 0.000 | 0.000 |
| `DATA_ACCURACY_COMPLETENESS_VIOLATION` | 3 | 0.000 | 0.000 | 0.000 | 0.000 |
| `ERASURE_NOTICE_PERIOD_VIOLATION` | 2 | 0.000 | **0.200** | **0.200** | 0.190 |
| `LANGUAGE_ACCESSIBILITY` | 2 | 0.000 | 0.000 | 0.000 | 0.000 |
| `LOG_RETENTION_MANDATE_VIOLATION` | 1 | 0.000 | 0.000 | 0.000 | 0.000 |

Notes: `adapter` trails `base` on aggregate recall (`0.246` vs. `0.504`), Micro-F1 (`0.359` vs. `0.568`), Macro-F1 (`0.245` vs. `0.350`), MCC (`0.253` vs. `0.384`), and quote-to-gold match (`9/84 = 10.7%` vs. `43/149 = 28.9%`). Apparent class-level leads on `CROSS_BORDER_TRANSFER_VIOLATION` (`0.690` vs. `0.645`; 11/11 generic §16 silver artifacts) and `SECURITY_SAFEGUARDS_MISSING` (`0.333` vs. `0.250`; 8/8 raw disclaimer findings across 6 unique pairs) reflect noisy Shard-2 silver labels, while leads on `PENALTY_AVOIDANCE` (`0.182`), `SCOPE_APPLICATION_EVASION` (`0.200`), and `PROCESSOR_ACCOUNTABILITY_VIOLATION` (`0.267`) reflect differences of ~1 TP (`n ≤ 10`); only `CONSENT_MECHANICS_VIOLATION` (`0.571` vs. `0.207`, `n = 22`) represents a substantial non-artifact advantage. *Isolated `N = 27` sensitivity check (excluding contaminated `p027.txt`, frozen SLM JSONLs, hybrid patched deterministic layers):* `base_raw` `0.577` (`+active NS`: `0.632`), `adapter_raw` `0.364` (`+active NS`: `0.480`), `Qwen3.5-4B` `0.498` (`+active NS`: `0.547`); rankings are unchanged. As noted above, `statutory_engine_no_m06` attains `32/32 = 1.000` [95% CI: `0.893, 1.000`] on **both** `N = 28` and `N = 27` under patched code — confirming the code fix, not dropping `p027.txt`, removed the 2 FPs.

![Fig. 5](docs/paper/figures_verified/fig5_omission_ablation_and_complementarity.png)

*Fig. 5. Diagnostic ablation and per-class profiles (`N = 28`, strict `json.loads()`): (a) `DPDP-M06` silence-omission ablation (`23/25` deterministic FPs; isolated `p = 1.94 × 10⁻⁵`); (b) per-violation-type F1 across all 20 present DPDP classes comparing `adapter`, `Qwen2.5-7B`, `Qwen3.5-4B`, `Q2.5-7B + NS`, and exploratory `Dual+NS*`.*

![Fig. 6](docs/paper/figures_verified/fig6_edge_latency_profile.png)

*Fig. 6. Sovereign edge latency on a single NVIDIA RTX 3060 (12 GB GDDR6, 0 bytes cloud egress): (a) per-bucket latency vs. the legacy 45 s timeout under 4-bit NF4; (b) end-to-end per-policy runtime comparing `run1` BF16+RAM offload, `run3` 4-bit GPU-resident, and `Qwen/Qwen3.5-4B`.*

### I. Verified Literature Context & Frontier SOTA Comparison Protocol

Direct numeric ranking across papers trained on different corpora or jurisdictions is methodologically invalid. Table XXI synthesizes **verified primary-source metrics** from peer-reviewed legal AI and privacy-policy benchmarks (full bibliography and open-source URLs in `docs/evaluation/LITERATURE_BENCHMARK_MATRIX.md` and `docs/evaluation/FINAL_BENCHMARK_SUITE.md`), while Table XXII reports our **measured local multi-model comparison** under identical 5-bucket RAG conditions on RTX 3060 (12 GB, 4-bit NF4, 0 B egress), noting unexecuted larger/cloud baselines supported by `scripts/eval_sota_baselines.py`.

**Table XXI. Verified literature context across legal AI and privacy-policy compliance benchmarks (primary sources only)**

| System / Benchmark | Venue / Year | Law / Scope | Backbone & Egress | Verified Published Metric(s) | Key Contrast vs. Ssense |
|---|---|---|---|---|---|
| APLiance (`arXiv:2604.10832`) [7] | arXiv 2026 | DPDP §§1–7 (25 × 16 = 400) | Cloud `gpt-5.4-mini` | Acc 94.50% (TP=272, TN=106, FP=11, FN=11, P=96.11%, R=96.11%) — **majority-class dummy = 94.00% (+0.50 pp)**; `consent_is_unambiguous` F1 **0.1818**, BalAcc **0.4881**, MCC **−0.0292**; `easy_consent_withdrawal` F1 **0.5714**, BalAcc **0.7024**, MCC **0.4048** | 9/16 attrs zero-variance (56.25%); omits §§8–16 & Rules 2025; no grounding/SHR/CIs/latency; cloud API; dataset withheld |
| Cory et al. (`arXiv:2503.10727`) | PoPETs 2026(1) | GDPR Arts. 13–14 (200 human-gold policies) | `gpt-4o`, `qwen2.5:72b`, `llama3.3:70b`, `gpt-4o-mini` | `gpt-4o` Label/Span F1 **0.729/0.589** (self-corr. 0.725/0.577); `qwen2.5:72b` **0.660/0.384**; `llama3.3:70b` **0.642/0.479**; `gpt-4o-mini` **0.625/0.459** | Human-gold GDPR; 70B+ or cloud models; no Indian statutory guardrails |
| PrivaCI-Bench (`arXiv:2502.17041`) | arXiv 2025 | GDPR / HIPAA / AI Act / ACLU (6,417–6,420) | `GPT-4o-mini`, `QwQ-32B`, `DeepSeek-R1`, `Qwen2.5-7B` | Acc: GDPR **92.03%** (`GPT-4o-mini`), AI Act **78.22%** (`QwQ-32B`), HIPAA **89.25%** (`DeepSeek-R1`), ACLU **72.46%** (`Mistral-7B`) *(separate `Qwen2.5-7B-CoT` AI Act Prohibit F1: 75.82%)* | Non-Indian laws; vignette format; no DPDP Rules 2025 |
| Privacy Checklist (`arXiv:2408.10053`) | arXiv 2024 | HIPAA (214 real + 618 synth.) | `GPT-4-turbo`, `Llama3-8B` | `GPT-4-turbo` BM25 Acc **89.71%**; `Llama3-8B` BM25 Acc **87.85%**, Ma-F1 **68.73%** (Permit 77.24%, Prohibit **45.59%**, N/A 94.94%) | HIPAA only; 9.3% Prohibit imbalance mirrors APLiance caveat |
| C3PA (`EMNLP 2024`) [33] | EMNLP 2024 | CCPA (411 orgs, 48,947 spans) | Regulation-aware corpus | Weekly IAA κ **0.55 → 0.85**; Span F1 **0.46 → 0.70** | US CCPA; establishes dual-annotation rigor target |
| PrivacyGLUE / OPP-115 / PolicyIE [29] | MDPI 2023 / ACL 2016, 2021 | 7 English privacy-NLU tasks | `PrivBERT` (encoder) | OPP-115 **82.1±0.5** m-F1 / **87.2±0.4** µ-F1; PolicyIE-A **75.3±2.2** m-F1 / **86.2±1.0** µ-F1; PolicyIE-B **55.4±0.7** m-F1 | Regulation-agnostic encoders; not generative DPDP auditing |
| LegalBench (`NeurIPS 2023`) [17] | NeurIPS 2023 | 162 legal tasks (incl. 11 privacy tasks) | `GPT-4` / `LLaMA-2-13B` | BalAcc (%) — Issue **82.9/50.2**, Rule **59.2/37.7**, Conclusion **89.9/59.3**, Interpretation **75.2/50.9**, Rhetorical **79.4/54.9** | Mostly US law; 11 privacy tasks suitable for future external check |
| IL-TUR (`arXiv:2407.05399`) [21] | ACL 2024 | 8 Indian legal tasks (court/IPC) | Domain models vs. `GPT-4` | L-NER mF1 **48.58%** vs. `GPT-4` **13.65%–24.03%**; RR **69.01%** vs. **37.37%–38.18%**; CJPE **81.31%** vs. **60.44%–68.29%**; LSI **28.08%** vs. **20.53%–23.99%** | Litigation/IPC, not DPDP; confirms domain models beat `GPT-4` on Indian law |
| SaulLM-7B (`arXiv:2403.03883`) [18] | arXiv 2024 | LegalBench-Instruct | 7B open-weights | BalAcc **0.61** (+6 pp vs. `Mistral-7B-Instruct-v0.1` **0.55**) | English/US law QA, not policy auditing |
| Dahl et al. [5]; Magesh et al. (`arXiv:2405.20362`) | *JLA* / arXiv 2024 | US case-law hallucination audits | `GPT-4`, `GPT-3.5`, `Llama 2`, RAG tools | Substantive halluc.: **58%–88%** (citation 71.4%–100%); commercial RAG tools **17%–33%** | Substantive legal accuracy (distinct from Ssense’s numeric range check §§1–44 / R1–23) |

**Table XXII. Measured local model comparison (strict `json.loads()`, `N = 28` valid policies, 728 binary decisions, RTX 3060 12 GB, 4-bit NF4, 0 B egress)**

| Model / Stack | Budget / VRAM | Precision / Recall | Micro-F1 / Macro-F1 (20c) / BalAcc (26c/20c) / MCC (26c/20c) | Integrity & Matched `N = 28` Mean Latency |
|---|---|---|---|---|
| `Qwen/Qwen2.5-7B-Instruct` (`base_raw`) | 4k×5 / 6.6 GB | **0.651 / 0.504** | **0.568 / 0.350** / 0.679 (0.638) / **0.384 (0.289)** *(frozen +active NS: **0.617 / 0.384 / 0.710 / 0.440**)* | JSON **99.3%**; schema **98.6%**; `VEGA` **92.6%**; Q2G **28.9%**; sec. **44.4%**; `1` trunc.; **89.8 s/policy** |
| `audit-model-final-adapter` (`adapter_raw`) | 4k×5 / 9.5 GB | 0.663 / 0.246 | 0.359 / 0.245 / 0.589 (0.570) / 0.253 (0.187) *(frozen +active NS: 0.467 / 0.301 / 0.637 / 0.351)* | JSON **98.6%**; schema **83.6%**; `VEGA` **96.0%**; Q2G **10.7%**; sec. **61.9%**; `0` trunc.; **80.5 s/policy** |
| `Qwen/Qwen3.5-4B` (`--no-think`, `raw`) | 4k×5 / 4.4 GB | 0.678 / 0.387 | 0.493 / **0.385** / 0.644 (0.618) / 0.342 (0.268) *(frozen +active NS: 0.544 / 0.412 / — / 0.391)* | JSON **91.4%** (all 12 fails = 1,024-tok cap); `VEGA` **98.9%**; Q2G **28.6%**; sec. **81.9%**; **181.8 s/policy** |
| *Exploratory:* `dual_raw+scl+se_no_m06` *(post-hoc)* | 4k×5 / 2-model | 0.659 / 0.641 | 0.650 / 0.437 / 0.730 (0.681) / 0.464 (0.362) *(n.s. vs. `base+NS`, `p_holm = 1.000`)* | Combined two-model runtime (~`170 s/policy`); `0` out-of-range citations |

Notes: All rows incur **\$0.00** API cost and **0 B** cloud egress. `VEGA`, `Q2G` (quote-to-gold match), and `sec.` (gold-section match) reflect extraction-based audits across salvaged buckets (`202` `base`, `99` `adapter`, `187` `Qwen3.5-4B` refs). Under strict `json.loads()`, `Qwen3.5-4B`’s top classes are `DATA_RETENTION_LIMIT_EXCEEDED` (**`0.833`**), `DATA_ACCURACY_COMPLETENESS_VIOLATION` (**`0.800`**, `2/0/1`), `NOTICE_INADEQUATE` (**`0.773`**), `ERASURE_NOTICE_PERIOD_VIOLATION` (**`0.667`**, `1/0/1`), and `LEGITIMATE_USES_ABUSE` (**`0.593`**); under permissive `extract_json_object()` (`+8 TP / +19 FP`, `P = 0.618`, `uF1 = 0.499`, `MCC = 0.312`), its top classes shift to `DATA_ACCURACY` (`0.857`, `3/1/0`), `LEGITIMATE_USES_ABUSE` (`0.581`), `SECURITY_SAFEGUARDS_MISSING` (`0.444`), and `PROCESSOR_ACCOUNTABILITY` (`0.417`). Hybrid patched-rule active-NS strict totals (`scripts/reproduce_section8_stats.py`): `base+NS = 0.623` (`MCC 0.447`), `adapter+NS = 0.472` (`0.359`), `Qwen3.5-4B+NS = 0.550` (`0.401`), `dual+NS = 0.652` (`0.467`). Unexecuted larger/cloud baselines (`Qwen3.5-9B`, `gpt-6-luna`, `gemini-3.8-flash`) are omitted.

### J. Cross-Model Analysis, Agreement Calibration, and Literature Context

1) **Ssense vs. `Qwen/Qwen3.5-4B` (unequal-budget local baseline, strict `json.loads()`, `N = 28`):** Evaluated under identical 5-bucket prompts and 4-bit NF4 quantization — with native thinking disabled (`--no-think`), `max_new_tokens = 1,024`, and `4.4 GB` VRAM vs. `6.6 GB` for `base` — `Qwen3.5-4B` attains lower Micro-F1 (`0.493` vs. `0.568`) and Recall (`0.387` vs. `0.504`), with a non-significant cell-level McNemar test (`b = 90, c = 82, p_raw = 0.594, p_holm = 1.000`; `7–7–6` class tie) and a moderate cluster-level per-policy advantage for `base` (`ΔF1 = +0.077, d_z = +0.548, Wilcoxon p = 0.0070`). However, `Qwen3.5-4B` surpasses `base` on Macro-F1 (`0.385` vs. `0.350`), extraction-audited verbatim grounding (`98.9%` vs. `92.6%`), gold-section match (`81.9%` vs. `44.4%`), and omission-phrasing rate (`9.3%` / `20.5%` vs. `63.1%` / `81.8%`). All 12 non-JSON outputs in `Qwen3.5-4B` stem from hitting the `1,024`-token cap (`128/140 = 91.4%` valid) — a truncation budget limit rather than syntax failure — and mean latency (`181.8 s` vs. `89.8 s`) was not kernel-profiled. All 7 raw lexical foreign-law mentions (`5.0%` of buckets; `187/187 = 100.0%` in-range `statute_reference` fields) explicitly critique or distinguish GDPR/CCPA/CalOPPA/COPPA rather than invoking them as DPDP authority, matching the rubric applied to `base` and `adapter`. Adding active deterministic rules significantly raises `Qwen3.5-4B` (`0.493 → 0.544`, `MCC 0.342 → 0.391`, `p_raw = 0.00235`, `p_holm = 0.0188`), demonstrating portability across model generations.
2) **Primary finding (`base` vs. `adapter`) and behavioral trade-off:** Unadapted `Qwen2.5-7B-Instruct` exceeds `audit-model-final-adapter` on recall (`0.504` vs. `0.246`), Micro-F1 (`0.568` vs. `0.359`), Macro-F1 (`0.350` vs. `0.245`), MCC (`0.384` vs. `0.253`), and quote-to-gold match (`28.9%` vs. `10.7%`). Although `adapter` shows higher conditional gold-section match (`52/84 = 61.9%` vs. `64/144 = 44.4%`), `base` matched more gold sections in absolute count (`64 > 52`). Cell-level McNemar (`p_raw = 0.0382`) becomes non-significant after unified Holm correction (`k = 10`, `p_holm = 0.229`), whereas cluster-level per-policy F1 confirms a large, consistent gap (`ΔF1 = +0.217, d_z = +1.062, Wilcoxon p = 8.6 × 10⁻⁵, 95% cluster-boot ΔuF1 [+0.131, +0.283]`). Adapter weight forensics rule out corruption (`392` `float32` tensors, `use_rslora = True` scale `11.3137`, `||ΔW||_F / ||W_base||_F = 0.92%–3.96%`). Crucially, Table XXII-A exposes two confounds: `adapter`’s `0.0% / 1.0%` omission-phrasing rate cannot be credited purely to Affirmative-Duty restraint because `44.3%` (`62/140`) of its buckets return empty arrays (`57/140 = 40.7%` memorized boilerplate), while `base`’s high `_SILENCE_QUOTE_RE` trigger rate (`63.1%` `step_1` — **`82/110 = 74.5%` on mandatory-disclosure classes vs. `43/88 = 48.9%` on conditional-duty classes**; `81.8%` CoT) flags an unresolved validity risk requiring human adjudication to separate legitimate mandatory-disclosure deficiencies from conditional silence fallacies. An exploratory post-hoc dual-model union (`0.650`) is **not** significant over `base` plus active rules (`0.617`, `p_holm = 1.000`, `p_raw = 0.736`) or over `base` raw after unified Holm correction (`p_raw = 0.0110`, `p_holm = 0.0768`).
3) **Agreement calibration (precision–recall trade-off, zero threshold tuning):** Requiring consensus between `base` and `Qwen3.5-4B` raises precision from `0.651` to **`0.814` [95% CI: `0.719, 0.882`]** (`70 TP / 16 FP`), but discards **59 of `base`’s 129 true positives**, lowering recall (`0.504 → 0.273`), Micro-F1 (`0.568 → 0.409`), and MCC (`0.384 → 0.354`). A 3-way majority vote (`≥2/3` models) reaches `P = 0.767 [0.687, 0.832]` (`uF1 = 0.514`, `MCC = 0.404`) at roughly 3× sequential runtime (`~352 s/policy`). Given wide overlapping Wilson intervals, cross-model agreement is best surfaced as a **UI display confidence tag** (`corroborated` vs. `single-model review`) rather than a hard recall-suppressing filter.

**Table XXII-A. Behavioral divergence & cross-model agreement calibration (`N = 28`, strict `json.loads()`, exact Wilson 95% CIs)**

| Model / Consensus Set | Empty / Boilerplate | Omission (`step_1` / CoT) | TP / FP / FN | Precision [95% CI] | Recall | Micro-F1 | BalAcc (26c / 20c) | MCC (26c / 20c) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `base` (`Qwen2.5-7B-Instruct`) | `3/140 (2.1%)` / `0` | `63.1%` / `81.8%` | `129 / 69 / 127` | 0.651 [0.583, 0.714] | 0.504 | 0.568 | 0.679 / 0.638 | 0.384 / 0.289 |
| `adapter` (`rsLoRA + SimPO`) | `62/140 (44.3%)` / `57` | `0.0%` / `1.0%` | `63 / 32 / 193` | 0.663 [0.563, 0.750] | 0.246 | 0.359 | 0.589 / 0.570 | 0.253 / 0.187 |
| `Qwen3.5-4B` (`--no-think`) | `27/140 (19.3%)` / `0` | `9.3%` / `20.5%` | `99 / 47 / 157` | 0.678 [0.599, 0.748] | 0.387 | 0.493 | **0.644** / 0.618 | 0.342 / 0.268 |
| `base` only (not `adapter`) | — | — | `90 / 53 / 166` | 0.629 [0.548, 0.704] | 0.352 | 0.451 | 0.620 / — | 0.288 / — |
| `adapter` only (not `base`) | — | — | `24 / 16 / 232` | 0.600 [0.446, 0.737] | 0.094 | 0.162 | 0.530 / — | 0.125 / — |
| `base ∩ adapter` | — | — | `39 / 16 / 217` | 0.709 [0.579, 0.812] | 0.152 | 0.251 | 0.559 / 0.550 | 0.214 / 0.167 |
| `base ∩ Qwen3.5-4B` | — | — | `70 / 16 / 186` | **0.814 [0.719, 0.882]** | 0.273 | 0.409 | 0.620 / 0.610 | 0.354 / 0.305 |
| `3-way majority (≥2/3)` | — | — | `99 / 30 / 157` | 0.767 [0.687, 0.832] | 0.387 | 0.514 | 0.662 / 0.644 | 0.404 / 0.341 |
| `3-way union` | — | — | `176 / 111 / 80` | 0.613 [0.556, 0.668] | 0.688 | 0.648 | 0.726 / 0.663 | 0.442 / 0.325 |

Notes: Computed deterministically by `scripts/reproduce_section8_stats.py` (`docs/evaluation/section8_stats_verified.json`). `20c` excludes the 6 absent classes (`168` automatic TNs across `28` policies). Reference majority baselines (`N = 28`): all-negative dummy scores `26c Acc = 0.648` (`20c: 0.543`, `uF1 = 0.000`, `MCC = 0.000`); an in-sample per-class majority dummy (using test-set priors on the 8/26 classes with `>50%` prevalence) scores `26c Acc = 0.841` (`uF1 = 0.758`, `MCC = 0.643`; `20c Acc = 0.793`, `MCC = 0.582`). One of `Qwen3.5-4B`’s 47 strict FPs is the absent gold enum `ALGORITHMIC_PROFILING_SDF`.

**Table XXII-B. Statistical inference (unified Holm-Bonferroni `k = 10`, cluster-level tests, & Shard-2 artifact sensitivity; `N = 28`)**

*Panel (a) — Cell-level exact two-sided McNemar (`728` binary decisions; note within-policy correlation violates i.i.d. independence):*

| Comparison | `b / c` | `p_raw` | `p_holm` (`k = 10`) | Sig. (`α = 0.05`) |
|---|---:|---:|---:|---|
| `adapter+active NS` vs. `adapter_raw` | `25 / 1` | `8.05 × 10⁻⁷` | **`8.05 × 10⁻⁶`** | Yes |
| `base+active NS` vs. `base_raw` | `16 / 0` | `3.05 × 10⁻⁵` | **`2.75 × 10⁻⁴`** | Yes |
| `Qwen3.5-4B+active NS` vs. `Qwen3.5-4B_raw` | `15 / 2` | `0.00235` | **`0.0188`** | Yes |
| `dual+active NS` vs. `base_raw` *(confounds 2 changes)* | `35 / 16` | `0.01097` | **`0.0768`** | **No** |
| `base_raw` vs. `adapter_raw` | `106 / 77` | `0.03818` | **`0.2291`** | **No** |
| `base+active NS` vs. `adapter+active NS` | `92 / 71` | `0.11695` | `0.5848` | No |
| `dual_raw` vs. `base_raw` | `24 / 16` | `0.26819` | `1.0000` | No |
| `dual+active NS` vs. `Qwen3.5-4B+active NS` | `96 / 82` | `0.32988` | `1.0000` | No |
| `base_raw` vs. `Qwen3.5-4B_raw` | `90 / 82` | `0.59365` | `1.0000` | No |
| `dual+active NS` vs. `base+active NS` | `19 / 16` | `0.73588` | `1.0000` | No |

*Panel (b) — Cluster-level paired per-policy F1 (`N = 28`, 10,000-resample cluster bootstrap; patched active-NS rules for `+NS` rows):*

| Comparison | `W / L / T` | `Δmean F1` (`d_z`) | `sign_p` | `Wilcoxon p` | `paired-t p` | `ΔMicro-F1` 95% Boot CI |
|---|---:|---:|---:|---:|---:|---:|
| `base_raw` − `adapter_raw` | `23 / 5 / 0` | `+0.217` (`+1.062`) | `0.00091` | **`8.6 × 10⁻⁵`** | `6.0 × 10⁻⁶` | `[+0.131, +0.283]` |
| `base_raw` − `Qwen3.5-4B_raw` | `21 / 7 / 0` | `+0.077` (`+0.548`) | `0.0125` | **`0.0070`** | `0.0074` | `[+0.025, +0.127]` |
| `Qwen3.5-4B_raw` − `adapter_raw` | `20 / 8 / 0` | `+0.140` (`+0.532`) | `0.0357` | **`0.0040`** | `0.0090` | `[+0.034, +0.227]` |
| `union(b,a)` − `base_raw` | `18 / 5 / 5` | `+0.048` (`+0.698`) | `0.0106` | **`0.0013`** | `0.00098` | `[+0.027, +0.077]` |
| `base+NS` − `base_raw` | `16 / 0 / 12` | `+0.052` (`+1.029`) | `3.1 × 10⁻⁵` | **`4.8 × 10⁻⁴`** | `9.0 × 10⁻⁶` | `[+0.037, +0.072]` |
| `adapter+NS` − `adapter_raw` | `18 / 0 / 10` | `+0.115` (`+0.988`) | `8.0 × 10⁻⁶` | **`2.1 × 10⁻⁴`** | `1.6 × 10⁻⁵` | `[+0.075, +0.155]` |
| `Qwen3.5-4B+NS` − `Qwen3.5-4B_raw` | `13 / 0 / 15` | `+0.057` (`+0.801`) | `0.00024` | **`0.0017`** | `0.00024` | `[+0.034, +0.084]` |
| `dual+NS` − `base+NS` | `13 / 7 / 8` | `+0.028` (`+0.412`) | `0.263` | `0.0383` | `0.0379` | `[+0.006, +0.054]` |

*Panel (c) — Exact Shard-2 label-artifact sensitivity (`N = 28`, strict `json.loads()`):* Excluding `CB` (`11/11` generic §16 pairs; `gold = 245`) yields `base 0.563` vs. `adapter 0.329` (`+0.234` from rounded, `+0.2335` unrounded); excluding `SEC` (`8/8` raw disclaimer rows across `6` unique pairs; `gold = 250`) yields `0.580` vs. `0.360` (`+0.220`); excluding both (`gold = 239`) yields `0.575` vs. `0.329` (`+0.246`). Thus noisy Shard-2 silver labels **do not** explain `base > adapter` — `CB` supplied `15.9%` of `adapter` TPs vs. `7.8%` of `base` TPs. *(Exact 80% power MDE via non-central *t*: `N = 28` requires `d_z ≥ 0.549` [`α = 0.05`], `0.704` [`α/6`], `0.744` [`α/10`]; exact sign test requires `d_z ≥ 0.716` [`N = 28`] or `0.797` [`N = 27`]. At `N = 27`, `dual+NS − base+NS` drops to `Wilcoxon p = 0.061`.)*

4) **APLiance methodological context (`arXiv:2604.10832` [7]):** Direct numeric comparison between Ssense and APLiance is invalid due to differing corpora, schemas, statutory scopes, and compute settings (cloud vs. local). Recomputing APLiance’s published Appendix Table 5 (`25 × 16 = 400` decisions) highlights a general class-imbalance pitfall in compliance benchmarks: `9/16` attributes exhibit zero variance (uniform prevalence in that 25-policy sample), so an in-sample majority-class baseline reaches `94.00%` accuracy vs. `94.50%` reported, whereas nuanced consent provisions show low minority-class performance (`consent_is_unambiguous`: `F1 = 0.1818`, `MCC = −0.0292`; `easy_consent_withdrawal`: `F1 = 0.5714`, `MCC = 0.4048`). Ssense exhibits an analogous imbalance under its own silver labels — cell accuracy exceeds the `64.8%` all-negative baseline by `+4.3 pp` (`adapter`) to `+8.2 pp` (`base`), and an in-sample per-class majority dummy attains `84.1%` (`MCC = 0.643`) — motivating our reliance on Macro-F1, MCC, paired cluster CIs, and error analysis rather than raw accuracy. Unlike Ssense, which currently lacks human adjudication, blind dual-human annotation remains essential before drawing cross-system accuracy claims.
5) **Positioning across wider legal AI benchmarks:** On GDPR transparency annotation (Cory et al., PoPETs 2026; **200 human-gold policies**), even `gpt-4o` drops from `0.729` label F1 to `0.589` span F1 (`qwen2.5:72b`: `0.660/0.384`), illustrating why strict verbatim grounding (`quote_to_gold_match` `28.9%` `base` / `28.6%` `Qwen3.5-4B`) and full-policy F1 above `~0.75–0.80` on messy commercial prose remain difficult without human-curated training data. On HIPAA compliance (Privacy Checklist, 2024), extreme class imbalance (`9.3%` Prohibit) drives `Prohibit F1 = 45.59%` despite `Llama3-8B` BM25 accuracy of `87.85%`. On Indian litigation (IL-TUR, ACL 2024), `GPT-4` trails specialized Indian-law encoders by **`24.6–34.9` mF1 points on L-NER** and **`30.8–31.6` mF1 points on RR**. Finally, substantive legal hallucination rates of `58%–88%` (Dahl et al., *JLA* 2024) and `17%–33%` (Magesh et al., 2024) illustrate why deterministic statutory checks are desirable — noting carefully that Ssense’s `0/202` check validates **numeric provision range only** (`§§1–44, R1–23`), whereas substantive gold-section accuracy remains `44.4%` (`base`) to `81.9%` (`Qwen3.5-4B`).

![Fig. 7](docs/paper/figures_verified/fig7_apliance_table5_reaudit.png)

*Fig. 7. Independent re-audit of APLiance (`arXiv:2604.10832`) Appendix Table 5 (`N = 400` `(policy, attribute)` cells): (a) zero-variance attribute share (`9/16 = 56.25%`) and majority-class dummy (`94.00%`) vs. reported headline accuracy (`94.50%`); (b) recomputed F1, Balanced Accuracy, and MCC across the 7 non-degenerate attributes.*

## IX. Client Interface: Browser Extension and Dashboard

A browser client (Manifest V3) reads the public policy of the visited site and sends it to the local model through an HMAC-signed channel, then presents the audit results to users. The interface screenshots below come from an illustrative demonstration session (8 monitored domains, including two synthetic test domains `goodhealth.org` and `badtracker.in`); personal account identifiers have been masked with a neutral demo account (`Demo Researcher`, `demo@example.org`). These displayed UI scores illustrate client presentation only and are **not** part of the `eval/run1/`–`run3` empirical benchmarks.

*Audit and dialogue views (Fig. 8).* The Trust Score popup (a) presents the active site’s displayed score (e.g., `82` for `zomato.com`) with tiered findings, verbatim excerpts, and DPDP section tags. Privacy and endpoint settings (b) configure auto-scan, re-scan intervals, exclusions, and local server selection. The Co-Pilot sidepanel (c) exposes the cropped live chat interface for policy-grounded Q&A, while onboarding (d) summarizes Data Principal rights and local-only operation.

![Fig. 8](docs/paper/figures_verified/fig8_extension_interface.png)

*Fig. 8. Ssense Manifest V3 browser extension interface (demo account, PII masked, margins cropped): (a) Trust Score popup (`zomato.com`); (b) privacy and endpoint settings; (c) Co-Pilot sidepanel; (d) onboarding and Data Principal guide.*

*Portfolio dashboard and verified execution pipeline (Fig. 9).* Portfolio history (a) aggregates audited domains with status breakdown (`Compliant`, `Needs Review`, `Non-Compliant`) and a displayed demo average (`76/100` across 8 demo sites). Panel (b) shows a safe-harbour demonstration card (`paytm.com`, demo `100/100`), and panel (c) shows the longitudinal audit log with masked sync identity. Panel (d) maps the six-stage end-to-end execution pipeline alongside verified 4-bit NF4 edge telemetry (`54.3%` unique / `68.8%` union routing coverage; primary non-exploratory `Base+NS Micro-F1 = 0.617`, `MCC = 0.440`, `P = 0.678` strict JSON; `100.0%` syntactically in-range DPDP citations, `VEGA` `92.6%–96.0%`, `6.6–9.5 GB` VRAM, `0/150` buckets > 45 s [`28–30/30` policies > 45 s], and `0 B` cloud egress).

![Fig. 9](docs/paper/figures_verified/fig9_dashboard_and_pipeline.png)

*Fig. 9. Client portfolio dashboard and verified multi-layer execution telemetry: (a) portfolio history (8 demo sites, PII masked); (b) safe-harbour example (`paytm.com`, demo `100/100`); (c) longitudinal log (PII masked); (d) verified six-stage pipeline with `run3` 4-bit NF4 edge metrics.*

*Illustrative demonstration domains (Fig. 10).* Panel (a) plots six illustrative DPDP compliance axes (Notice & Languages §5, Free Consent §6, Closed List §7, Retention & Erasure §8(7), Minors §9, Grievance/DPO §13) with the legend positioned below the radar for clarity. Panel (b) ranks all eight demonstration domains against the UI thresholds (`80` Compliant, `50` Review), explicitly labeled as illustrative UI demonstration output rather than benchmark data.

![Fig. 10](docs/paper/figures_verified/fig10_demo_fiduciaries.png)

*Fig. 10. Client interface demonstration domains (DPDP Act, 2023 — UI demonstration only, not benchmark data): (a) six-dimension compliance radar; (b) illustrative displayed trust scores.*

## X. What We Learned and Its Limits

Why we designed it this way. By treating the model as a ‘reader’ and the rules as a ‘guard’, the system becomes auditable. Citations are restricted to the statutory universe, quotes are checked verbatim and outputs follow a grammar-constrained schema. APLiance embeds legal judgement in a symbolic engine; Ssense incorporates normative reasoning within an aligned model bounded by deterministic checks (Table XXIII).

Conservatism. False allegations incur legal and reputational costs, so Ssense favours precision via silence filtering and safe-harbour guards. In practice, SimPO combined with repetitive compliant SFT boilerplate over-corrected into empty-array abstentions (`21/28` in `run1`, `24/28` in `run2`, and `62/140` buckets in `run3`), motivating prompt-matched retraining without boilerplate shortcuts.

Limitations & engineering priorities. Beyond Table V: (1) **no human annotation or expert legal review was performed in this stage** — supervised metrics measure agreement with AI-generated silver-standard annotations (model provenance disclosed in the AI Declaration; no Cohen’s κ reported), and 0 genuinely compliant policies appear in `N = 28` (specificity on clean policies remains unmeasured); (2) original `.jsonl` training files are absent on disk, so train–test overlap could not be audited; (3) the legacy single-chunk baseline covered `13.51%` mean chars with an 8-of-26 taxonomy and `30/30` sections exceeding 45 s; (4) the frozen 5-bucket router exhibits duplicated paragraph fill (`52.5%–54.3%` unique chars at `cap = 6,000`; raising to `12,000` inflates raw sum ratio to `150.6%` while reaching only `65.1%` unique chars), and several `dpdp_act_tree.json` entries are mislabeled with `8/26` enums absent (`Sec 18–44` missing); (5) the strict quote verifier falsely rejects `24/26` grounded `base` quotes (`−0.054` raw / `−0.044` active-NS Micro-F1), and `6/36` extracted rule-engine attributes remain unwired; (6) no commercial API baselines (`gpt-6-luna`, `gemini-3.8-flash`) were executed; (7) composite violations (§8(7) ∧ §4(1)) and a `64,000`-char crawl cap remain open; and (8) `p027.txt` (Thrillophilia) embeds a third-party Belgian AB InBev GDPR policy starting at line 82 (66.5% of file; excluded in `N = 27` sensitivity checks). An accompanying security and schema hardening pass tightened container configs, credential hashing, and schema separation (`docs/evaluation/FULL_SYSTEM_AUDIT_REPORT.md`).

Ethics and use. Only the SHA-256 policy ‘fingerprint’ and structured audit JSON are stored, never raw policy text or user identities, and all processing runs locally. Only public policies were audited. Ssense is decision support, not legal advice or a determination of the Data Protection Board or any court.

**Table XXIII. How Ssense differs from APLiance [7]**

| Area | APLiance | Ssense |
|---|---|---|
| Laws covered | Sections 1–7 only, 16 base attributes | 26 violation types across fiduciary-binding sections and Rules |
| Model used | Prompted proprietary GPT (closed weights) | Open-weights Ssense-DPDP-7B, rsLoRA + SimPO |
| Who makes the call | Model extracts attributes; ABAC engine decides | Aligned model reasons; Silence Filter and Symbolic Rule Backstop guard it |
| Handling of silence | Unknown attributes tested under every value | Ignored unless the policy makes an affirmative claim |
| Report format | Pass/fail with numbered violations | Schema-bound JSON with verbatim quote, citation, and 3-step rationale |
| Severity levels | None | Four tiers aligned to the Act’s Schedule [See Section 33(1)] |
| Citizen questions | None | Citizen dialogue grounded in hybrid retrieval over audit store |
| Evidence reported | 25 policies, 400 pairs, 94.5% acc. (in-sample dummy = 94.0%; human-labeled) | 28 valid policies, 728 cells (`base` `0.568` strict; `base+NS` `0.617`; AI silver labels, no human review) |

## XI. Conclusion and Future Work

*Project motive & core findings.* Ssense addresses sovereign, offline DPDP Act compliance auditing on a single 12 GB consumer GPU by decoupling neural clause reading from deterministic statutory verification (26-node taxonomy, Affirmative Duty Silence Filter, active-claim rule backstop, and schema validation). Across 28 valid Indian consumer privacy policies evaluated strictly against **archived AI-generated silver-standard labels** (no human adjudication or Cohen’s κ completed in this stage), two core conclusions emerge:

1) **Deterministic active-claim guardrails transfer across model generations.** Excluding the post-hoc-diagnosed `DPDP-M06` omission rule (`2 TP / 23 FP`), active-claim rules significantly lift every evaluated backbone under unified Holm-Bonferroni correction (`k = 10`): `Qwen2.5-7B-Instruct` (`0.568 → 0.617`, `p_holm = 2.75 × 10⁻⁴`), the fine-tuned adapter (`0.359 → 0.467`, `p_holm = 8.05 × 10⁻⁶`), and `Qwen/Qwen3.5-4B` (`0.493 → 0.544`, `p_holm = 0.0188`), while keeping `100.0%` of emitted DPDP references syntactically in-range (`§§1–44, R1–23`; gold-section match `44.4%`–`81.9%`), grounding `92.6%–98.9%` of quotes verbatim (extraction audit), and keeping cloud egress at `0 B`.
2) **The current fine-tuned adapter underperformed unadapted `Qwen2.5-7B-Instruct` on recall and Micro-F1.** `adapter` scored `0.053` vs. `0.287` (single-chunk) and `0.359` vs. `0.568` (strict 5-bucket RAG; cluster `ΔF1 = +0.217`, `Wilcoxon p = 8.6 × 10⁻⁵`; cell `p_holm = 0.229`), traced to memorized compliant boilerplate (`40.7%` of buckets), `41.8%` missing tail schema keys, and a training-prompt mismatch. Only `CONSENT_MECHANICS_VIOLATION` (`0.571` vs. `0.207`, `n = 22`) showed a clear non-artifact advantage. An exploratory post-hoc dual-model union (`0.650`) did **not** significantly exceed `base` plus active rules (`0.617`, `p_holm = 1.000`).

*Future Work Roadmap.* Three concrete milestones build directly on the released codebase and archived logs: (1) **backbone and training upgrades** — migrate to a newer long-context open-weights Transformer (with larger token budget, enabled thinking, grammar-constrained decoding on the consumer-GPU path, and disjoint/overlap policy routing), and retrain any future adapter on deduplicated, prompt-matched data free of compliant boilerplate shortcuts while retaining full training-data provenance; (2) **blind dual-human legal review** — independently annotate the clean `N = 27` corpus (reporting pre-adjudication Cohen’s κ and separating mandatory-disclosure deficiencies from conditional silence fallacies in `base`), adjudicate into `gold.json`, and re-score all frozen GPU logs offline with zero re-computation; and (3) **corpus, verifier, and parity completion** — re-scrape `p027.txt`, add clean compliant/safe-harbour policies to measure false-positive rate directly, refine near-verbatim verifier matching with `<statutory_rules>` anti-copy filtering, execute the 16-attribute APLiance parity benchmark, and evaluate larger/cloud baselines under matched prompts.

## Declaration of Generative AI and AI-Assisted Technologies

In accordance with journal transparency policies regarding generative AI and AI-assisted technologies, the authors disclose the following uses of automated models and tools during this research:

1) **Synthetic training-data generation (system artifact).** As documented in Section VI, synthetic instruction-tuning and preference traces used to train the preserved `audit-model-final-adapter` checkpoint were distilled using `Qwen2-72B-Instruct` alongside statutory excerpts from `dpdp_act_tree.json` and public privacy-policy text.
2) **Automated evaluation reference labels.** Provisional silver-standard annotations archived in `eval/ai_draft_labels/` were generated and cross-checked solely by automated language models (using multi-agent AI annotation following our labelling guide and output schema, without exposure to Ssense inference outputs; exact annotator model IDs/versions should be inserted by the authors prior to submission). **No independent human legal annotation or Cohen’s κ was conducted in this stage**; accordingly, all supervised metrics quantify agreement with an AI-generated reference set rather than human-validated legal accuracy. Potential stylistic or model-family overlap between automated annotators and evaluated backbones is noted as a limitation.
3) **Software engineering, scripting, and editing.** AI-assisted coding and writing tools supported codebase auditing, evaluation/plotting script implementation, and manuscript editing. All reported quantitative values, intervals, and figures were computed deterministically by reproducible Python scripts (`scripts/reproduce_section8_stats.py`, `ml/evals/run_real_eval.py`, `scripts/eval_multi_layer.py`) from archived local GPU inference logs.
4) **Author responsibility.** The authors reviewed and verified the architecture, codebase, scripts, disclosures, and manuscript text and assume full responsibility for the integrity, accuracy, and scientific conclusions of the published work.

## Data and Code Availability

To ensure full reproducibility and auditability, the submission package (`ssense_all_final.zip`) includes: (i) the complete frozen inference logs and manifests (`eval/run1/`, `eval/run2_option_a/`, `eval/run3_multilayer_4bit_1024/`, `eval/sota_baselines/`, `eval/smoke_8gb/`); (ii) the evaluated policy texts (`eval/policies_v2_n28/` and the clean `N = 27` subset `eval/policies_v2_n27/` excluding contaminated `p027.txt`), source metadata (`eval/policy_sources.csv`), and archived AI-generated silver-standard reference annotations (`eval/ai_draft_labels/`); (iii) the canonical contract schemas and aligned DPDP Act/Rules 1–23 statutory tree (`libs/contracts/schemas/`); (iv) all evaluation, statistical, and figure-generation scripts (`ml/evals/`, `scripts/`); and (v) core serving/guardrail source modules and hardened container configurations (`apps/slm-server/`). Original `.jsonl` synthetic training files are no longer present on disk and are therefore unavailable for train–test overlap auditing; all trained adapter weights and inference checkpoints remain preserved locally.

## References

\[1] Justice K. S. Puttaswamy (Retd.) and Anr. v. Union of India and Ors., (2017) 10 SCC 1 (Supreme Court of India, Writ Petition (Civil) No. 494 of 2012, Aug. 24, 2017). [Online]. Available: https://indiankanoon.org/doc/91938676/

\[2] Ministry of Law and Justice (Legislative Department), The Digital Personal Data Protection Act, 2023, Act No. 22 of 2023, Gazette of India, Extraordinary, Part II, Sec. 1, Aug. 11, 2023. [Online]. Available: https://www.meity.gov.in/documents/act-and-policies/digital-personald ata-protection-act-2023-gDOogjN6

\[3] Ministry of Electronics and Information Technology (MeitY), The Digital Personal Data Protection Rules, 2025, G.S.R. 846(E), Gazette of India, Extraordinary, Part II, Sec. 3(i), Nov. 13, 2025 (corrigendum G.S.R. 892(E), Dec. 10, 2025). [Online]. Available: https://www.meity.gov.in/d ata-protection/dpdp-rules-2025

\[4] PwC India, “How aware and prepared are Indian consumers and busi- nesses to navigate the new era of digital privacy? A survey of India’s data privacy landscape,” Survey Report, Oct. 2024. [Online]. Available: https://www.pwc.in/assets/pdfs/aware-prepared-indian-consumersbusinesses-navigate-new-era-digital-privacy.pdf

\[5] M. Dahl, V. Magesh, M. Suzgun, and D. E. Ho, “Large legal fictions: Profiling legal hallucinations in large language models,” Journal of Legal Analysis, vol. 16, no. 1, pp. 64–93, 2024, doi: 10.1093/jla/laae003. [Online]. Available: https://doi.org/10.1093/jla/laae003

\[6] N. F. Liu, K. Lin, J. Hewitt, A. Paranjape, M. Bevilacqua, F. Petroni, and P. Liang, “Lost in the middle: How language models use long contexts,” Trans. Assoc. Comput. Linguistics (TACL), vol. 12, pp. 157–173, 2024, doi: 10.1162/tacl_a_00638. [Online]. Available: https://aclanthology.org /2024.tacl-1.9/

\[7] A. K. Dhakar, A. Sinha, and S. Sural, “Privacy as permissible opera- tions: An ABAC framework for policy–law compliance,” arXiv preprint arXiv:2604.10832, 2026 (accepted to ACM CCS 2026, Poster Track). [Online]. Available: https://arxiv.org/abs/2604.10832

\[8] S. Paul, A. Mandal, P. Goyal, and S. Ghosh, “Pre-trained language models for the legal domain: A case study on Indian law,” in Proc. 19th Int. Conf. Artif. Intell. Law (ICAIL ’23), 2023, pp. 187–196, doi: 10.1145/3594536.3595165. [Online]. Available: https://doi.org/10.1145/3594536.3595165

\[9] A. Tiwari, P. Kalamkar, A. Banerjee, S. Karn, V. Hemachandran, and S. Gupta, “Aalap: AI assistant for legal & paralegal functions in India,” arXiv preprint arXiv:2402.01758, 2024. [Online]. Available: https://arxiv.org/abs/2402.01758

\[10] Qwen Team, “Qwen2.5 technical report,” arXiv preprint arXiv:2412.15115, 2024. [Online]. Available: https://arxiv.org/abs/2412.15115

\[11] D. Kalajdzievski, “A rank stabilization scaling factor for fine-tuning with LoRA,” arXiv preprint arXiv:2312.03732, 2023. [Online]. Available: https://arxiv.org/abs/2312.03732

\[12] Y. Meng, M. Xia, and D. Chen, “SimPO: Simple preference optimiza- tion with a reference-free reward,” in Advances in Neural Information Processing Systems (NeurIPS), vol. 37, 2024, pp. 124198–124235, doi: 10.52202/079017-3946. [Online]. Available: https://proceedings.neurips.cc/paper_files/paper/2024/hash/e099c1c9699814af0be873a175361713A bstract-Conference.html

\[13] E. J. Hu, Y. Shen, P. Wallis, Z. Allen-Zhu, Y. Li, S. Wang, L. Wang, and W. Chen, “LoRA: Low-rank adaptation of large language models,” in Proc. Int. Conf. Learn. Represent. (ICLR), 2022. [Online]. Available: https://arxiv.org/abs/2106.09685

\[14] R. Rafailov, A. Sharma, E. Mitchell, C. D. Manning, S. Ermon, and C. Finn, “Direct preference optimization: Your language model is secretly a reward model,” in Advances in Neural Information Processing Systems (NeurIPS), vol. 36, 2023, pp. 53728–53741, doi: 10.52202/075280-2338. [Online]. Available: https://proceedings.neurips.cc/paper_files/paper/2023/hash/a85b405ed65c6477a4fe8302b5e06ce7-Abstract-Conference.html

\[15] S.-C. Lin, L. Gao, B. Oguz, W. Xiong, J. Lin, W.-t. Yih, and X. Chen, “FLAME: Factuality-aware alignment for large language models,” in Advances in Neural Information Processing Systems (NeurIPS), vol. 37, 2024, pp. 115588–115614, doi: 10.52202/079017-3671. [Online]. Available: https://proceedings.neurips.cc/paper_files/paper/2024/hash/d16 152d53088ad779ffa634e7bf66166-Abstract-Conference.html

\[16] Y. Dong, C. F. Ruan, Y. Cai, Z. Xu, Y. Zhao, R. Lai, and T. Chen, “XGrammar: Flexible and efficient structured generation engine for large language models,” in Proc. Mach. Learn. Syst. (MLSys), vol. 7, 2025. [Online]. Available: https://mlsys.org/2025/papers/503258ce-0d56-57478 428-1d451e247081

\[17] N. Guha et al., “LegalBench: A collaboratively built benchmark for measuring legal reasoning in large language models,” in Advances in Neural Information Processing Systems (NeurIPS), vol. 36, 2023, pp. 44123–44279. [Online]. Available: https://proceedings.neurips.cc/paper_files/paper/2023/hash/89e44582fd28ddfea1ea4dcb0ebbf4b0-AbstractDat asets_and_Benchmarks.html

\[18] P. Colombo et al., “SaulLM-7B: A pioneering large language model for law,” arXiv preprint arXiv:2403.03883, 2024. [Online]. Available: https://arxiv.org/abs/2403.03883

\[19] S. Yue, S. Liu, Y. Zhou, C. Shen, S. Wang, Y. Xiao, B. Li, Y. Song, X. Shen, W. Chen, X. Huang, and Z. Wei, “LawLLM: Intelligent legal system with legal reasoning and verifiable retrieval,” in Database Systems for Advanced Applications (DASFAA 2024), Part V, LNCS, vol. 14854, Springer, 2024, pp. 304–321, doi: 10.1007/978-981-97-5569-1_19. [Online]. Available: https://link.springer.com/chapter/10.1007/978-981-97-5569-1_19

\[20] A. Louis, G. van Dijck, and G. Spanakis, “Interpretable long-form legal question answering with retrieval-augmented large language models,” in Proc. 38th AAAI Conf. Artif. Intell. (AAAI-24), vol. 38, no. 20, 2024, pp. 22266–22275, doi: 10.1609/aaai.v38i20.30232. [Online]. Available: https://ojs.aaai.org/index.php/AAAI/article/view/30232

\[21] A. Joshi, S. Paul, A. Sharma, P. Goyal, S. Ghosh, and A. Modi, “IL-TUR: Benchmark for Indian legal text understanding and reasoning,” in Proc. 62nd Annu. Meeting Assoc. Comput. Linguistics (ACL), vol. 1 (Long Papers), 2024, pp. 11460–11499, doi: 10.18653/v1/2024.acl-long.618. [Online]. Available: https://aclanthology.org/2024.acl-long.618/

\[22] Y. Wang, Y. Kordi, S. Mishra, A. Liu, N. A. Smith, D. Khashabi, and H. Hajishirzi, “Self-Instruct: Aligning language models with self-generated instructions,” in Proc. 61st Annu. Meeting Assoc. Comput. Linguistics (ACL), vol. 1 (Long Papers), 2023, pp. 13484–13508, doi: 10.18653/v1/2023.acl-long.754. [Online]. Available: https://aclanthology .org/2023.acl-long.754/

\[23] S. Mukherjee, A. Mitra, G. Jawahar, S. Agarwal, H. Palangi, and A. Awadallah, “Orca: Progressive learning from complex explanation traces of GPT-4,” arXiv preprint arXiv:2306.02707, 2023. [Online]. Available: https://arxiv.org/abs/2306.02707

\[24] N. Shinn, F. Cassano, A. Gopinath, K. Narasimhan, and S. Yao, “Reflex- ion: Language agents with verbal reinforcement learning,” in Advances in Neural Information Processing Systems (NeurIPS), vol. 36, 2023, pp. 8634–8652. [Online]. Available: https://proceedings.neurips.cc/paper_files/paper/2023/hash/1b44b878bb782e6954cd888628510e90Abstract-Conference.html

\[25] I. Shumailov, Z. Shumaylov, Y. Zhao, N. Papernot, R. Anderson, and Y. Gal, “AI models collapse when trained on recursively generated data,” Nature, vol. 631, no. 8022, pp. 755–759, 2024, doi: 10.1038/s41586-024-07566-y. [Online]. Available: https://www.nature.com/articles/s41586-0 24-07566-y

\[26] K. Lee et al., “Deduplicating training data makes language models better,” in Proc. 60th Annu. Meeting Assoc. Comput. Linguistics (ACL), vol. 1 (Long Papers), 2022, pp. 8424–8445, doi: 10.18653/v1/2022.acl-long.577. [Online]. Available: https://aclanthology.org/2022.acl-long.577/

\[27] K. Greshake, S. Abdelnabi, S. Mishra, C. Endres, T. Holz, and M. Fritz, “Not what you’ve signed up for: Compromising real-world LLM-integrated applications with indirect prompt injection,” in Proc. 16th ACM Workshop Artif. Intell. Secur. (AISec ’23), 2023, pp. 79–90, doi: 10.1145/3605764.3623985. [Online]. Available: https://doi.org/10.1145/3605764.3623985

\[28] S. Chen, A. Zharmagambetov, S. Mahloujifar, K. Chaudhuri, D. Wagner, and C. Guo, “SecAlign: Defending against prompt injection with preference optimization,” in Proc. 2025 ACM SIGSAC Conf. Comput. Commun. Secur. (CCS ’25), 2025, pp. 2833–2847, doi: 10.1145/3719027.3744836. [Online]. Available: https://doi.org/10.1145/3719027.3744836

\[29] S. Wilson et al., “The creation and analysis of a website privacy policy corpus,” in Proc. 54th Annu. Meeting Assoc. Comput. Linguistics (ACL), vol. 1 (Long Papers), 2016, pp. 1330–1340, doi: 10.18653/v1/P16-1126. [Online]. Available: https://aclanthology.org/P16-1126/

\[30] H. Harkous, K. Fawaz, R. Lebret, F. Schaub, K. G. Shin, and K. Aberer, “Polisis: Automated analysis and presentation of privacy policies using deep learning,” in Proc. 27th USENIX Secur. Symp. (USENIX Security ’18), 2018, pp. 531–548. [Online]. Available: https://www.usenix.org/conference/usenixsecurity18/presentation/harkous

\[31] S. Liu, B. Zhao, R. Guo, G. Meng, F. Zhang, and M. Zhang, “Have you been properly notified? Automatic compliance analysis of privacy policy text with GDPR Article 13,” in Proc. Web Conf. 2021 (WWW ’21), 2021, pp. 2154–2164, doi: 10.1145/3442381.3450022. [Online]. Available: https://doi.org/10.1145/3442381.3450022

\[32] E. Vanezi, G. Zampa, C. Mettouris, A. Yeratziotis, and G. A. Pa- padopoulos, “CompLicy: Evaluating the GDPR alignment of privacy policies—A study on web platforms,” in Research Challenges in Information Science (RCIS 2021), LNBIP, vol. 415, Springer, Cham, 2021, pp. 152–168, doi: 10.1007/978-3-030-75018-3_10. [Online]. Available: https://link.springer.com/chapter/10.1007/978-3-030-75018-3_10

\[33] M. B. Musa, S. M. Winston, G. Allen, J. Schiller, K. Moore, S. Quick, J. Melvin, P. Srinivasan, M. E. Diamantis, and R. Nithyanand, “C3PA: An open dataset of expert-annotated and regulation-aware privacy policies to enable scalable regulatory compliance audits,” in Proc. 2024 Conf. Empirical Methods Nat. Lang. Process. (EMNLP), 2024, pp. 3710–3722, doi: 10.18653/v1/2024.emnlp-main.217. [Online]. Available: https://aclanthology.org/2024.emnlp-main.217/

\[34] L. Zheng, W.-L. Chiang, Y. Sheng, S. Zhuang, Z. Wu, Y. Zhuang, Z. Lin, Z. Li, D. Li, E. P. Xing, H. Zhang, and I. Stoica, “Judging LLM-as-a-judge with MT-Bench and Chatbot Arena,” in Advances in Neural Information Processing Systems (NeurIPS), vol. 36, 2023, pp. 46595– 46623. [Online]. Available: https://proceedings.neurips.cc/paper_files/paper/2023/hash/91f18a1287b398d378ef22505bf41832-AbstractDataset s_and_Benchmarks.html

\[35] Y. Liu, D. Iter, Y. Xu, S. Wang, R. Xu, and C. Zhu, “G-Eval: NLG evaluation using GPT-4 with better human alignment,” in Proc. 2023 Conf. Empirical Methods Nat. Lang. Process. (EMNLP), 2023, pp. 2511– 2522, doi: 10.18653/v1/2023.emnlp-main.153. [Online]. Available: https: //aclanthology.org/2023.emnlp-main.153/

\[36] R. Dror, G. Baumer, S. Shlomov, and R. Reichart, “The hitchhiker’s guide to testing statistical significance in natural language processing,” in Proc. 56th Annu. Meeting Assoc. Comput. Linguistics (ACL), vol. 1 (Long Papers), 2018, pp. 1383–1392, doi: 10.18653/v1/P18-1128. [Online]. Available: https://aclanthology.org/P18-1128/

\[37] L. D. Brown, T. T. Cai, and A. DasGupta, “Interval estimation for a binomial proportion,” Statistical Science, vol. 16, no. 2, pp. 101–133, 2001, doi: 10.1214/ss/1009213286. [Online]. Available: https://doi.org/10.1214/ss/1009213286

\[38] P. Koehn, “Statistical significance tests for machine translation evaluation,” in Proc. 2004 Conf. Empirical Methods Nat. Lang. Process. (EMNLP), 2004, pp. 388–395. [Online]. Available: https://aclanthology.org/W04-3250/

\[39] A. M. McDonald and L. F. Cranor, “The cost of reading privacy policies,” I/S: A Journal of Law and Policy for the Information Society, vol. 4, no. 3, pp. 543–568, 2008. [Online]. Available: https://hdl.handle.net/1811/72839

\[40] S. E. Robertson and H. Zaragoza, “The probabilistic relevance framework: BM25 and beyond,” Found. Trends Inf. Retrieval, vol. 3, no. 4, pp. 333–389, 2009, doi: 10.1561/1500000019. [Online]. Available: https: //www.staff.city.ac.uk/~sbrp622/papers/foundations_bm25_review.pdf

\[41] S. Xiao, Z. Liu, P. Zhang, N. Muennighoff, D. Lian, and J.-Y. Nie, “C-Pack: Packed resources for general Chinese embeddings,” in Proc. 47th Int. ACM SIGIR Conf. Res. Dev. Inf. Retrieval (SIGIR ’24), 2024, pp. 641–649, doi: 10.1145/3626772.3657878. [Online]. Available: https: //doi.org/10.1145/3626772.3657878

\[42] P. Lewis, E. Perez, A. Piktus, F. Petroni, V. Karpukhin, N. Goyal, H. Küttler, M. Lewis, W.-t. Yih, T. Rocktäschel, S. Riedel, and D. Kiela, “Retrieval-augmented generation for knowledge-intensive NLP tasks,” in Advances in Neural Information Processing Systems (NeurIPS), vol. 33, 2020, pp. 9459–9474. [Online]. Available: https://proceedings.neurips.cc /paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html

\[43] G. V. Cormack, C. L. A. Clarke, and S. Büttcher, “Reciprocal rank fusion outperforms Condorcet and individual rank learning methods,” in Proc. 32nd Int. ACM SIGIR Conf. Res. Dev. Inf. Retrieval (SIGIR ’09), 2009, pp. 758–759, doi: 10.1145/1571941.1572114. [Online]. Available: https://doi.org/10.1145/1571941.1572114

\[44] J. Chen, S. Xiao, P. Zhang, K. Luo, D. Lian, and Z. Liu, “M3- Embedding: Multi-linguality, multi-functionality, multi-granularity text embeddings through self-knowledge distillation,” in Findings of Assoc. Comput. Linguistics: ACL 2024, 2024, pp. 2318–2335, doi: 10.18653/v1/2024.findings-acl.137. [Online]. Available: https://aclanthology.org/2024.findings-acl.137/

\[45] T. Zhang, S. G. Patil, N. Jain, S. Shen, M. Zaharia, I. Stoica, and J. E. Gonzalez, “RAFT: Adapting language model to domain specific RAG,” in Proc. 1st Conf. Lang. Modeling (COLM), 2024. [Online]. Available: https://arxiv.org/abs/2403.10131

\[46] Qwen Team (A. Yang et al.), “Qwen2 technical report,” arXiv preprint arXiv:2407.10671, 2024. [Online]. Available: https://arxiv.org/abs/2407.1 0671

\[47] A. Z. Broder, “On the resemblance and containment of documents,” in Proc. Compression and Complexity of Sequences (SEQUENCES ’97), IEEE, 1997, pp. 21–29, doi: 10.1109/SEQUEN.1997.666900. [Online]. Available: https://doi.org/10.1109/SEQUEN.1997.666900

\[48] N. Jain, P.-y. Chiang, Y. Wen, J. Kirchenbauer, H.-M. Chu, G. Somepalli, B. R. Bartoldson, B. Kailkhura, A. Schwarzschild, A. Saha, M. Goldblum, J. Geiping, and T. Goldstein, “NEFTune: Noisy embeddings improve instruction finetuning,” in Proc. Int. Conf. Learn. Represent. (ICLR), 2024. [Online]. Available: https://arxiv.org/abs/2310.05914

\[49] A. Saxena, “Prompt lookup decoding,” GitHub repository, Nov. 2023. [Online]. Available: https://github.com/apoorvumang/prompt-lookup-decoding/

\[50] R. Flesch, “A new readability yardstick,” J. Appl. Psychol., vol. 32, no. 3, pp. 221–233, 1948, doi: 10.1037/h0057532. [Online]. Available: https://doi.org/10.1037/h0057532

\[51] J. P. Kincaid, R. P. Fishburne Jr., R. L. Rogers, and B. S. Chissom, “Deriva- tion of new readability formulas (Automated Readability Index, Fog Count and Flesch Reading Ease Formula) for Navy enlisted personnel,” Research Branch Report 8-75, Naval Technical Training Command, U.S. Naval Air Station Memphis, Millington, TN, 1975 (DTIC ADA006655). [Online]. Available: https://stars.library.ucf.edu/istlibrary/56/

\[52] H. W. Kuhn, “The Hungarian method for the assignment problem,” Naval Research Logistics Quarterly, vol. 2, no. 1–2, pp. 83–97, 1955, doi: 10.1002/nav.3800020109. [Online]. Available: https://doi.org/10.1002/nav.3800020109
