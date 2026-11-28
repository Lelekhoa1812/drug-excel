# Public drug name orthography and structure

Notes for a character-level drug-name suggestion model. Scope is public naming rules and field semantics only (no dosing, regimens, or synthesis).

---

## How does WHO INN form generic names (stems, prefixes, length)?

### Takeaway

WHO INN are single-substance nonproprietary names chosen for distinctiveness; pharmacologic kinship is expressed mainly with a shared **stem** (typically a 1–3 syllable suffix, sometimes a prefix/infix). WHO gives qualitative length guidance (“not inconveniently long”) but no fixed character cap. USAN guidance (harmonised with INN) decomposes most modern names into arbitrary **prefix**, optional **infix**, and meaningful **stem**.

### Cited Findings

- An INN identifies a single, well-defined pharmaceutical substance; INN are public domain and globally recognised. Pharmacologically related substances should show relationship via a common stem. — [WHO INN guidance](https://www.who.int/teams/health-product-and-policy-standards/inn/guidance-on-inn)
- A stem is a syllable or two to three syllables, **in most cases a suffix**, denoting pharmacological relationship; new stems are created only when several substances share a confirmed novel mode of action. — [WHO INN stem policy (PDF)](https://cdn.who.int/media/docs/default-source/international-nonproprietary-names-(inn)/finalinn-stems-policy-explanation.pdf?download=true)
- INN should be distinctive, **not inconveniently long**, and not confusing; stems define the pharmacologic group; names avoiding therapeutic/anatomical suggestions are preferred; for international pronunciation, use **f** not **ph**, **t** not **th**, **e** not **ae**/ **oe**, **i** not **y**, and avoid **h** and **k**. — [WHO stem book 2018, selection criteria (PDF)](https://www.who.int/docs/default-source/international-nonproprietary-names-%28inn%29/stembook-2018.pdf)
- Secondary WHO principles: acids prefer one-word INN; salts of the same active substance differ only in the inactive acid or base name; **isolated letters or numbers should be avoided**; **hyphenated construction is undesirable**; group relationship should use a common stem; a stem shown without hyphens may be used anywhere in the name. — [Same stem book, Annex 2 General principles (PDF)](https://www.who.int/docs/default-source/international-nonproprietary-names-%28inn%29/stembook-2018.pdf)
- USAN/INN names for small molecules commonly have three parts: **prefix** (no meaning; distinguishes homologs), optional **infix** (subclass), and **stem** (class membership). Stems usually appear at the end (with exceptions such as `cef-`). — [AMA USAN naming guidelines](https://www.ama-assn.org/about/united-states-adopted-names-usan/united-states-adopted-names-naming-guidelines)
- Active moiety names should be a **single word, preferably ≤5 syllables**; salt or ester modifiers are typically **one additional term ≤5 syllables** (USAN); rarely more than one modifying term. — [AMA USAN naming guidelines](https://www.ama-assn.org/about/united-states-adopted-names-usan/united-states-adopted-names-naming-guidelines)

### Inferences

- For autocomplete on “generic drug names,” model targets should align with WHO/USAN **word** structure: one token for the moiety, optional second token for salt/ester, stem at end (or documented prefix stem such as `cef-`).
- **Prefix completion** in the INN/USAN sense means completing the distinctive syllables before the stem, not inventing a new stem.

### Gaps

- WHO publishes no official maximum character count or syllable count for INN (only “not inconveniently long”).
- WHO does not publish machine-readable rules for when a name uses prefix vs infix vs stem placement beyond stem lists and annex examples.

---

## How often do generic names exceed 15, 20, and 32 characters?

### Takeaway

Official sources do not publish frequency tables. Empirical counts from the public RxNorm **IN** (ingredient) vocabulary (Nov 2026 snapshot) depend heavily on whether the corpus is filtered to typical INN/USAN-style strings. Unfiltered **IN** is polluted with long chemical systematic names; **single-token** and **BN** distributions are much shorter.

### Cited Findings

- RxNorm **IN** (“Ingredient”) is the moiety that gives distinctive clinical properties; ingredients generally use USAN. — [RxNorm Appendix 5 (TTY)](https://www.nlm.nih.gov/research/umls/rxnorm/docs/appendix5.html)
- RxNorm exposes all current concepts by TTY via REST, e.g. `https://rxnav.nlm.nih.gov/REST/allconcepts.json?tty=IN`. — [RxNorm API (REST)](https://rxnav.nlm.nih.gov/REST/allconcepts.json?tty=IN)

**Empirical length distribution (retrieved 28 Nov 2026 via RxNorm REST):**

| Corpus | n | >15 chars | >20 chars | >32 chars | p50 | p90 | p99 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| TTY=**IN** (all concepts) | 14,718 | 62.9% | 50.6% | 17.7% | 21 | 36 | 65 |
| TTY=**IN** filtered† | 8,383 | 40.5% | 22.4% | 2.2% | 13 | 26 | 37 |
| TTY=**IN** single token, no `(` | 4,839 | 11.5% | 4.9% | 0.9% | 11 | 16 | 31 |
| TTY=**PIN** (precise ingredient, mostly salts) | 3,688 | 91.1% | 60.8% | 12.5% | 22 | 35 | 69 |
| TTY=**PIN** multi-word | 3,448 | 93.3% | 64.7% | 13.3% | 23 | 36 | 70 |
| TTY=**BN** (brand) | 5,114 | 9.5% | 5.0% | 0.8% | 8 | 15 | 32 |

†Filtered IN: no parentheses, no digits, at most two spaces (heuristic for INN/USAN-like strings, **not** an RxNorm rule).

— Source for counts: [RxNorm REST `tty=IN`](https://rxnav.nlm.nih.gov/REST/allconcepts.json?tty=IN), [`tty=PIN`](https://rxnav.nlm.nih.gov/REST/allconcepts.json?tty=PIN), [`tty=BN`](https://rxnav.nlm.nih.gov/REST/allconcepts.json?tty=BN); computed 28 Nov 2026.

### Inferences

- A **32-character** context window is tight for full **PIN** strings (half of multi-word PINs exceed 20 characters) but comfortable for **single-token IN** moiety names (median 11).
- Training on raw RxNorm **IN** without filtering will overweight long chemical systematic names visible in the REST sample (e.g. parenthetical stereo descriptors).

### Gaps

- No official WHO/FDA frequency statistics for name length thresholds at 15/20/32 characters.
- RxNorm REST does not document a “canonical INN subset”; filtering rules above are heuristic for modelling, not regulatory.

---

## Which characters appear in official names (letters, digits, hyphens, spaces, parentheses)?

### Takeaway

Regulatory naming rules favour **Latin letters** with spaces between moiety and salt/ester words; WHO discourages hyphens, isolated letters, and numbers in INN; USAN explicitly avoids hyphens and positional numbers in designated names. Public vocabularies nonetheless contain digits, hyphens, parentheses, and punctuation in subsets (especially brands, peptides, and chemical synonyms in RxNorm).

### Cited Findings

- WHO INN: avoid isolated letters or numbers; **hyphenated construction is undesirable**; prefer **f/t/e/i** spellings over **ph/th/ae/oe/y**; avoid **h** and **k**. — [WHO stem book, Annex 2 (PDF)](https://www.who.int/docs/default-source/international-nonproprietary-names-%28inn%29/stembook-2018.pdf)
- USAN salt/ester names: **hyphens and numbers** for position, and words like “acid” for protonation, **are not used** in USAN designations; brevity is prioritised over strict chemical nomenclature. — [AMA USAN naming guidelines](https://www.ama-assn.org/about/united-states-adopted-names-usan/united-states-adopted-names-naming-guidelines)
- USAN letter rules: prefer **f** over **ph**, **t** over **th**, **e** over **ae**/**oe**, **i** over **y**; avoid **h**, **k**, **j**, **w**; reserved stereochemical prefixes **ar**, **rac**, **lev**, **dex**, **es**; additional restrictions on beginnings **me**, **str**, **z**, **x**, doubled consonants, etc. — [AMA USAN naming guidelines](https://www.ama-assn.org/about/united-states-adopted-names-usan/united-states-adopted-names-naming-guidelines)
- Monoclonal antibody INN: **random prefix**, target **infix**, stem **-mab** (post–May 2017 scheme omits species substem). — [WHO stem book 2018 (PDF)](https://www.who.int/docs/default-source/international-nonproprietary-names-%28inn%29/stembook-2018.pdf)
- RxNorm **IN** (all concepts, Nov 2026 REST): **66.5%** contain a space; **13.0%** a hyphen; **14.1%** a digit; **4.5%** parentheses. Non-alphanumeric characters observed in IN strings include `% # & ' ( ) + , - . / : ; [ ] _` and digits. — [RxNorm REST `tty=IN`](https://rxnav.nlm.nih.gov/REST/allconcepts.json?tty=IN) (computed 28 Nov 2026; heuristic scan).
- RxNorm **BN**: **19.1%** with spaces; **9.1%** hyphens; **4.3%** digits; **0.1%** parentheses; characters include `& ' ( ) + , - . /` and digits. — [RxNorm REST `tty=BN`](https://rxnav.nlm.nih.gov/REST/allconcepts.json?tty=BN) (computed 28 Nov 2026).

### Inferences

- A normalisation pipeline for **INN/USAN-like** generics should allow **A–Z** (case as published), **spaces** between words, and **apostrophe** only where present in source data (rare in INN rules); it should treat **hyphens, digits, and parentheses** as signals that a string may be a chemical synonym, peptide descriptor, or brand—not a core INN token.
- Brand names (BN) may include **trademark punctuation** (`+`, `&`, hyphens) more often than generic INN/USAN.

### Gaps

- WHO/USAN do not publish an allowed-character regex; rules are stated as orthographic preferences and restrictions on prefixes.
- Empirical character inventories from RxNorm include legacy/synonym strings not governed by INN selection principles.

---

## How should salts and esters be handled (hydrochloride, sodium, mesylate)?

### Takeaway

At the **substance** level, WHO and USAN use **multi-word names**: active **moiety first**, salt or ester modifier second (with inorganic/simple organic salt order exceptions). As of USP/FDA **salt policy** (2013+), **drug product** established names and strengths use the **active moiety**, not the salt, while **substance (ingredient) names** may still include the salt; labels must carry salt equivalency when required. RxNorm splits **IN** (moiety) vs **PIN** (precise salt/isomer form).

### Cited Findings

- WHO: INN for salts should generally apply to the **active base or acid**; names for different salts or esters of the same active substance should differ **only** in the inactive acid or base; example pattern **“oxacillin”** and **“oxacillin sodium”**. — [WHO stem book, Annex 2 (PDF)](https://www.who.int/docs/default-source/international-nonproprietary-names-%28inn%29/stembook-2018.pdf)
- USAN: esters and pharmaceutical salts ordinarily require a **two-word name**; prefer **active moiety first** (e.g., oxacillin sodium); simple inorganic salts use **cation-anion** order (e.g., sodium chloride); **no stoichiometric prefix** in salt names since Jan 2013; rarely >1 modifying term. — [AMA USAN naming guidelines](https://www.ama-assn.org/about/united-states-adopted-names-usan/united-states-adopted-names-naming-guidelines)
- USAN modifier list: **hydrochloride** = HCl salt; **mesylate** with INN synonym **mesilate** (methanesulfonate); **hyclate** bundles hydrochloride with ethanol/water of crystallisation in examples. — [AMA modifiers for salts, esters, radicals (PDF)](https://www.ama-assn.org/system/files/modifiers-salts-esters-radicals-usan.pdf)
- FDA/USP salt policy: for drug **products** with salt active ingredients, monograph title uses **active moiety** not salt (e.g., “newdrug tablets” not “newdrug hydrochloride tablets”); strength on **moiety**; policy **does not apply to drug substance (ingredient) names**—salt names for ingredients remain. Equivalency statement on label when moiety naming is used. — [FDA guidance: Naming of Drug Products Containing Salt Drug Substances (PDF)](https://www.fda.gov/files/drugs/published/Naming-of-Drug-Products-Containing-Salt-Drug-Substances.pdf)
- FDA DATAStan ingredient naming: inorganic salts **cation-anion**; most organic pharmaceuticals **pharmacologically active portion first**, salt second. — [FDA Ingredient Name](https://www.fda.gov/drugs/data-standards-manual-monographs/ingredient-name)
- RxNorm **IN** = moiety (typically USAN base name, e.g., Fluoxetine); **PIN** = precise form, “most PIN are salt or isomer forms” (e.g., Fluoxetine Hydrochloride); relationship **IN has_form PIN**. — [RxNorm Appendix 5](https://www.nlm.nih.gov/research/umls/rxnorm/docs/appendix5.html)

### Inferences

- For a **name suggestion** model, treat **moiety** (`IN`) and **salt form** (`PIN`) as separate prediction targets; do not drop “hydrochloride” from PIN training labels to match product-level moiety naming.
- Normalisation for display/search can map `PIN → IN` by removing the second word **only when** the use case is product-level (FDA established name), not substance-level INN/USAN lookup.

### Gaps

- FDA salt policy exceptions (when salt name must stay in product title) require case-by-case CDER review; not fully enumerated for automation in the guidance excerpt.

---

## What is a drug-name suggestion in public data—and what is a name task vs a prescribing task?

### Takeaway

Public datasets support **string completion and lookup** on ingredient (`generic_name` / RxNorm **IN**/**PIN**) and proprietary (**brand_name** / **BN**) fields. **Indication-, class-, or symptom-driven drug retrieval** uses separate clinical/pharmacologic fields (e.g., SPL `indications_and_usage`, openFDA `pharm_class_*`, NDF-RT `nui`) and is a **prescribing / clinical decision support** problem, not pure drug-name orthography.

### Cited Findings

- openFDA Drug Label: **`openfda.generic_name`** = array of generic names of the **drug product**; **`openfda.brand_name`** = brand or trade name; searchable as `search=openfda.generic_name:term`. — [openFDA Drug Label fields reference (PDF)](https://open.fda.gov/fields/druglabel_reference.pdf); [Drug Label API usage](https://open.fda.gov/apis/drug/label/how-to-use-the-endpoint/)
- openFDA NDC: top-level **`generic_name`** and **`brand_name`** strings per NDC product; **`active_ingredients.name`** lists active medicinal ingredient names. — [openFDA NDC fields reference (PDF)](https://open.fda.gov/fields/drugndc_reference.pdf)
- RxNorm: **`BN` tradename_of `IN`**; e.g., `'Tylenol' tradename_of 'acetaminophen'`. **`SCD`/`SBD`** add strength and dose form (and brand bracket for SBD)—normalized clinical drug names, not ingredient-only. — [RxNorm Appendix 1 (RELA)](https://www.nlm.nih.gov/research/umls/rxnorm/docs/appendix1.html); [RxNorm Appendix 5](https://www.nlm.nih.gov/research/umls/rxnorm/docs/appendix5.html)
- RxNorm **IN** preferred name is usually USAN—the clinical ingredient/moiety level. — [RxNorm: A Guide for the Perplexed (PDF)](https://www.nlm.nih.gov/research/umls/rxnorm/rxnorm_guide.pdf)

### Inferences

| User-facing behaviour | Typical public fields | Task type |
| --- | --- | --- |
| Type-ahead on generic ingredient | RxNorm **IN**/**PIN** `STR`; openFDA `generic_name` search | **Name** (spelling/ completion) |
| Brand → generic or generic → brand | **BN** ↔ **IN** (`tradename_of` / `has_tradename`) | **Name** (lexical mapping) |
| Pick drug from diagnosis/symptom | SPL indications; `pharm_class_epc` / `moa` / `pe`; NDF-RT via `nui` | **Prescribing / clinical** (out of scope for pure name model) |
| Pick exact tablet/capsule strength | **SCD** / **SBD** strings | **Product selection** (includes strength/dose form) |

None of the cited APIs define a product feature called “suggestion”; inference is that character-level suggestion should mirror **indexed name search** (`generic_name:`, BN lookup) rather than indication fields.

### Gaps

- No official FDA/NLM document defines “autocomplete” UX or ranking for drug names.

---

## Which public name field is the cleanest training target?

### Takeaway

For **generic moiety** spelling, RxNorm concepts with **TTY=IN** and the normalised RxNorm name (`STR` where `SAB=RXNORM`, per RxNorm processing) are the cleanest moiety-level target because the type is defined as the clinically distinctive ingredient (usually USAN). For **salt-specific** spelling, use **TTY=PIN**. For **brands**, use **TTY=BN**. openFDA `generic_name` / `brand_name` are noisier (product-level, multi-valued, labeler wording) but useful for frequency and real-world phrasing.

### Cited Findings

- RxNorm **IN**: ingredient moiety; “generally use the United States Adopted Name (USAN).” **PIN**: specified salt/isomer form. **BN**: proprietary family name. — [RxNorm Appendix 5](https://www.nlm.nih.gov/research/umls/rxnorm/docs/appendix5.html)
- RxNorm guide: IN is the compound/moiety with distinctive clinical properties; preferred name usually USAN. — [RxNorm guide (PDF)](https://www.nlm.nih.gov/research/umls/rxnorm/rxnorm_guide.pdf)
- openFDA Label: `generic_name` = generic name(s) of the **drug product** (array); may reflect label wording tied to a specific application/SPL. — [openFDA Drug Label fields (PDF)](https://open.fda.gov/fields/druglabel_reference.pdf)
- openFDA NDC: `generic_name` at product level; `active_ingredients.name` for component ingredients. — [openFDA NDC fields (PDF)](https://open.fda.gov/fields/drugndc_reference.pdf)
- FDA salt policy: product **established name** uses moiety; ingredient substance names can retain salt. — [FDA salt guidance (PDF)](https://www.fda.gov/files/drugs/published/Naming-of-Drug-Products-Containing-Salt-Drug-Substances.pdf)

### Inferences

| Training goal | Prefer | Avoid / filter |
| --- | --- | --- |
| INN/USAN moiety autocomplete | RxNorm **IN**, `SAB=RXNORM` preferred string | Raw **IN** with systematic chemical synonyms (parentheses, long strings) |
| Salt-aware generic autocomplete | RxNorm **PIN** | Collapsing PIN to IN unless UI is moiety-only |
| Brand completion | RxNorm **BN** or openFDA `brand_name` | **SCD**/**SBD** (contain strengths, forms, brackets) |
| Real-world label phrasing | openFDA `generic_name` + map to RxCUI via `openfda.rxcui` | Treating label array as unique canonical spellings |

### Gaps

- RxNorm monthly files (`RXNCONSO.RRF`) are the authoritative bulk source with `TTY`, `SAB`, and suppress flags; this note uses REST snapshots only—full-file hygiene (suppress=`N`, `SAB=RXNORM` only) was not re-derived here.

---

## Normalisation checklist (source-backed)

Pipeline rules implied by cited policy (implement as explicit transforms with provenance flags):

1. **Case**: Preserve source case for training labels; RxNorm examples use leading capitals (e.g., `Fluoxetine`). — [RxNorm Appendix 5](https://www.nlm.nih.gov/research/umls/rxnorm/docs/appendix5.html)
2. **Token boundary**: Split on spaces for moiety + salt/ester; do not insert hyphens in new tokens (WHO/USAN discourage hyphenated INN). — [WHO Annex 2](https://www.who.int/docs/default-source/international-nonproprietary-names-%28inn%29/stembook-2018.pdf); [USAN guidelines](https://www.ama-assn.org/about/united-states-adopted-names-usan/united-states-adopted-names-naming-guidelines)
3. **Moiety vs salt**: Keep **IN** and **PIN** lanes separate; product-level display may drop salt per FDA/USP policy only when the task is **product** naming, not substance naming. — [FDA salt guidance (PDF)](https://www.fda.gov/files/drugs/published/Naming-of-Drug-Products-Containing-Salt-Drug-Substances.pdf)
4. **Mesylate/mesilate**: Accept USAN **mesylate**; INN synonym **mesilate** per USAN modifier table. — [AMA modifiers PDF](https://www.ama-assn.org/system/files/modifiers-salts-esters-radicals-usan.pdf)
5. **Do not strip bracketed brands** from **SBD** if training on products; for ingredient-only tasks, strip strength/dose form/brackets per TTY choice (**IN**/**PIN**/**BN**). — [RxNorm Appendix 5](https://www.nlm.nih.gov/research/umls/rxnorm/docs/appendix5.html)

---

## Document metadata

- **Research date:** 28 November 2026 (Australia/Sydney).
- **Empirical statistics:** RxNorm REST `allconcepts.json` by `tty`, computed locally 28 Nov 2026; not an NLM publication.
- **Methodology:** [Deep research researcher instructions](file:///Users/liamle/.claude/skills/synced/aaf228a8-5918-476f-8420-ddc85dbbc6e5_142a0f84-3af4-4b3f-82ac-3999caec7e9a/deep-research/references/researcher.md).