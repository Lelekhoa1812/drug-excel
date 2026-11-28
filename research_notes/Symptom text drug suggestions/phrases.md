# Symptom phrases in public drug indication text

Research target: language in FDA Structured Product Labeling (SPL) as exposed through [openFDA Drug Label API](https://open.fda.gov/apis/drug/label/), for training a short-context (~21 character positions) character model on symptom-like phrases. Corpus term **frequencies are not reported** here; no openFDA bulk SPL download was parsed in this pass.

**Primary public fields**

| Field | Role | Source |
| --- | --- | --- |
| `indications_and_usage` | Array of strings: approved uses, symptom relief, disease treatment; may include limitations | [openFDA drug label API](https://open.fda.gov/apis/drug/label/); SPL section LOINC [34067-9](https://loinc.org/34067-9) (Rx **INDICATIONS AND USAGE**) |
| `purpose` | OTC Drug Facts **Purpose** (drug class, not symptom list) | openFDA; LOINC [55105-1](https://loinc.org/55105-1) |
| `dosage_and_administration` | Dosing — separate field, not indication text | openFDA field reference (via [Microsoft openFDA connector field table](https://learn.microsoft.com/en-us/connectors/openfdadrugip/)) |

OTC symptom-style lists usually appear under **Uses** text, which openFDA maps into `indications_and_usage` (often prefixed with `Uses`), not into `purpose`. Prescription labels use formal **INDICATIONS AND USAGE** prose in the same JSON field.

---

## What symptom and condition words appear in public indication text?

### Takeaway

Indication text mixes **symptom nouns** (especially OTC), **syndrome phrases** (cough due to…, aches and pains), and **disease or condition names** (especially prescription). Symptom vocabulary is repetitive in OTC lists; Rx text skews toward diagnoses and regulatory phrasing (`indicated for the treatment of…`).

### Cited Findings

- openFDA defines `indications_and_usage` as statements for treatment, prevention, mitigation, cure, or diagnosis of a disease or condition, manifestations of a disease, or **relief of symptoms associated with a recognized disease or condition**, and may include limitations of use — [Microsoft openFDA connector (Drug Labeling return schema)](https://learn.microsoft.com/en-us/connectors/openfdadrugip/).
- SPL **Section 1 INDICATIONS AND USAGE** maps to LOINC **34067-9** — [FDA Section Headings (LOINC)](https://www.fda.gov/industry/structured-product-labeling-resources/section-headings-loinc); [LOINC 34067-9](https://loinc.org/34067-9).
- OTC **Purpose** is a separate LOINC section (**55105-1**) and in API samples holds short class labels (e.g. `Pain reliever/fever reducer`), while **Uses** symptom bullets appear in `indications_and_usage` — [LOINC 55105-1](https://loinc.org/55105-1); openFDA `purpose` vs `indications_and_usage` samples via `https://api.fda.gov/drug/label.json` (queried Nov 2026).
- **OTC pain/fever/cold-style tokens observed** in openFDA `indications_and_usage` strings (illustrative pulls, not counted corpus-wide): `headache`, `fever`, `toothache`, `backache`, `muscular aches`, `minor pain of arthritis`, `menstrual cramps`, `premenstrual and menstrual cramps`, `the common cold`, `minor aches and pains`, `sore throat`, `nasal congestion`, `runny nose`, `sneezing`, `itching of nose or throat`, `itchy, watery eyes`, `cough` (often `cough due to minor throat and bronchial irritation`) — e.g. `https://api.fda.gov/drug/label.json?search=openfda.brand_name:TYLENOL&limit=1`, `https://api.fda.gov/drug/label.json?search=indications_and_usage:cough&limit=5`.
- **GI / emesis tokens observed** in Rx and OTC strings: `nausea`, `vomiting`, `nausea and/or vomiting`, `diarrhea` — e.g. `https://api.fda.gov/drug/label.json?search=indications_and_usage:nausea&limit=3`.
- **Dermatologic / allergic symptom tokens observed**: `itching`, `burning`, `cracking`, `pruritus` contexts on antifungal **Uses** text — `https://api.fda.gov/drug/label.json?search=indications_and_usage:itch&limit=2`.
- **Condition and disease phrases dominate many Rx labels** rather than lay symptoms: e.g. `rheumatoid arthritis`, `osteoarthritis`, `mild to moderate pain`, `primary dysmenorrhea`, `major depressive disorder`, `Acquired Immune Deficiency Syndrome (AIDS)`, `cancer chemotherapy` — `https://api.fda.gov/drug/label.json?search=openfda.generic_name:ibuprofen&limit=3`, `https://api.fda.gov/drug/label.json?search=indications_and_usage:nausea&limit=3`.
- openFDA full-label `indications_and_usage` values vary from short OTC **Uses** blocks to multi-kilobyte prescribing information (e.g. depression criteria listing eight symptom types in one paragraph) — API samples only; **distribution unknown without bulk analysis**.

### Inferences

- For a **symptom-phrase model**, OTC **Uses** strings are closer to consumer symptom vocabulary than most Rx section-1 essays; Rx labels still contribute symptom tuples inside structured lists (e.g. sertraline’s eight symptom types) but need heavy trimming.
- Lay symptom lemmas recur across OTC products: `headache`, `fever`, `cough`, `pain` / `aches`, `congestion`, `nausea`, `vomiting`, `itch(ing)`.

### Gaps

- **Corpus-wide token frequencies** (how often `headache` vs `fever` appears) are unknown without downloading and parsing the openFDA drug-label bulk JSON/ZIP — [openFDA drug label download](https://open.fda.gov/apis/drug/label/download/).
- Mapping every symptom word to MedDRA or SNOMED was not done; terms are verbatim from label English.

---

## How long is a typical user sentence in characters and words?

### Takeaway

The example lay sentence **"I have a headache and a fever"** is **29 characters** and **7 words** (measured directly). That is **longer than a ~21-character context window** unless the model uses partial spans or abbreviation. OTC **symptom keywords alone** are often **5–20 characters** per token; full public **Uses** clauses are typically **tens to hundreds of characters**, and entire `indications_and_usage` array elements can run to **thousands** on Rx labels.

### Cited Findings

- Example user phrase lengths (computed from strings, not from labels): `I have a headache and a fever` → 29 chars, 7 words; `headache and fever` → 18 chars, 3 words; `headache fever cough` → 20 chars, 3 words; single tokens `headache` (8), `fever` (5), `nasal congestion` (16), `cough due to minor throat and bronchial irritation` (50 chars, 8 words).
- openFDA API pull of eight `indications_and_usage` strings (mixed OTC/Rx searches, illustrative only): character lengths **65, 133, 145, 198, 198, 724, 2474, 3939** — queries included `openfda.brand_name:TYLENOL`, `ADVIL`, `indications_and_usage:pruritus`, `indications_and_usage:diarrhea` (Nov 2026).
- OTC **Uses** excerpt without bullets often packs many symptoms into one line ~150–250 characters (e.g. ibuprofen OTC **Uses** blocks ~130–200 chars in API samples) — `https://api.fda.gov/drug/label.json?search=openfda.generic_name:ibuprofen&limit=3`.

### Inferences

- Training on **raw full `indications_and_usage` strings** is misaligned with a 21-position window unless sequences are **chunked** or labels are **pre-segmented** into symptom spans.
- **Keyword-only targets** (`headache fever`, 13 chars with one space) or **two-symptom conjunctions** (`headache and fever`, 18 chars) fit a ~21-character budget better than full conversational sentences.

### Gaps

- No statistically representative **mean/median length** of OTC **Uses** vs Rx section 1 across all labels (bulk file not parsed).
- User sentence length on real patient forums was out of scope; only the given example and label phrasing were measured.

---

## Which words are symptoms vs doses, routes, or instructions to drop?

### Takeaway

Keep **noun phrases denoting symptoms, complaints, or consumer-recognizable conditions** that appear in **Uses** lists or symptom-relief clauses. Drop **regulatory frames**, **verbs of effect**, **dosing and regimen text** (usually other SPL sections / same-field contamination on Rx), **cross-references**, and **OTC Purpose** drug-class wording.

### Cited Findings

- Symptom relief is an explicit part of the `indications_and_usage` field definition — [Microsoft openFDA connector](https://learn.microsoft.com/en-us/connectors/openfdadrugip/).
- **Separate openFDA fields** carry non-symptom content: `dosage_and_administration` (dose, titration), `purpose` (OTC drug class), `warnings`, `contraindications`, `ask_doctor`, `when_using`, etc. — [openFDA drug label overview](https://open.fda.gov/apis/drug/label/); field glossary in openFDA drug-label reference — [fields PDF mirror of SPL field definitions](https://www.researchtrials.org/wp-content/uploads/2020/01/fields.pdf).
- **Framing / legal boilerplate to strip** (observed in `indications_and_usage`, not symptom tokens): `Uses`, `INDICATIONS AND USAGE`, `temporarily`, `relieves`, `reduces`, `temporarily reduces fever`, `due to`, `associated with`, `indicated for`, `treatment of`, `relief of`, `signs and symptoms of`, `prevention of`, `in adults`, `see WARNINGS`, `Carefully consider the potential benefits and risks` — ibuprofen/Tylenol/cough/cold API samples above; ondansetron label includes chemotherapy regimen text in the same field — `https://api.fda.gov/drug/label.json?search=indications_and_usage:nausea&limit=3`.
- **Dose / regimen tokens to drop** when seen inside indication strings: numeric strengths (`50 mg/m2`, `mg`), drug names in regimen context (`cisplatin`), schedule words (`initial and repeat courses`), route implied by formulation — ondansetron example in same API response.
- **Symptom or complaint tokens to keep** (examples): `headache`, `fever`, `pain`, `aches`, `cough`, `congestion`, `sore throat`, `nausea`, `vomiting`, `itching`, `burning`, `diarrhea`, `sneezing`, `runny nose`; multiword spans `menstrual cramps`, `nasal congestion`, `watery eyes`.
- **Condition names** are not lay “symptoms” but appear as approved indications: `rheumatoid arthritis`, `major depressive disorder`, `hay fever (allergic rhinitis)` — keep only if the model should suggest **indication conditions** as well as symptoms.

### Inferences

- A practical pipeline: restrict to OTC **Uses**-like spans first; apply a denylist of **relief/treatment verbs** and **section headers**; reject tokens matching dose patterns (`\d+\s*mg`, `/m2`); never ingest `dosage_and_administration` field for symptom training (per user constraint).

### Gaps

- No evaluated NER model or lexicon; rules above are manual from samples and field docs.

---

## Can a useful symptom phrase be keywords instead of a full paragraph?

### Takeaway

**Yes for most OTC Uses text**: source labels already enumerate **bare symptom nouns** in lists after a short relief preamble. **Rx labels** often require **disease names** or long legally qualified paragraphs; keyword compression loses indication qualifiers and limitations unless those are dropped intentionally.

### Cited Findings

- OTC **Uses** strings repeatedly list discrete symptoms separated by bullets or spaces, e.g. `headache`, `toothache`, `backache`, `menstrual cramps`, `fever`, `nasal congestion`, `cough due to minor throat and bronchial irritation` — TYLENOL, ibuprofen, and multi-symptom cold product API samples cited above.
- Rx ibuprofen tablets combine **disease indications** (`rheumatoid arthritis`, `osteoarthritis`) with **symptom category** `mild to moderate pain` in separate sentences — same ibuprofen API pull.
- openFDA notes **considerable variation** between products in which sections exist and how much text each contains — [openFDA drug label overview](https://open.fda.gov/apis/drug/label/).
- NLM DailyMed hosts SPL XML where section **34067-9** can be parsed into subsections (e.g. indication titled subsections in PLR labels) — [FDA SPL / DailyMed ecosystem](https://open.fda.gov/data/spl/); parsing is non-trivial but supports extraction beyond flat JSON strings.

### Inferences

- A **keyword representation** (`headache fever cough`) is **fidelic to OTC label structure** and matches a short character context better than regenerating full **Uses** sentences.
- For Rx-only products, keywords may need to be **condition names** (`osteoarthritis pain`) rather than single symptoms.
- Long symptom definitions in Rx text (e.g. eight depression symptoms in one bullet list) can be split into **multiple training lines** of one symptom each.

### Gaps

- No automatic evaluation of information loss when collapsing multi-clause indications to keywords.

---

## What character set do those keywords use?

### Takeaway

Symptom **keywords** in English labels are overwhelmingly **basic Latin letters**, **digits** (rare inside symptom tokens), **spaces**, and **hyphens**; **punctuation** appears mainly in discarded framing, not in core symptom lemmas. Labels may include **bullet characters**, **parentheses**, **slashes**, **apostrophes**, and occasional **superscript or special symbols** in the same JSON string as dosing clutter.

### Cited Findings

- openFDA converts SPL to JSON but does not change substantive label text; content is manufacturer-submitted English (and sometimes Latin binomials in parentheses, e.g. `tinea pedis`) — [openFDA disclaimer and SPL source](https://open.fda.gov/apis/drug/label/).
- **Observed in symptom-keyword regions**: lowercase and title-case a–z, spaces, hyphen in compound modifiers (`over-the-counter` appears in metadata; symptom compounds like `watery`); parentheses for synonyms (`hay fever (allergic rhinitis)`); comma in lists; bullet `•` in Drug Facts-style **Uses** — cough/cold and ibuprofen API samples.
- **Observed adjacent non-keyword symbols in same field** (should strip before symptom training): `≥`, `/`, superscript-style `m 2` in `mg/m2`, semicolons, section numbers `1 INDICATIONS AND USAGE`, cross-reference markers — ondansetron and sertraline API samples.
- OTC `purpose` strings may contain **dotted leaders** and **slash** (`Pain reliever/fever reducer`; ingredient table formatting) — not part of symptom keywords — `https://api.fda.gov/drug/label.json?search=purpose:fever&limit=5`.

### Inferences

- A **minimal charset** for OTC-derived symptom keywords: `[a-zA-Z0-9 space hyphen apostrophe]` plus optional `/` for `and/or` if retained in Rx snippets; bullets and smart punctuation can be normalized to ASCII space.
- Normalizing **Unicode bullets** and **curly apostrophes** to ASCII improves consistency for a small character vocabulary model.

### Gaps

- No charset histogram over full openFDA bulk data; observations are from API samples only.

---

## Appendix: model-facing summary (for report writer)

| Aspect | OTC Uses (`indications_and_usage`) | Rx Section 1 (`indications_and_usage`) |
| --- | --- | --- |
| Symptom-like density | High (lists of complaints) | Mixed (diseases + legal prose) |
| Typical trainable unit | 1–4 word noun phrase | Condition name or symptom from a list |
| Fits ~21 chars? | Yes for 1–2 keywords | Often needs chunking |
| Best public API field | `indications_and_usage` | Same field, heavier cleaning |

**Data access (Nov 2026):** Interactive queries `https://api.fda.gov/drug/label.json`; bulk download documented at [openFDA drug label download](https://open.fda.gov/apis/drug/label/download/). **Do not use** `dosage_and_administration` or regimen sentences for symptom-phrase training per project constraints.

**Search metadata note:** openFDA search `indications_and_usage:cough` returned `meta.results.total` of **9955** matching records in one query (labels whose indication text matches the search term). That is a **search hit count**, not a validated symptom frequency statistic.