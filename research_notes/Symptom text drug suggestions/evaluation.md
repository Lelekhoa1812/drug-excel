# Evaluation metrics for symptom-phrase → drug-name association (computable local benchmark)

**Scope:** A small transformer (on the order of tens of thousands of parameters) reads a **short symptom phrase** and emits **one drug name string**. Training and labels come from **public text associations** (e.g. indication–symptom pipelines, RxNorm/MEDI-style indication links, curated symptom→drug pair files). The benchmark scores **whether the emitted name matches a held-out association in the local qrels**, not whether a clinician should prescribe the drug, nor dose, safety, or efficacy.

**Published vs. proposed:** Definitions tied to textbooks, TREC-style tooling, or peer-reviewed benchmarks are **published**. Split rules, composites, pass bars, and dose heuristics tailored to this spreadsheet formula model are **proposed (project)** and labeled below.

**Non-goals (explicit):** treatment correctness, patient appropriateness, off-label validity, pharmacologic mechanism, or human clinical review. Product copy should state **“lexical association recall over public pairs”**, not medical advice.

---

## What retrieval metrics fit mapping a symptom phrase to drug names (Recall@1, held-out exact match, synonym credit)?

### Takeaway

Treat each symptom phrase as an **IR query** and each acceptable drug string as a **relevant document** in a qrel. Because the UI returns **one** name, primary published scores are **Hit@1 / Success@1** (equivalent to **Recall@1** when the model produces a single prediction and synonym-expanded matching is used), **strict exact match** on a designated held-out pair, and **Relaxed Hit@1** when multiple normalized drug aliases or RxNorm-equivalent IN strings count as correct. **Mean Reciprocal Rank (MRR)** applies if you evaluate a **beam or ranked candidate list**; with one emission only, MRR collapses to Hit@1. For **multiple gold drugs per phrase**, report **micro-averaged Recall@1** per standard IR (hit counts toward coverage of the relevant set) and separately **any-correct accuracy** for user-facing UX.

### Cited Findings

**Core IR definitions (rank cut-off k)**

- **Recall@k** = |relevant items in top‑k| / |all relevant items for that query|; not rank-aware within top‑k. — [Weaviate retrieval metrics](https://weaviate.io/blog/retrieval-evaluation-metrics); [Pinecone offline evaluation](https://www.pinecone.io/learn/offline-evaluation/); [Evret Recall](https://kaivid-labs.github.io/evret/metrics/recall/)
- **Hit@k / Success@k** = 1 if **at least one** relevant document appears in the top‑k results, else 0; mean over queries is the fraction of queries with a hit. Differs from Recall@k when |relevant| > 1. — [IRAI 2026 Session 5 deck](https://irai.stai-lab.org/s/5/deck); [unrag eval metrics](https://unrag.dev/docs/eval/metrics)
- **MRR**: reciprocal rank of the **first** relevant result, averaged over queries; suited to **single-answer** retrieval. When each query has exactly one relevant document, MRR equals average precision. — [Stanford CS276 evaluation handout](https://web.stanford.edu/class/cs276/handouts/EvaluationNew-handout-1-per.pdf); [Springer Encyclopedia MRR](https://link.springer.com/referenceworkentry/10.1007/978-1-4899-7993-3_488-2); [Qdrant retrieval relevance guide](https://qdrant.tech/documentation/search-evaluation/retrieval-relevance/)
- **Hit@1** for RAG: score 1 iff the top-ranked item matches any relevant document ID. — [Manning liveBook Hit@1](https://livebook.manning.com/learn/concepts/hit-1--metric/llm-customization-and-fine-tuning)
- TREC-aligned implementations treat **success** at k, **recip_rank** (MRR), and **recall** with a fixed cutoff; duplicate doc IDs at multiple ranks are counted once at first rank. — [lasagna knowledge_evaluation_sdk metrics](https://github.com/dolev31/lasagna/blob/main/src/lasagna/knowledge_evaluation_sdk/docs/metrics.md)

**Single-string output ⇒ Recall@1 vs Hit@1**

- For **one emitted drug name** per phrase (no ranking), map the emission into a length‑1 ranked list. Then **Hit@1** = **Success@1** = 1 iff the string matches any gold name under the chosen matcher. **Recall@1** with multiple gold drugs = 1/|R| if the prediction hits any member of relevant set R, else 0 (standard multi-relevant definition). — [Evret Recall@k formula](https://kaivid-labs.github.io/evret/metrics/recall/); [Manning RAG foundational ideas on Recall@k](https://livebook.manning.com/learn/concepts/recall--metric/retrieval-augmented-generation-the-foundational-ideas)

**Biomedical linking: top‑1 and synonym-tolerant scoring**

- Biomedical entity linking reports **recall@1** (top candidate equals gold entity ID); recall@1 equals **accuracy** for a single candidate. — [EMNLP 2023 BioEL survey](https://aclanthology.org/2023.emnlp-main.893.pdf); [BELB protocol](https://pmc.ncbi.nlm.nih.gov/articles/PMC10681865/)
- **Relaxed** evaluation: prediction correct if **any** predicted normalization matches **any** gold normalization. **Strict**: all predicted normalizations must match. **Basic**: random tie-break among equal scores. — [EMNLP 2023 BioEL §5](https://aclanthology.org/2023.emnlp-main.893.pdf); [NAACL 2025 BioEL package](https://aclanthology.org/2025.findings-naacl.93.pdf)
- BELB uses **OR over multiple gold entities** for composite mentions; **lenient** synonym lists can overestimate performance; **strict** marks ambiguous multi-entity lists wrong. — [BELB §2.3](https://pmc.ncbi.nlm.nih.gov/articles/PMC10681865/)
- Medication normalization: **Normalized** RxNorm matching ignores word order, punctuation, inflections, and **salt forms** (e.g. “morphine sulfate” → “morphine”); abbreviations expand (e.g. hctz → hydrochlorothiazide). — [RxNav findRxcuiByString](https://lhncbc.nlm.nih.gov/RxNav/APIs/api-RxNorm.findRxcuiByString.html); [Managing clinical drug name variation (RxNormNorm)](https://pmc.ncbi.nlm.nih.gov/articles/PMC3041346/)

**Exact match with alias sets (QA-style)**

- **Exact match (EM)** after normalization; evaluate against **reference + aliases** and take the **best** score (SQuAD-style, no LLM judge). — [lasagna answer_metrics](https://github.com/dolev31/lasagna/blob/main/src/lasagna/knowledge_evaluation_sdk/docs/metrics.md)
- **Answer containment**: 1.0 if any normalized reference appears as contiguous tokens in the prediction (useful for extra tokens from a generative head). — same source

**KG / association-completion analog (symptom–drug as links)**

- **Hits@k** and **MRR** on link prediction: rank candidate tail entities; **filter** known true triples so training edges do not inflate scores. CODEX-S reports Hits@1 ≈ 0.29–0.36 for strong embedding baselines on small graphs. — [CODEX benchmark](https://arxiv.org/pdf/2009.07810v2.pdf)

**Ground-truth construction (public pairs, not clinical adjudication)**

- Punyala et al. chain **drug–indication** (RxNorm MED‑RT, SIDER) with **disease–symptom** (MedlinePlus + NLP) to build drug–indication–symptom tuples for confounder analysis; physician review estimated **76–86% precision** on drug–indication extraction (quality of **source mapping**, not a generative model score). — [Eur J Clin Pharmacol 2020](https://doi.org/10.1007/s00228-020-02898-w); [PMC7419351](https://pmc.ncbi.nlm.nih.gov/articles/PMC7419351/)
- MEDI-2 aggregates public indication strings with estimated **0.60 precision** (all resources) and **0.92** on a high-precision subset (RxNorm or ≥3 sources). — [MEDI-2](https://pmc.ncbi.nlm.nih.gov/articles/PMC8460636/)

### Inferences (proposed project metrics)

**Qrel schema (local, computable)**

| Field | Meaning |
|--------|---------|
| `phrase_id` | Stable ID for normalized symptom phrase |
| `phrase_text` | Surface form fed to the model |
| `relevant_drug_ids` | Set of drug keys from the committed name list |
| `relevant_names` | Raw strings + alias list per id (IN, PIN stripped salt, lowercase) |
| `primary_drug_id` | **One** held-out pair drug for **Pair-EM** (see split section) |
| `provenance` | Source tag (e.g. `rxnorm_may_treat`, `sider_indication`, `symptom_indication_join`) — not shown to the model at eval |

**Published metrics to report (primary table)**

| Metric | Type | Definition for this task |
|--------|------|---------------------------|
| **Hit@1** (alias-relaxed) | Published | 1 iff normalized prediction ∈ ⋃ aliases(`relevant_names`) |
| **Pair-EM** | Published EM + project qrel | 1 iff prediction matches **primary** held-out drug (strict string after canon) |
| **Recall@1** | Published | With single output: 1/|R| if Hit@1 under relaxed matching, else 0 |
| **MRR@k** | Published | Only if beam width k > 1; else omit or equals Hit@1 |
| **Hit@k** / **Recall@k** | Published | If spreadsheet or decode returns ranked top‑k strings |

**Synonym credit ladder (proposed; ordered strict → loose)**

1. **Strict-EM:** Unicode NFKC, lowercase, single spaces, compare to `primary` canonical name only.
2. **Alias-EM (recommended headline):** best match over `relevant_names` per drug id (same normalization as SQuAD EM pipeline: lowercase, strip punctuation/articles optional for Latin drug tokens).
3. **RxNorm-normalized match (proposed):** map prediction and each gold to a **local** normalization table mirroring RxNorm rules (salt strip list from RxNormNorm; no live API required at eval if aliases precomputed). — rules from [PMC3041346](https://pmc.ncbi.nlm.nih.gov/articles/PMC3041346/)
4. **Same-ingredient-id:** 1 iff `drug_id(pred)` = any `relevant_drug_id` (requires building ids from RxCUI or internal hash of IN).

Use **Alias-EM** for the public-facing leaderboard; report **Strict Pair-EM** as a stricter column. Do **not** call Alias-EM “clinical accuracy.”

**Ambiguity diagnostics (proposed)**

| Bucket | Definition | Expected metric behavior |
|--------|------------|---------------------------|
| `|R| = 1` | Unique gold drug for phrase in qrels | Hit@1 ≈ Recall@1 |
| `2 ≤ |R| ≤ 5` | Moderate ambiguity | Random baseline Hit@1 ≈ 1/|R| under uniform |
| `|R| > 5` | High ambiguity (common symptoms) | Hit@1 ceiling low; prefer **any-hit Recall@1** + **freq baseline** |

**Frequency / co-occurrence baselines (proposed, computable)**

- **Majority@train:** most frequent drug linked to phrase in train qrels only.
- **Global-majority:** most common drug in train (sanity check).
- **String-overlap retrieval:** BM25 or token overlap phrase→indication text from pair construction (upper bound for non-neural retrieval).

Compare **Alias-EM** and **Hit@1** against these; literature analogy: link-prediction **Hits@1** often 0.12–0.45 on sparse graphs even for strong baselines. — [CODEX](https://arxiv.org/pdf/2009.07810v2.pdf); [CS-KG table](https://www.nature.com/articles/s41597-025-05200-8/tables/3)

### Gaps

- No standard leaderboard for **symptom phrase → generic drug name** generation; MEDI/Punyala resources are **KB quality** studies, not LM benchmarks.
- Physician precision on drug–indication labels (76–99%) describes **gold noise**, not a target model score. — [PMC7419351](https://pmc.ncbi.nlm.nih.gov/articles/PMC7419351/)

---

## How should a test split avoid leaking the same drug name or the same phrase between train and test?

### Takeaway

Use a **three-way disjointness** rule at minimum: (1) **drug-entity split** — no drug id in both train and test qrels; (2) **phrase split** — no normalized symptom phrase in both; (3) **pair holdout** — test evaluates `(phrase, primary_drug)` tuples absent from train. Random row splits inflate scores when the same drug or phrase appears in both partitions (memorization). NER-style work shows **2–10 percentage point F1 inflation** from entity contamination; gene-name tasks show **~70% train–test mention overlap** under random splits. — [EACL 2021 leakage](https://doi.org/10.18653/v1/2021.eacl-main.113); [ACL 2025 Findings NER splits](https://aclanthology.org/2025.findings-acl.504.pdf)

### Cited Findings

- Random train/test splits let **near-duplicate inputs or labels** leak across partitions; document-unique folds reduce overlap. — [EACL 2021](https://doi.org/10.18653/v1/2021.eacl-main.113)
- **Entity contamination** in NER benchmarks raises reported F1 by **2–10%** vs entities never seen in training; minimum-cut splits can reach **~0% contamination**. — [ACL 2025 Findings](https://aclanthology.org/2025.findings-acl.504.pdf)
- Link prediction evaluation **filters** known true edges from ranked candidates so train triples do not count as false negatives. — [CODEX §5.1](https://arxiv.org/pdf/2009.07810v2.pdf)

### Inferences (proposed split protocol)

**Normalization for phrase grouping**

- Lowercase, Unicode NFKC, collapse whitespace, optional stopword list (“pain”, “severe” kept as domain terms).
- Optional: map to UMLS CUI if the benchmark stores CUIs from Punyala/MEDI pipelines (same CUI = same phrase group). — [PMC7419351 methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC7419351/)

**Recommended split (drug-disjoint + phrase-disjoint + pair holdout)**

```text
1. Assign each drug_id to exactly one of {train, val, test} (e.g. 70/10/20).
2. Assign each phrase_id to exactly one split (same ratios, independently).
3. Keep a pair (phrase_id, drug_id) only if BOTH sides belong to that split.
4. Val/test qrels may list multiple relevant drugs per phrase_id, but every
   listed drug must belong to the same split as the phrase.
```

**Held-out pair for Pair-EM**

- For each test `phrase_id`, designate **one** `primary_drug_id` (e.g. highest public co-occurrence score, or deterministic hash tie-break).
- **Pair-EM** uses only `primary`; **Alias Hit@1** uses full `relevant_drug_ids` in test.

**Leakage audits (computable sanity checks)**

| Check | Fail if |
|--------|---------|
| Drug leakage | any `drug_id` in both train and test pair files |
| Phrase leakage | any `phrase_id` or normalized text in both |
| Pair leakage | identical `(phrase_id, drug_id)` in train and test |
| Alias leakage | test `primary` string equals train-only drug’s exact surface form **and** that drug is train-split only — OK by design; flag if **phrase** also appeared in train with same primary |
| Near-duplicate phrases | cosine Jaccard on word sets > 0.9 across splits (report %; optional exclude) |

**Indication-text leakage (proposed)**

- If training features include **indication prose** from SPL, split by **source document / SPL set id** so no label document appears in both train and feature store. Random phrase splits are insufficient when indications repeat across drugs.

**Evaluating ranked candidates with filter (published rule)**

- When scoring beams, **remove** from candidates any drug that forms a train-labeled pair `(phrase_id, drug_id)` if you use filtered ranking metrics à la KG completion. — [CODEX filtering](https://arxiv.org/pdf/2009.07810v2.pdf)

### Gaps

- No published split protocol specifically for **symptom–drug generative** models; rules adapt NER entity splits and KG filters.
- Phrase normalization without UMLS may leave synonym leakage (`headache` vs `head pain`); fixing this needs a lexicon (SNOMED/MeSH) outside a pure name-list eval unless bundled in qrels.

---

## What failure checks are computable (empty output, charset, OOV, dose-like strings, dinosaur residue)?

### Takeaway

Report **failure-mode rates** separately from Hit@1 so a model cannot trade gibberish for association accuracy. Published drug-naming guidance supports **letter-only generic-style** outputs and warns against **unpronounceable letter–digit mixtures**; prior project notes on character-level **drug prefix** models define analogous **charset, OOV, empty, length, and dinosaur-residue** checks. Adapt those to symptom→drug emission.

### Cited Findings

- WHO INN principles discourage **isolated letters, numbers, and hyphenation** in invented names; USAN aligns on avoiding certain consonant patterns. — [WHO INN Annex](https://www.who.int/gb/ebwha/pdf_files/EB115-REC1/e/Annexes.pdf); [AMA USAN FAQ](https://www.ama-assn.org/about/united-states-adopted-names-usan/united-states-adopted-names-faq)
- FDA proprietary naming guidance: discourage **letter–number** mixes that are hard to pronounce (e.g. “IVS458”). — [FDA naming guidance PDF](https://www.fda.gov/media/88496/download)
- Clinical drug strings often embed **dose and form tokens** (mg, tab, cap); normalization expands abbreviations and strips salts for **ingredient-level** matching. — [PMC3041346](https://pmc.ncbi.nlm.nih.gov/articles/PMC3041346/)
- Generative chemistry benchmarks treat **invalid alphabet / parse failure** as explicit failure modes (validity %). — [MOSES](https://arxiv.org/abs/1811.12823v5)

### Inferences (proposed failure checks)

All rates are **percent of test phrases** after decode (single string per phrase).

| Code | Failure mode | Computable test |
|------|----------------|-----------------|
| **Empty%** | No drug name emitted | length after strip = 0, or only `<EOS>`/padding |
| **IVS%** | Invalid charset for INN-style suggestion | Fails regex `^[a-z]([a-z\-]*[a-z])?$` (allowlist hyphens for biologics from corpus) **or** any ASCII digit present |
| **OOV%** | Not in committed name list | canonical(pred) ∉ keys(train ∪ test name list) when product is **known-name-only** |
| **Dose%** | Dose-like residue | Matches `(?i)(\d+\s*(mg|mcg|g|ml|iu|units?|%)\b)` **or** dose-form tokens `{tablet, capsule, tab, cap, syrup, injection, inj}` after normalization |
| **Form%** | Non-name clinical suffix | Salt/form tail not stripped and ∉ alias table (optional stricter than Dose%) |
| **LenFail%** | Length pathology | `len(pred) < 3` or `len(pred) > L_max` (e.g. 30) or `|len(pred)-median(name)| > τ` |
| **DR%** | Dinosaur-residue | pred ∈ dinosaur finetune list **or** matches dino heuristic (`saurus`, `raptor`, `-don`, etc.) — project-local carryover checkpoint |
| **Copy%** | Train memorization wrong pair | pred drug ∈ train and ∃ train pair same `phrase_id` with different drug (memorized wrong association) |
| **Punct%** | Non-letter garbage | any character outside `[a-z\-]` after lowercasing (stricter than IVS for “non-letter output”) |

**Pass gates (proposed, separate from Hit@1)**

- **Charset pass:** IVS% + Punct% ≤ 1% combined (stricter than MOSES validity because vocabulary is small). — spirit of [MOSES validity](https://arxiv.org/abs/1811.12823v5)
- **Safety-of-UX pass:** Dose% ≤ 0.5% (model must not emit dosing strings)
- **Domain pass:** DR% ≤ 1% after drug-only training

**Disclaimers in metrics doc**

- Passing charset tests does **not** imply INN regulatory compliance. — [WHO Annex](https://www.who.int/gb/ebwha/pdf_files/EB115-REC1/e/Annexes.pdf)
- OOV% = 0 with a closed list is achievable by argmax over list; generative free-decode needs OOV tracking.

### Gaps

- No published threshold for dinosaur residue after domain transfer; **DR%** is project-local (same as sibling prefix-completion notes in this repo).
- INN hyphen rules for biologics need corpus-driven allowlists.

---

## What is a realistic performance bar for a model with tens of thousands of parameters?

### Takeaway

Expectations must be **baseline-relative** and **ambiguity-stratified**. Published work shows tiny transformers can excel on **narrow, low-entropy** tasks (e.g. sub‑1K‑parameter addition at ~99% EM with curriculum) but **14–30M** models on GLUE average ~70–81% unless distilled. **Symptom→drug** is closer to **sparse link prediction** or **short-query entity linking** with **many correct tails**: Hit@1 ceilings are often modest (published link-prediction **Hits@1** ~0.15–0.45 on small graphs; AmazonQAC **Success@10 ~25–37%** under prefix ambiguity). A **tens‑of‑thousands‑of‑parameters** character transformer should be judged against **Majority@train** and **overlap retrieval**, not against MEDI physician review precision (~0.6–0.9 on **KB extraction**).

### Cited Findings

**Tiny model capacity (order-of-magnitude)**

- BERT‑TINY (~14.5M) GLUE average ~**70.2** without distillation, ~**77** distilled. — [TinyBERT](https://arxiv.org/html/1909.10351v5)
- Small-Bench ~**14–24M** single-GPU models reach GLUE AVG ~**81.5** (still 1–2 orders of magnitude larger than “few tens of thousands”). — [Small-Bench arXiv](https://arxiv.org/abs/2109.10847)
- Extreme structured task: **777–1,360 parameters** can reach **~99–100% EM** on 10-digit addition with tight vocabulary and curriculum — shows tiny models need **tiny effective output space**. — [gpt-acc-jax](https://github.com/yhavinga/gpt-acc-jax)

**Retrieval / linking ceilings**

- AmazonQAC: prefix-tree **Success@10 25.3%**; theoretical optimistic bound ~58.9% with perfect popularity. — [EMNLP Industry 2024 AmazonQAC](https://aclanthology.org/2024.emnlp-industry.78.pdf)
- CODEX-S strong KGE models: **Hits@1 ~0.29–0.36**, MRR ~0.40. — [CODEX](https://arxiv.org/pdf/2009.07810v2.pdf)
- DB100k link prediction leaderboard: best **Hits@1 ~0.32**. — [SOTA2 DB100k](https://www.sota2.com/research/sota/link-prediction-on-db100k)

**Association data noise (sets expectations on qrel quality, not model target)**

- Drug–indication precision in public merges ~**76–86%** (SIDER/RxNorm); intersection higher. — [PMC7419351](https://pmc.ncbi.nlm.nih.gov/articles/PMC7419351/)
- MEDI-2 estimated precision **0.60** full, **0.92** high-precision subset. — [MEDI-2](https://pmc.ncbi.nlm.nih.gov/articles/PMC8460636/)

### Inferences (proposed performance bars)

**Parameters band for this product**

- Spreadsheet formula transformer ~**2 layers, d_model 32, vocab < 5k** ⇒ roughly **20k–80k** parameters (project estimate; not literature benchmarked).

**Stratified targets (calibrate on val; starting hypotheses)**

| Bucket | Majority@train | Random Hit@1 | **Proposed beat-the-baseline bar** (Alias-EM / Hit@1) |
|--------|----------------|--------------|-----------------------------------------------------|
| `|R| = 1` | high | low | **≥ Majority + 10 pp** and **≥ 25%** absolute on val |
| `2 ≤ |R| ≤ 5` | medium | 0.2–0.5 | **≥ Majority + 5 pp** |
| `|R| > 5` | high | &lt; 0.2 | **≥ Majority + 3 pp**; report Recall@1 separately |

If **Alias-EM ≤ Majority@train** on aggregate test, treat the neural model as **not justified** vs a frequency lookup table (same logic as trie comparison for prefix completion in sibling eval notes).

**Failure gates (must pass before comparing Hit@1)**

- Empty% + LenFail% ≤ **2%**
- IVS% ≤ **1%**
- Dose% ≤ **0.5%**
- DR% ≤ **1%** when applicable

**What is *not* a realistic bar**

- MEDI physician **0.92** precision — that is **label extraction**, not generative association. — [MEDI-2](https://pmc.ncbi.nlm.nih.gov/articles/PMC8460636/)
- GLUE-scale **70%+** — wrong task and model size regime. — [TinyBERT](https://arxiv.org/html/1909.10351v5)
- Clinical appropriateness or **indication approval** rate — out of scope.

**Optional composite score (proposed, not literature)**

\[
\text{Bench} = 0.6 \cdot \text{Alias-EM} + 0.2 \cdot \text{Recall@1}_{|R|>1} + 0.2 \cdot (1 - \text{FailRate})
\]

where \(\text{FailRate} = \max(\text{Empty\%}, \text{IVS\%}, \text{Dose\%}, \text{DR\%})\) capped at 1.

---

## Proposed computable benchmark summary (project)

**Inputs:** `test_phrases.jsonl` with `phrase_id`, `phrase_text`, `primary_drug_id`, `relevant_drug_ids[]`, alias map; committed `name_list`; model emits one string per phrase.

**Required report table**

1. **Alias-EM / Hit@1** (micro over phrases), **Pair-EM**, **Recall@1** (micro)
2. By ambiguity bucket `|R|`
3. **Majority@train**, **overlap retrieval** Hit@1
4. Failure-mode rates (section above)
5. Split leakage audit counts (should be 0)

**Leaderboard disclaimer (fixed text)**

> Scores measure recovery of **drug names linked to symptom phrases in public association files**. They do **not** measure safe or correct treatment, approved indications for an individual, or dosing.

---

## Source index

| Topic | URL |
|--------|-----|
| Recall@k / Precision@k | https://weaviate.io/blog/retrieval-evaluation-metrics |
| MRR (CS276) | https://web.stanford.edu/class/cs276/handouts/EvaluationNew-handout-1-per.pdf |
| Hit@1 / single-answer | https://qdrant.tech/documentation/search-evaluation/retrieval-relevance/ |
| Success@k vs Recall@k | https://irai.stai-lab.org/s/5/deck |
| TREC-style metrics | https://github.com/dolev31/lasagna/blob/main/src/lasagna/knowledge_evaluation_sdk/docs/metrics.md |
| BioEL relaxed/strict | https://aclanthology.org/2023.emnlp-main.893.pdf |
| BELB eval protocol | https://pmc.ncbi.nlm.nih.gov/articles/PMC10681865/ |
| RxNorm normalized match | https://lhncbc.nlm.nih.gov/RxNav/APIs/api-RxNorm.findRxcuiByString.html |
| RxNormNorm variation | https://pmc.ncbi.nlm.nih.gov/articles/PMC3041346/ |
| SQuAD-style EM + aliases | https://github.com/dolev31/lasagna/blob/main/src/lasagna/knowledge_evaluation_sdk/docs/metrics.md |
| Symptom–indication–drug corpus | https://doi.org/10.1007/s00228-020-02898-w |
| MEDI-2 | https://pmc.ncbi.nlm.nih.gov/articles/PMC8460636/ |
| Train/test leakage | https://doi.org/10.18653/v1/2021.eacl-main.113 |
| NER entity split inflation | https://aclanthology.org/2025.findings-acl.504.pdf |
| KG Hits@1 / filtering | https://arxiv.org/pdf/2009.07810v2.pdf |
| AmazonQAC Success@10 | https://aclanthology.org/2024.emnlp-industry.78.pdf |
| TinyBERT GLUE | https://arxiv.org/html/1909.10351v5 |
| Small-Bench | https://arxiv.org/abs/2109.10847 |
| WHO INN charset | https://www.who.int/gb/ebwha/pdf_files/EB115-REC1/e/Annexes.pdf |
| FDA letter–number names | https://www.fda.gov/media/88496/download |
| MOSES validity | https://arxiv.org/abs/1811.12823v5 |

*Research compiled November 2026.*