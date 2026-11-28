# Evaluation standards for character-level drug-name prefix completion

**Scope:** A tiny character-level transformer (~2 layers, `d_model` 32, context ~16) trained on public drug-name lists only. Task is **orthographic name suggestion from a prefix**, not clinical recommendation, dosing, or synthesis. Benchmark must be **fully computable from a local name list** (no human clinicians).

**Literature vs. this project:** Sections below cite **published** metrics where possible. **Proposed** metrics for this project appear only under **Inferences** and are labeled explicitly.

---

## How do name-generation papers score validity, novelty, uniqueness, and exact reconstruction?

### Takeaway
Molecular **de novo generation** papers (MOSES, GuacaMol) standardize **validity**, **uniqueness**, and **novelty** on free-sampled strings, often with RDKit parsers. **Name translation** papers (STOUT, Orthonym, NISPO) emphasize **exact string match** and/or **round-trip** checks (OPSIN → structure). **Autocomplete** papers emphasize **ExactMatch**, **Success@k**, and **MRR** on prefix–suffix pairs. None of these benchmarks target INN/USAN **prefix completion** directly; definitions must be **adapted** for drug-name strings.

### Cited Findings

**Validity / chemical correctness (free generation)**

- MOSES defines **validity** as the fraction of generated SMILES that RDKit parses; **Unique@k** is distinct valid molecules among the first *k* valid samples; **novelty** is the fraction not in the training set. Low validity implies poor grammar; low uniqueness implies mode collapse; low novelty implies memorization. — [MOSES (Frontiers)](https://www.frontiersin.org/journals/pharmacology/articles/10.3389/fphar.2020.565644/full); [MOSES arXiv](https://arxiv.org/abs/1811.12823v5)
- GuacaMol uses the same trilogy on 10,000 valid samples: **validity** = parseable SMILES ratio; **uniqueness** = distinct canonical SMILES / 10,000; **novelty** = fraction not in ChEMBL training set after sampling unique valid molecules. — [GuacaMol (JCIM / arXiv)](https://arxiv.org/pdf/1811.09621)
- A 2023 case study reports typical RL runs with validity **>98%** and novelty **>70%** on generated compounds (project-specific chemistry, not names). — [Journal of Cheminformatics](https://doi.org/10.1186/s13321-023-00781-1)
- The molecule-benchmarks doc combines **valid ∧ unique ∧ novel** as a strict single fraction. — [Molecule benchmarks metrics](https://molecule-benchmarks.readthedocs.io/en/latest/metrics.html)

**Exact reconstruction / round-trip (conditional name generation)**

- STOUT V2.0 evaluates SMILES→IUPAC primarily by **one-to-one string match** between predicted and reference names; character-level IUPAC tokenization outperforms word-level at large data scale (e.g. ~89.86% string accuracy on a large test slice in their reported experiment). — [Journal of Cheminformatics STOUT V2.0](https://link.springer.com/article/10.1186/s13321-024-00941-x)
- Orthonym’s headline metric is **round-trip exact match**: emitted name → OPSIN → InChIKey must equal input InChIKey; they also report emit rate and wrong-structure counts. — [Orthonym ChemRxiv](https://doi.org/10.26434/chemrxiv.15009769/v1); [Orthonym accuracy docs](https://steinbeck-lab.github.io/Orthonym/accuracy.html)
- NISPO treats success as **OPSIN round-trip** to isomeric canonical SMILES match (deterministic, no human review). — [NISPO arXiv](https://arxiv.org/abs/2607.26113)
- NeurIPS 2023 chemistry LLM benchmark uses **exact match accuracy** for SMILES↔IUPAC↔formula translation on 100 test molecules; reports STOUT baselines ~0.55–0.7 exact match on those tasks. — [NeurIPS 2023 Datasets and Benchmarks](https://proceedings.neurips.cc/paper_files/paper/2023/file/bbb330189ce02be00cf7346167028ab1-Paper-Datasets_and_Benchmarks.pdf)

**Autocomplete-style exact and partial reconstruction**

- Chen et al.–style **ExactMatch@N**: share of the first *N* tokens in the suggestion that exactly match the ground-truth continuation; **ExactMatch@Overall** averages over prefix lengths up to *K*. — cited in [SustainLP character autocomplete (ACL 2023)](https://aclanthology.org/2023.sustainlp-1.22.pdf)
- **PartialMatch**: fraction of characters in the first *N* words of prediction that match ground truth (less strict than exact). — [SustainLP](https://aclanthology.org/2023.sustainlp-1.22.pdf)
- ChaI-TeA uses **saved@k** (typing effort saved, penalizing multiple acceptances) and exact-match simulation for acceptances. — [ChaI-TeA (NAACL 2025)](https://doi.org/10.18653/v1/2025.naacl-short.3)
- AmazonQAC uses **Success@10** (true term in top 10) and **MRR@10**. — [AmazonQAC (EMNLP Industry 2024)](https://aclanthology.org/2024.emnlp-industry.78.pdf)

**Drug-name *regulatory* validity (morphology, not ML metrics)**

- WHO INN principles: distinctive spelling/sound; show pharmacological relationship via **stems** when possible; avoid therapeutic/anatomical suggestions in the name; discourage isolated letters, numbers, and hyphenation. — [WHO INN Annex (EB115)](https://www.who.int/gb/ebwha/pdf_files/EB115-REC1/e/Annexes.pdf); [WHO stem book 2018 PDF](https://www.who.int/docs/default-source/international-nonproprietary-names-%28inn%29/stembook-2018.pdf)
- USAN FAQ: stem suggestions should avoid **w, k, h, ph, j, y** (aligned with INN letter guidance); stems are usually suffixes but the system includes infixes. — [AMA USAN FAQ](https://www.ama-assn.org/about/united-states-adopted-names-usan/united-states-adopted-names-faq)
- FDA proprietary-name guidance: names should be pronounceable; discourage unpronounceable letter–number mixes (e.g. “IVS458”). Established/generic names in the U.S. often trace to **USAN/INN**. — [FDA proprietary naming guidance PDF](https://www.fda.gov/media/88496/download); [21 CFR 299.4](https://www.ecfr.gov/current/title-21/chapter-I/subchapter-C/part-299/subpart-A/section-299.4)

### Inferences

- For **prefix completion of known-style INN strings**, the closest published analog is **ExactMatch / Success@k / MRR@k** (autocomplete), not MOSES-style free sampling.
- **Novelty** and **uniqueness** from de novo chemistry benchmarks apply only if the product also scores **unconstrained generation** (sample empty prompt or single-letter seed). For completion of a fixed held-out name, **novelty collapses** to “not memorizing train strings” (see failure modes).
- **Regulatory validity** for INN-shaped strings can be approximated **automatically** using WHO/USAN letter rules + a **stem-book substring test**, but published ML papers rarely use INN compliance as a generative metric (PLOS ONE analyzed compliance descriptively, not as a model score). — [PLOS ONE INN orthography](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0145431)

### Gaps

- No peer-reviewed benchmark defines **validity** for *generated INN candidates* as a multiclass classifier against WHO stem classes.
- Exact-match numbers from STOUT/IUPAC **do not transfer** to 16-character-context tiny models on single-token drug names (different vocabulary, length, supervision).

---

## What held-out prefix-completion metric is appropriate when many names share a stem?

### Takeaway
Use a **name-level train/validation/test split** (entire strings held out), then enumerate **(prefix, full_name)** pairs from test names. Report **exact full-string match**, **Success@k** and **MRR@k** under beam search, and **stratify by prefix ambiguity** (how many train+test names share the prefix). Stem collisions are expected: WHO groups pharmacologically related drugs with common stems, and thousands of INNs can sit within one stem family. — [WHO learning pharmacology INN PDF](https://www.who.int/docs/default-source/international-nonproprietary-names-%28inn%29/learning-pharmacology-2018.pdf); [PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0145431)

### Cited Findings

- AmazonQAC argues short prefixes are **inherently ambiguous**; Success@10 with only the prefix has a low ceiling (~30.1% for no-context prefixes in their optimistic bound). Prefix-tree retrieval reaches **25.3%** Success@10 vs **58.9%** theoretical ceiling when test pairs were seen in training. — [AmazonQAC](https://aclanthology.org/2024.emnlp-industry.78.pdf)
- ChaI-TeA builds supervision from **all prefixes** of each user turn with the suffix as ground truth—same protocol fits drug names. — [ChaI-TeA](https://doi.org/10.18653/v1/2025.naacl-short.3)
- PLOS ONE: INN pairs sharing stems often have **Levenshtein distance &lt;5**; stem system is not perfectly consistent (~40% of single-word INNs may lack preferred stem in Stembook sample extrapolation). — [PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0145431)
- SustainLP: **perplexity and ExactMatch are only weakly correlated**; autocomplete quality should not be judged by perplexity alone. — [SustainLP](https://aclanthology.org/2023.sustainlp-1.22.pdf)

### Inferences (proposed protocol for this project)

**Split**

- Hold out **20% of unique normalized names** (test); optional 10% val; **no name appears in more than one split**.
- Normalize: lowercase, strip salts in a fixed rule (e.g. drop trailing ` sodium`/` hydrochloride` if using RxNorm-style variants), Unicode NFKC.

**Instances**

- For each test name `w` of length `L`, create one or more prefixes: e.g. `p = w[:⌊L/2⌋]` and/or `p = w[:k]` for fixed `k ∈ {2,3,4,5}` capped by `L-1`.
- Condition: model receives `p` (and optional fixed BOS) and generates until EOS or max length `L_max` (e.g. 30).

**Primary metrics (computable)**

| Metric | Definition |
|--------|------------|
| **EM** | `1` iff predicted string (canonical form) equals `w` |
| **Success@k** | `1` iff `w` appears in top-*k* beam completions |
| **MRR@k** | reciprocal rank of `w` in beam, else 0 |
| **Suffix accuracy** | match fraction on positions `\|p\|..L-1` only (diagnostic for stem-shared prefixes) |
| **Ambiguity bucket** | `A(p) = \|{n in train ∪ test : n.startswith(p)}\|`; report EM/Success@k per bucket `{1, 2-5, 6-20, 20+}` |

**Stem-heavy prefix handling**

- Do **not** penalize a model for predicting a *different* valid drug name that shares prefix `p` unless the product goal is **identification** of one gold name. For **suggestion UX**, also report **Train-Consistent@k**: prediction ∈ train names and `startswith(p)` (is it a real name from the corpus?).
- For **strict benchmark bar**, use gold `w` from test only (forces generalization to unseen full string, not merely plausible stem family).

**Secondary LM metrics (published but secondary here)**

- **Bits per character** / perplexity on test name tokens—report for training comparison only; weak alignment to EM per SustainLP.

### Gaps

- No standard **drug-name** ambiguity buckets; AmazonQAC’s popularity upper bound needs **prescription frequency**, which a plain INN list lacks unless merged with external utilization data.
- WHO stem position rules (prefix/infix/suffix/freefix) are **not** a deterministic parser; automatic stem compliance will be partial. — [PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0145431)

---

## What failure modes matter (dinosaur residue, charset, memorization, empty output, length)?

### Takeaway
Treat failure modes as **separate pass/fail rates** on the same eval split. **Dinosaur residue** is project-specific (prior demo trained on dinosaur genera). Published autocomplete and generative chemistry work highlights **invalid tokens**, **mode collapse**, **memorization**, and **decode pathology**, which map cleanly onto this task.

### Cited Findings

- MOSES: invalid SMILES and duplicate canonical SMILES are explicit failure modes (HMM baseline validity ~7.6%). — [MOSES arXiv](https://arxiv.org/abs/1811.12823v5)
- GuacaMol **uniqueness** penalizes repeated identical outputs in a sample batch. — [GuacaMol](https://arxiv.org/pdf/1811.09621)
- FDA: letter–number proprietary-style strings increase misinterpretation risk. — [FDA naming guidance](https://www.fda.gov/media/88496/download)
- WHO: avoid isolated letters/numbers and hyphenated constructions in INN. — [WHO Annex](https://www.who.int/gb/ebwha/pdf_files/EB115-REC1/e/Annexes.pdf)
- Chat-Ghosting (QAC): **trie** dominates on **seen** queries; generative models trade shorter completions vs prefix precision (~43% P-Prec on unseen for QB). — [Chat-Ghosting (EACL 2026)](https://aclanthology.org/2026.eacl-long.209.pdf)

### Inferences (proposed failure-mode checks)

All computed on test-prefix eval runs (and optional **free-gen** sample of 10k strings from `<BOS>` or single random letter):

| Failure mode | Computable test |
|--------------|----------------|
| **Dinosaur residue** | Output ∈ dinosaur training list **or** matches regex/heuristic from dino corpus (e.g. `saurus`, `raptor`, `*-don`) with rate **DR%**; also **cross-entropy advantage**: model assigns higher likelihood to random dino name than to random drug name given same prefix length |
| **Non-letter / invalid charset** | Fail if not `^[a-z]([a-z\-]*[a-z])?$` (tune for allowed INN hyphen edge cases) or contains digits — **IVS%** |
| **Training copy (leakage)** | **Mem%** = fraction of completions ∈ train set when eval target `w` ∉ train; for gold completion task, flag if model returns train name ≠ `w` but shares prefix (**distractor rate**) |
| **Empty output** | EOS before emitting `\|p\|` continuation or zero new characters — **Empty%** |
| **Length instability** | `\|len(pred)-len(w)\| > τ` (e.g. τ=3) or pred length hits `L_max` without EOS — **LenFail%** |
| **Not a list word** | **OOV%** = completion ∉ full local corpus (train∪test) when product requires suggest-known-only |

**Memorization / “novelty” analog**

- For free generation: **NovelString%** = generated string ∉ train (GuacaMol-style). For prefix completion with gold `w`∈test: novelty is meaningless; use **ExactMemorization** = predicted `w` that appeared in training with a different split assignment (should be impossible if splits are clean—sanity check).

### Gaps

- No published threshold for “acceptable” dinosaur residue when fine-tuning from a non-drug checkpoint; this is **project-local**.
- INN hyphen rules for biologics (`-` in some names) may require corpus-driven allowlists.

---

## What minimum bar is realistic for a tiny character model versus a retrieval baseline (trie / prefix dictionary)?

### Takeaway
A **train-only prefix trie** (frequency-ranked completions) is a **strong, cheap baseline** for prefixes that appear in training names; it **cannot** emit held-out test names unless they share an identical prefix with a memorized training string. A **2-layer d32** transformer should be judged primarily on **held-out exact match and Success@k**, not on beating trie on **seen** prefixes. Published autocomplete numbers on broad domains are **low** (~10% ExactMatch@Overall for 10M-param character models on WikiText-103); drug names are **lower-entropy** but **stem ambiguity** still caps Success@k.

### Cited Findings

- SustainLP Table 2 (WikiText-103, **10M** parameters): baseline character model **ExactMatch@Overall ~10.71%**, PartialMatch ~15.37%; human reference ~88% naturalness. Same table: word baseline **~8.51%** EM. — [SustainLP](https://aclanthology.org/2023.sustainlp-1.22.pdf)
- AmazonQAC: **Prefix tree Success@10 25.3%**; finetuned Mistral-7B **37.0%** with context; theoretical upper bound **69.8%**. — [AmazonQAC](https://aclanthology.org/2024.emnlp-industry.78.pdf)
- Chat-Ghosting: trie best on **seen**; QB n-gram ~**43** P-Prec (partial prefix chars correct) on **unseen** with short completions (~4–5 chars). — [EACL 2026](https://aclanthology.org/2026.eacl-long.209.pdf)
- MOSES CharRNN: **validity ~97.5%** on SMILES with far more capacity than a 2-layer d32 model—sets an **upper mood** for “valid alphabet” only, not exact reconstruction. — [MOSES arXiv](https://arxiv.org/abs/1811.12823v5)

### Inferences (proposed minimum bars)

**Baselines to implement locally**

1. **Trie@freq (train-only):** all train names with prefix `p`, rank by count in train (tie-break alphabetical). Prediction = top-1.
2. **Trie@Success@k:** same candidate set; Success@k against gold `w`.
3. **Longest-common-completion:** for ambiguous `p`, complete with longest shared suffix among candidates (diagnostic, not normative).

**Realistic expectations (order-of-magnitude, not literature facts)**

- On **ambiguous buckets** (`A(p) > 5`): EM and Success@1 may be **near 0** even for a good model; Success@10 may be **>0** if beam covers stem family.
- Tiny LM should **beat trie on EM** primarily when `w` is **held-out** but morphotactics are learnable (model completes correct suffix never seen as a whole string with that prefix).
- **Passing bar (suggested starting point, calibrate on val):**
  - **Charset-valid rate ≥ 99%** (stricter than MOSES validity because alphabet is trivial)
  - **DR% ≤ 1%** after drug-only training (project-specific)
  - **Empty% + LenFail% ≤ 2%** combined
  - **Success@10 ≥ Trie@Success@10 + 5 pp** on held-out test prefixes, **or** **suffix accuracy ≥ trie + 10 pp** when `A(p) > 1`
  - If **Success@10 ≤ trie** on aggregate, treat generative model as **not justified** vs dictionary UX for that corpus

**Capacity note:** Context ~16 characters fits many INN stems but not long monoclonal names; either **cap eval to names with L ≤ 16** or report a separate **long-name** bucket where the benchmark expects failure.

### Gaps

- No published result for **2-layer d32** transformers on drug names; all numeric bars above are **proposed**, extrapolated from autocomplete and QAC papers.

---

## Which public drug-name benchmarks exist, and do they apply to name completion rather than clinical recommendation?

### Takeaway
Public **NLP drug benchmarks** are almost entirely **named-entity recognition** and **drug–drug interaction extraction** from text—not generative name completion. **Corpora** (WHO INN lists, RxNorm, DrugBank text, USAN stems) support building a **local benchmark**; they are not turnkey generative leaderboards.

### Cited Findings

**Biomedical NLP benchmarks (recognition / extraction, not completion)**

- **DDIExtraction 2013:** DrugBank + MedLine texts; Task 9.1 = recognize/classify drug mentions (`drug`, `brand`, `group`, `drug_n`); best reported F1 ~71.5% / 65.1% (subtasks). — [SemEval-2013 overview PDF](https://aclanthology.org/S13-2056.pdf); [DDI corpus description](https://groups.google.com/g/semeval3/c/HjJL_O3vgSY)
- Survey of **DNR datasets** (ADE, PK, DDI, CHEMDNER, i2b2, etc.): all are **mention annotation** tasks with precision/recall/F1. — [Drug Name Recognition survey](https://www.mdpi.com/2078-2489/6/4/790)
- **CHEMDNER:** chemical entity recognition in abstracts—not INN completion. (Listed in same survey table.)

**Public name lists (corpus sources, not ML benchmarks)**

- **WHO INN Recommended Lists** (e.g. List 96): international generic names; WHO notes ~**12,100** substances named over the programme. — [WHO INN lists](https://www.who.int/teams/health-product-and-policy-standards/inn/inn-lists); [Fimea cumulative PDF through RL 95](https://fimea.fi/en/supervision/legislation/european_pharmacopoeia/international-nonproprietary-names-for-pharmaceutical-substances-inn-)
- **RxNorm Prescribable Content:** monthly **RXNCONSO** etc.; subset approximate to U.S. prescribable products; **no license** for prescribable subset; API includes **getDisplayTerms** for UI autocomplete strings—not a generative benchmark. — [RxNorm prescribable docs](https://www.nlm.nih.gov/research/umls/rxnorm/docs/prescribe.html); [Prescribable API](https://lhncbc.nlm.nih.gov/RxNav/APIs/PrescribableAPIs.html)
- **USAN approved stems** (XLSX/PDF) for stem validation rules. — [AMA USAN stems](https://www.ama-assn.org/about/united-states-adopted-names-usan/united-states-adopted-names-approved-stems)

**Chemistry name ML (related but not drug-brand/generic completion)**

- STOUT / ChemEval **name translation** benchmarks use PubChem-derived molecules, not INN inventory completion. — [STOUT V2.0](https://link.springer.com/article/10.1186/s13321-024-00941-x); [ChemEval arXiv](https://arxiv.org/abs/2409.13989)

### Inferences

- **None** of the standard drug NLP shared tasks evaluate **character-level generative completion** of generic names from prefixes.
- A **local benchmark** should cite corpus provenance (e.g. WHO INN English column + optional RxNorm `IN`/`PIN` strings) and explicitly state it measures **spelling/lexical suggestion**, not indication or safety.
- RxNorm **display terms** can seed a **retrieval upper bound** (dictionary autocomplete), analogous to AmazonQAC prefix trees. — [Prescribable API](https://lhncbc.nlm.nih.gov/RxNav/APIs/PrescribableAPIs.html)

### Gaps

- WHO **INNHub** is restricted/authenticated for some uses; bulk INN list PDFs are easier for offline research. — [INN Global Data Hub](https://extranet.who.int/tools/inn_global_data_hub/)
- DrugBank **full text** licensing limits redistribution as a generative training benchmark; DDI corpus excerpts are annotation-focused.

---

## Proposed strict benchmark summary (project-specific)

**Single leaderboard score (optional composite, not from literature):**

\[
\text{Score} = 0.5 \cdot \text{Success@10} + 0.3 \cdot \text{SuffixAcc} + 0.2 \cdot \text{ValidINNShape}
\]

minus penalties: **−0.5·DR% − 0.3·IVS% − 0.2·Empty%** (cap each penalty term at 1.0).

**ValidINNShape (computable):** lowercase; matches allowed charset; length within [4, 24] calibrated from corpus quantiles; optional soft point if any **WHO/USAN stem** from stem book appears as suffix substring.

**Required reporting table:** EM, Success@{1,5,10}, MRR@10, suffix accuracy, metrics by ambiguity bucket, trie baseline deltas, all failure-mode rates, train vs free-gen novelty (if applicable).

**Explicit non-goals:** treatment recommendation, dosing, synthesis routes, indication prediction, or human POCA/LASA review (FDA POCA is for **proprietary** name pairs in regulatory workflow, not tiny LM eval). — [FDA naming guidance](https://www.fda.gov/media/88496/download)

---

## Source index (quick)

| Topic | URL |
|-------|-----|
| MOSES metrics | https://www.frontiersin.org/journals/pharmacology/articles/10.3389/fphar.2020.565644/full |
| GuacaMol | https://arxiv.org/pdf/1811.09621 |
| STOUT V2.0 | https://link.springer.com/article/10.1186/s13321-024-00941-x |
| Orthonym | https://steinbeck-lab.github.io/Orthonym/accuracy.html |
| SustainLP / ExactMatch | https://aclanthology.org/2023.sustainlp-1.22.pdf |
| AmazonQAC | https://aclanthology.org/2024.emnlp-industry.78.pdf |
| ChaI-TeA | https://doi.org/10.18653/v1/2025.naacl-short.3 |
| WHO INN principles | https://www.who.int/gb/ebwha/pdf_files/EB115-REC1/e/Annexes.pdf |
| INN stem book | https://www.who.int/docs/default-source/international-nonproprietary-names-%28inn%29/stembook-2018.pdf |
| PLOS INN analysis | https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0145431 |
| DDIExtraction 2013 | https://aclanthology.org/S13-2056.pdf |
| RxNorm prescribable | https://www.nlm.nih.gov/research/umls/rxnorm/docs/prescribe.html |
| FDA naming guidance | https://www.fda.gov/media/88496/download |

*Research compiled November 2026.*