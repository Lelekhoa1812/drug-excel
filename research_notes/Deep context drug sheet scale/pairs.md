# Enriching public keyword-to-name pairs

**Context (project baseline):** `data/pairs.tsv` holds **5,111** `(phrase, generic_name, count)` rows from **265,130** openFDA drug-label JSON records (export **2026-11-27**), mined only from **`indications_and_usage`**, **`purpose`**, and **`openfda.generic_name`** / **`openfda.substance_name`** with keyword extraction in `src/symptoms.py`. Label sentences are not stored. See `data/SOURCES.md` and `data/symptom_manifest.json`.

**Product constraints (unchanged):** no diagnosis, dose, regimen, or synthesis; no narrative SPL/label prose in the repo; no controlled-substance names as generation targets (`EXCLUDED` in `src/symptoms.py`).

---

## What other openFDA drug-label fields are CC0, and which are short keyword fields rather than narrative prose?

### Takeaway
All fields returned in openFDA drug-label bulk JSON are distributed under **CC0 1.0** on the platform side, but manufacturer narrative may still be third-party copyrighted; the repo should keep storing **derived keywords + names + counts**, not section text. Beyond **`purpose`** and **`indications_and_usage`**, there is no large set of consistently **short, indication-facing** sections; the only plausible CC0 add-ons are **OTC Drug Facts** consult/stop fields (**`ask_doctor`**, **`ask_doctor_or_pharmacist`**, **`stop_use`**), which are **noisier and often contraindication- or side-effect-oriented**, not pure “treats symptom X” signal.

### Cited Findings
- openFDA dedicates platform content to **CC0 1.0 Universal**; copies of copyrightable works submitted by private entities may not be public domain and may be marked accordingly — [openFDA license](https://open.fda.gov/license/); [openFDA Terms of Service](https://open.fda.gov/terms/).
- Drug-label bulk records expose dozens of SPL-mapped string fields (e.g. `indications_and_usage`, `purpose`, `ask_doctor`, `do_not_use`, `when_using`, `dosage_and_administration`, `warnings`, harmonized `openfda` object) — [Drug Label API overview](https://open.fda.gov/apis/drug/label/); [openFDA drug-label JSON schema summary](https://apis.io/schemas/open-fda/drug-label/).
- SPL field semantics (OTC): **`purpose`** = product purpose; **`ask_doctor`** = consult doctor for existing conditions/symptoms; **`do_not_use`** = contraindications; **`stop_use`** = discontinue and consult; **`when_using`** = side effects and activities/substances to avoid while using — [openFDA SPL field glossary (researchtrials.org PDF)](https://www.researchtrials.org/wp-content/uploads/2020/01/fields.pdf).
- In a 100-record API sample (2026-11-29), **`purpose`** appeared on 56/100 labels and **`ask_doctor`** on 16/100; most other clinical sections (`clinical_pharmacology`, `warnings`, `dosage_and_administration`, etc.) are present chiefly on Rx labels and are **long narrative**, not keyword lists.

### CC0 fields — classification for *keyword–generic_name* enrichment

| Field (or `openfda.*`) | CC0 distribution? | Short / keyword-like? | Adds symptom–name pairs? | Notes |
| --- | --- | --- | --- | --- |
| **`purpose`** | Yes (platform) | Often yes (OTC “Use: …”) | **Yes** (in use) | Best OTC indication-facing field after Rx `indications_and_usage`. |
| **`indications_and_usage`** | Yes | Mixed (Rx essays → keyword mine) | **Yes** (in use) | Primary Rx pool; must stay keyword-only on disk. |
| **`ask_doctor`** | Yes | Sometimes bullet-like | **Marginal** | Lists preexisting conditions/symptoms, but framed as “consult before use,” not approved use. |
| **`ask_doctor_or_pharmacist`** | Yes | Short | **Mostly no** | Drug/food interactions and use questions, not symptom→drug supervision. |
| **`stop_use`** | Yes | Short | **Risky** | “If symptoms persist/worsen” and toxicity signs; discontinuation, not indication. |
| **`do_not_use`** | Yes | Short | **Wrong polarity** | Contraindications (“do not use if…”). |
| **`when_using`** | Yes | Short | **Wrong signal** | Avoidance while using (eyes, alcohol, driving), not treatable symptoms. |
| **`contraindications`** (Rx) | Yes | Usually **long prose** | **Wrong polarity** | Conditions to avoid drug, not treatment associations. |
| **`active_ingredient`**, **`inactive_ingredient`** | Yes | Short | **Names only** | Ingredient strings, not symptom vocabulary. |
| **`spl_product_data_elements`** | Yes | Structured blob | **Names / strengths** | Product composition tokens; dose-like; exclude from symptom mining. |
| **`package_label_principal_display_panel`** | Yes | Short | **Names only** | Branding on carton. |
| **`dosage_and_administration`**, **`warnings`**, **`boxed_warning`**, **`overdosage`**, **`clinical_*`**, **`adverse_reactions`**, etc. | Yes | **Narrative** | **Out of scope** | Dose, safety, pharmacology; violates project field policy. |
| **`openfda.generic_name`**, **`substance_name`**, **`brand_name`**, routes, pharm classes | Yes | Short tokens | **Names / metadata only** | Enrich `drugs.txt`, not `pairs.tsv` keyword side. |

### Inferences
- **Recommended CC0 label fields to add** (same `scan_text` pipeline, no sentence storage): optionally **`ask_doctor`** as a **secondary OTC shard**, with stricter denylist (consult/stop boilerplate) and separate provenance tag; do **not** treat **`do_not_use`**, **`stop_use`**, or **`when_using`** as indication signal without inverted-polarity logic that the product does not need.
- **Do not add** dosage, warning, or pharmacology fields for pair mining; they increase dose/regimen leakage risk and are not “short keyword” fields in practice.
- Harmonized **`openfda`** blocks should continue to feed the **name** side only.

### Gaps
- No field-level prevalence table on the full **265,130**-record bulk export (only API samples). A streaming pass over bulk JSON could count non-empty `ask_doctor` / `purpose` rows before enabling new fields.

---

## DailyMed SPL, RxNorm prescribable, Orange Book, and NDC — keywords vs names only?

### Takeaway
**None** of these four sources add large volumes of **lay symptom keywords → generic name** pairs in a licence-clean way comparable to openFDA label mining, except by **re-parsing the same SPL indication sections** DailyMed already mirrors. **RxNorm Current Prescribable Content** is **public domain and licence-free** but its `RXNREL` file holds **drug–drug structural relationships**, not `may_be_treated_by` condition edges. **openFDA NDC** and **Orange Book** (and FDA flat files already in `data/SOURCES.md`) add **product and ingredient names**, not indication text.

### Cited Findings
- **DailyMed** hosts manufacturer-submitted SPL; NLM **does not review** SPL for copyright or rights status — users must determine copyright — [DailyMed About](https://dailymed.nlm.nih.gov/dailymed/about-dailymed.cfm); [NLM web policies](https://www.nlm.nih.gov/web_policies.html).
- NLM FTP/RxNorm downloads require attribution (“Courtesy of the U.S. National Library of Medicine”); they are **not CC0**, though U.S. government work applies to much NLM packaging — [NLM download Terms and Conditions](https://www.nlm.nih.gov/databases/download/terms_and_conditions.html).
- **RxNorm Current Prescribable Content** is a subset with **no licensing restrictions**; files are **`RXNCONSO`**, **`RXNSAT`**, **`RXNREL`** only — [RxNorm prescribable documentation](https://www.nlm.nih.gov/research/umls/rxnorm/docs/prescribe.html).
- UMLS **`may_be_treated_by`** / **`may_treat`** are **Metathesaurus RELA** labels for drug–disease assertions; RxNorm **`RXNREL`** in the technical spec follows Metathesaurus relationship format — [UMLS abbreviations (RELA)](https://www.nlm.nih.gov/research/umls/knowledge_sources/metathesaurus/release/abbreviations.html); [RxNorm technical documentation §12.7 RXNREL](https://www.nlm.nih.gov/research/umls/rxnorm/docs/techdoc.html).
- Prior project research on **`RxNorm_full_prescribe_current.zip`** (release **11022026**) found **zero** `may_be_treated_by` rows in prescribe `RXNREL.RRF`; those RELAs live in **full RxNorm / UMLS**, which requires a **UTS/UMLS licence** — see `research_notes/Scaled drug search design/sources.md` in-repo; [UMLS access](https://www.nlm.nih.gov/databases/umls.html).
- **openFDA Orange Book** bulk (CC0): approval, patent, ingredient, trade name fields — no indication narrative — [openFDA Orange Book](https://open.fda.gov/apis/drug/drugsfda/) (compare Orange Book download in [openFDA download manifest](https://api.fda.gov/download.json)).
- **openFDA NDC** directory (CC0): product and labeler fields with harmonized `openfda.generic_name` — product catalog, not indications — [openFDA NDC](https://open.fda.gov/apis/drug/ndc/).

### Per-source summary

| Source | Symptom/condition keyword ↔ generic name? | Names only? | Licence posture for public GitHub pair shards |
| --- | --- | --- | --- |
| **DailyMed SPL XML** | Only if parsing LOINC sections **34067-9** (indications) / OTC purpose (**55105-1** / Drug Facts **purpose**) — **same text** as openFDA labels | `genericMedicine/name`, product codes | **Not CC0**; SPL prose **high copyright risk** if committed; keyword pairs with `set_id` + extraction date are safer than paragraphs — [DailyMed About](https://dailymed.nlm.nih.gov/dailymed/about-dailymed.cfm). |
| **RxNorm prescribe** | **No** in prescribable `RXNREL` (no `may_be_treated_by`) | **Yes** — `RXNCONSO.STR` for IN/PIN/BN; `tradename_of`, `has_dose_form`, etc. | **Public domain / no licence** for prescribable subset — [prescribe docs](https://www.nlm.nih.gov/research/umls/rxnorm/docs/prescribe.html). |
| **Full RxNorm / UMLS** | **Possible** via `may_be_treated_by` → disease CUIs/STR, mapped to IN names | Also names | **UMLS licence**; Section 12 source-specific restrictions; not a CC0 dump — [UMLS licensing](https://www.nlm.nih.gov/databases/umls.html). |
| **openFDA / FDA Orange Book** | **No** indication text | Ingredient, trade name, TE code | CC0 (openFDA) / U.S. gov work (FDA flat file) — already used for `drugs.txt`. |
| **openFDA / FDA NDC** | **No** | `generic_name`, brand, substance | CC0 / U.S. gov work — already used for names. |

### Inferences
- For **pair** enrichment without new licences, stay on **openFDA label bulk** (and optional DailyMed only as an alternate SPL parser with identical extraction rules—not a new signal type).
- Use **RxNorm prescribe**, **NDC**, and **Orange Book** to grow **`drugs.txt`**, not `pairs.tsv`.
- Do **not** rely on prior design-doc suggestions of **MEDI/SIDER/ChEMBL** shards unless licence policy changes (next section).

### Gaps
- Full RxNorm `may_be_treated_by` row counts were not re-measured in this pass (no `RXNREL.RRF` in workspace); prescribable zero-row claim is taken from November 2026 project notes.

---

## Licences and share-alike: SIDER, ChEMBL, DrugBank, MEDI (2026)

### Takeaway
**Do not recommend** committing derived **pair shards** from **ChEMBL**, **SIDER**, **DrugBank**, or **MEDI** into a **public GitHub repo** that intends **CC0 / public-domain data without share-alike obligations**: all four impose **ShareAlike and/or NonCommercial and/or contractual redistribution limits** incompatible with “publish pairs like openFDA keyword counts with no SA contagion.”

### Cited Findings

| Resource | Licence (primary source, 2026) | Share-alike? | NC / contract blockers | Compatible with public CC0-style pair repo? |
| --- | --- | --- | --- | --- |
| **ChEMBL** | **CC BY-SA 3.0 Unported** on database releases — [ChEMBL licensing](https://chembl.github.io/chembl-licensing/); [ChEMBL FTP LICENSE](http://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBLdb/latest/LICENSE) | **Yes (SA 3.0)** | Attribution + preserve ChEMBL IDs | **No** — adapted pair files would need **same SA licence** unless they qualify as non-adaptation (legally uncertain for merged qrels). |
| **SIDER** (indication / label MedDRA TSVs) | Download page: MedDRA-mapped files **CC BY-SA 4.0** — [SIDER download](http://sideeffects.embl.de/download/); SIDER4 repository states data files **CC BY-NC-SA 4.0** — [SIDER4 LICENSE.md](https://github.com/dhimmel/SIDER4/blob/master/LICENSE.md) | **Yes** | **NonCommercial** on SIDER4 redistribution path; **MedDRA** terms apply to MedDRA strings — [SIDER download](http://sideeffects.embl.de/download/) | **No** (NC + SA). |
| **DrugBank** | Free **Academic** access under **Terms of Use**; significant download/redistribution and **derivative database** restrictions; commercial use requires paid licence — [DrugBank Terms of Use](https://trust.drugbank.com/drugbank-trust-center/terms-of-use) (updated **2025-09-17**); [Citing DrugBank](https://dev.drugbank.com/guides/drugbank/citing) | n/a (proprietary licence) | Forbids building/redistributing competing drug-indication databases without order; **not CC0** | **No**. |
| **MEDI / MEDI-2** | **CC BY-NC-SA 3.0** — [VUMC MEDI page](https://www.vumc.org/cpm/medi) (footer licence link to Creative Commons) | **Yes** | **NonCommercial** | **No**. |

### Inferences
- Prior architecture notes that stacked **MEDI, SIDER, ChEMBL** pair corpora (`reports/Scaled drug search design.md`) conflict with a **CC0-first, no-SA** data policy unless those shards are **not redistributed** (train offline only) or the repo **adopts SA/NC licences** for those artifacts—outside current `data/SOURCES.md` model.
- **Licence evidence for MEDI/ChEMBL/SIDER has not changed** toward CC0 since prior rejection; no reason to reintroduce them without legal review.

### Gaps
- Whether **keyword-only `(phrase, name, count)` tuples** count as an “Adaptation” under CC BY-SA for ChEMBL/SIDER was not resolved by counsel; conservative stance: treat merged pair files as adaptations.

---

## Is FAERS a valid signal for “which name is listed with these words”?

### Takeaway
**Weak / secondary only.** FAERS is **CC0** via openFDA, and `patient.drug[].drugindication` can co-occur with harmonized `openfda.generic_name`, but FDA documents that **drug–reaction (and by extension drug–indication text) links are not validated**, reports are **voluntary and biased**, and indications are **reporter-entered usage context**, not the same as **label keyword co-occurrence** mined from SPL indication sections.

### Cited Findings
- openFDA **drug event** data is under the same **CC0** dedication unless marked otherwise — [openFDA license](https://open.fda.gov/license/).
- FAERS structure: a report may list **multiple drugs and multiple reactions with no validated pairing** between a given drug and a given reaction — [openFDA drug event overview](https://open.fda.gov/apis/drug/event/).
- FDA states adverse event reports **do not undergo extensive validation**; a **causal relationship cannot be established** between product and listed terms; data **should not be the sole source** for clinical decisions — [openFDA drug event overview](https://open.fda.gov/apis/drug/event/) (Responsible use / Disclaimer).
- Indications in reports describe **why the patient was using the product**, including **“product used for unknown indication”** placeholders in bulk data (noted in prior in-repo source research).

### Inferences
- FAERS can **supplement recall** for colloquial/indication strings **if** heavily filtered (unknown indication, dose-like tokens, non-harmonized `medicinalproduct` only) and stored as a **separate provenance shard**, not mixed with label-mined pairs at equal weight.
- For the user’s question (“listed with these words” in the **label-association** sense), **openFDA drug labels remain the primary signal**; FAERS answers a **different question** (what reporters typed as indication), with **lower precision** and **different semantics**.

### Gaps
- No November 2026 precision estimate recomputed on FAERS `drugindication` ∩ project lexicon.

---

## How can multi-word lexicon phrases become longer training prompts without storing a label sentence?

### Takeaway
The repo already does this with **template sentences defined in source code** (`src/pairs.py`, `src/symptoms.py`): training never writes FDA text; it **composes** lexicon/`BIGRAMS` units into short user-like strings and caps length to the sheet block size.

### Cited Findings
- Pair mining can emit multi-token phrases without returning source text: known **`BIGRAMS`**, lexicon unigrams, optional DF-filtered discovery tokens, and concatenation of up to **three lexicon hits** per label document — `src/symptoms.py` (`scan_text`, `_phrases`).
- Training prompt expansion uses fixed templates, not label copies:
  - Unigram: `headache` → `i have a headache` (+ optional `PARAPHRASE` entries).
  - Known bigram: `sore throat` → `sore throat`, `i have a sore throat`, paraphrases.
  - Two lexicon words not in `BIGRAMS`: `fever and pain` style joins.
  - Three+ lexicon tokens: `and`-joined phrase — `forms_for()` in `src/pairs.py`.
- `sequence()` in `src/pairs.py` tokenizes the **chosen template** with `vocab.clean_prompt(text, cap)` so long prompts are **truncated consistently** with the spreadsheet symptom runway (`symptom_cap` / `NAME_ROOM`).

### Inferences
- To scale **complex search** without prose storage: (1) widen **pair** mining (more CC0 fields / counts), (2) widen **template variety** in `PARAPHRASE` / `BIGRAMS` for phrases already in `pairs.tsv`, (3) optionally add **synthetic combiners** (e.g. bigram + unigram templates like `i have {bigram} and {unigram}`) that never import label sentences.
- **Do not** store composed sentences in `data/`; keep them as **deterministic functions of `(phrase)`** at train/export time.

### Gaps
- None for mechanism; product decision is how many templates per phrase before overfitting colloquial wrappers.

---

## Recommended CC0 / public-domain enrichment summary

### Add keyword–name signal (same extraction contract)
- **`openfda` drug label:** continue **`indications_and_usage`**, **`purpose`**; optional **`ask_doctor`** OTC shard only.
- **Do not add** narrative Rx sections, FAERS as primary supervision, or share-alike corpora (ChEMBL/SIDER/MEDI).

### Add names only (already partly in pipeline)
- **`openfda` NDC, Orange Book, drugsfda**; **RxNorm prescribe `RXNCONSO`**; **EMA medicines list** (acknowledgement, not CC0).

### Keep out (licence or wrong signal)
| Source | Reason |
| --- | --- |
| **ChEMBL** `drug_indication` | **CC BY-SA 3.0** — [licensing](https://chembl.github.io/chembl-licensing/) |
| **SIDER** indication TSVs | **CC BY-SA 4.0 / CC BY-NC-SA 4.0** + MedDRA — [download](http://sideeffects.embl.de/download/) |
| **MEDI / MEDI-C** | **CC BY-NC-SA 3.0** — [VUMC MEDI](https://www.vumc.org/cpm/medi) |
| **DrugBank** | Contractual; no free redistribution of derivative DBs — [Terms](https://trust.drugbank.com/drugbank-trust-center/terms-of-use) |
| **Full RxNorm UMLS** disease edges | Licence + not in prescribe subset — [UMLS](https://www.nlm.nih.gov/databases/umls.html); [prescribe](https://www.nlm.nih.gov/research/umls/rxnorm/docs/prescribe.html) |
| **DailyMed SPL prose in git** | Copyright uncertainty — [DailyMed About](https://dailymed.nlm.nih.gov/dailymed/about-dailymed.cfm) |
| **Label `do_not_use` / `contraindications` / `when_using` / `stop_use`** | Contraindication, discontinuation, or avoidance signal |
| **FAERS (unfiltered) as primary qrels** | Unvalidated, voluntary, different semantics — [FAERS overview](https://open.fda.gov/apis/drug/event/) |

### Attribution strings (when publishing)
- openFDA: [requested citation](https://open.fda.gov/terms/)
- NLM RxNorm prescribe: [NLM FTP terms](https://www.nlm.nih.gov/databases/download/terms_and_conditions.html)