# Symptom / indication text → drug name bulk sources (November 2026)

Research goal: machine-readable bulk files a script can `curl` without an API key (preferred), pairing **indication / condition / symptom text** with a **generic drug name**, plus licence and fields to **exclude** from training text (dosing, administration, warnings).

---

## Which bulk files pair indication or symptom text with a generic drug name?

### Takeaway

The strongest **ready-made pair tables** are **MEDI** (RxCUI + drug name + indication string) and **SIDER 4.1** (STITCH compound + MedDRA/UMLS indication terms). The largest **primary-label** sources are **openFDA drug label JSON bulk** (265,130 SPL-derived records) and **DailyMed SPL XML ZIPs** (~159,018 labels); both require section parsing to extract `indications_and_usage` / SPL section `34067-9` and `openfda.generic_name` or `genericMedicine/name`. **RxNorm** exposes ontology pairs via `RXNREL.RRF` (`RELA` = `may_be_treated_by` / `may_be_prevented_by`) but not free-text symptom strings. **SNOMED CT**, **MEDLINE/PubMed**, and **openFDA drugsfda** do **not** provide direct bulk symptom→generic-name tables for this use case.

### Cited Findings

#### Catalog (bulk files)

| Source | `curl` URL (representative) | Format | Record count (observed / published) | Indication / symptom field | Drug name field | Licence |
| --- | --- | --- | --- | --- | --- | --- |
| **openFDA drug label (bulk)** | `https://download.open.fda.gov/drug/label/drug-label-0001-of-0014.json.zip` (14 parts; manifest: `https://api.fda.gov/download.json` → `results.drug.label`) | JSON array of SPL objects per ZIP | **265,130** labels total (`download.json` `total_records`, export **2026-11-27**); **255,809** have `indications_and_usage` (API `_exists_` query); **165,940** have `purpose` (often OTC “uses”) | `results[].indications_and_usage[]` (Rx); `results[].purpose[]` (many OTC) | `results[].openfda.generic_name[]` (preferred generic); fallback `results[].openfda.substance_name[]`, `brand_name[]` | **CC0 1.0 Universal** (public domain dedication) — [openFDA license](https://open.fda.gov/license/) |
| **openFDA drug label (API smoke test)** | `https://api.fda.gov/drug/label.json?limit=1` | JSON | **265,130** (`meta.results.total`, last_updated **2026-11-27**) | same as bulk | same as bulk | CC0 — [openFDA license](https://open.fda.gov/license/) |
| **DailyMed SPL full release** | `https://dailymed-data.nlm.nih.gov/public-release-files/dm_spl_release_human_rx_part1.zip` (parts 1–6 Rx, 1–12 OTC, etc.; index: [all drug labels](https://dailymed.nlm.nih.gov/dailymed/spl-resources-all-drug-labels.cfm)) | ZIP → SPL **XML** (HL7 v3) | **159,018** SPL documents (`GET https://dailymed.nlm.nih.gov/dailymed/services/v2/spls.json?pagesize=1` → `metadata.total_elements`, db date **Nov 27, 2026**); part file counts on download page (e.g. rx part1 **14,974** files) | `//section[@code="34067-9"]/text` (INDICATIONS & USAGE); OTC often uses section **59845-8** (USE STATEMENTS) or **55105-3** (OTC - PURPOSE) | `//genericMedicine/name` (ingredient/generic); also `//manufacturedProduct//name` | **U.S. government works** — NLM: works produced by the U.S. government are not subject to copyright in the U.S. — [NLM web policies, Copyright](https://www.nlm.nih.gov/web_policies.html) |
| **MEDI-C (combined indication resource)** | `https://www.vumc.org/wei-lab/sites/default/files/public_files/MEDI-C.csv` | CSV | **223,621** lines incl. header (**22,525,977** bytes; full `curl \| wc -l`, Nov 2026); published MEDI-2 stats: **186,064** pairs, **3,031** drugs — [MEDI page](https://www.vumc.org/wei-lab/medi), [Scientific Reports 2021](https://doi.org/10.1038/s41598-021-98579-4) | `INDICATION_DESC` (ICD-coded rows) in MEDI-C; natural-language indications: `MEDI-2_UMLS.csv` field **`STR`** | **`DRUG_DESC`** (generic-style name); join key **`RXCUI`** | Free download; **no explicit CC0** on site; underlying RxNorm/NLM portions may be public domain; ensemble includes WebMD/Mayo — [MEDI download page](https://www.vumc.org/wei-lab/medi) |
| **MEDI-2 UMLS pairs (text indications)** | `https://www.vumc.org/wei-lab/sites/default/files/public_files/MEDI-2_UMLS.csv` | CSV | **36,349** lines incl. header (full `curl \| wc -l`, Nov 2026); **186,064** pairs cited in paper — counts may differ if the hosted file is not the full MEDI-2 extract | **`STR`** (UMLS/preferred indication string, e.g. “Bladder infection”) | **`DRUG_DESC`** | Same as MEDI-C |
| **SIDER 4.1 label indications** | `https://sideeffects.embl.de/media/download/meddra_all_label_indications.tsv.gz` | TSV.gz | **447,150** data rows (counted streaming, Nov 2026) | Col **5** `concept name` (as on label); col **7** `MedDRA concept name`; cols 5–7 per [README](https://sideeffects.embl.de/media/download/README) | Col **2** STITCH **flat** ID → map to name via `drug_names.tsv` col **2** (e.g. `carnitine`) — `https://sideeffects.embl.de/media/download/drug_names.tsv` | MedDRA-derived mapping files: **CC BY-SA 4.0** — [SIDER download](http://sideeffects.embl.de/download/) |
| **SIDER 4.1 compound indications (no label id)** | `https://sideeffects.embl.de/media/download/meddra_all_indications.tsv.gz` | TSV.gz | **30,835** rows (counted streaming, Nov 2026) | Col **4** `concept name`; col **7** MedDRA name (README) | Col **1** STITCH flat id + `drug_names.tsv` | CC BY-SA 4.0 for MedDRA files — [SIDER download](http://sideeffects.embl.de/download/) |
| **RxNorm (full / prescribable)** | Documented: `https://download.nlm.nih.gov/umls/kss/rxnorm/RxNorm_full_current.zip` (full, **UMLS licence**); `https://download.nlm.nih.gov/umls/kss/rxnorm/RxNorm_full_prescribe_current.zip` (**no licence**, public domain) — [RxNorm files](https://www.nlm.nih.gov/research/umls/rxnorm/docs/rxnormfiles.html), [prescribable docs](https://www.nlm.nih.gov/research/umls/rxnorm/docs/prescribe.html) | RRF (pipe-delimited) inside ZIP | Unknown (not downloaded; Nov 2026 HTML error from `prescribe_current` URL in this environment) | **`RXNREL.RRF`**: filter `RELA` ∈ {`may_be_treated_by`, `may_be_prevented_by`}; join **`RXCUI2`** to disorder preferred name in **`RXNCONSO.RRF`** (`STR`, `TTY`) — relationship use described in [MEDI paper](https://doi.org/10.1136/amiajnl-2012-001431) | **`RXCUI1`** → ingredient/generic `STR` in `RXNCONSO.RRF` where `TTY` ∈ {`IN`,`MIN`,`PIN`,…} | **Prescribable subset: no licensing restrictions / public domain** — [prescribable page](https://www.nlm.nih.gov/research/umls/rxnorm/docs/prescribe.html); **full RxNorm requires UMLS licence** — [RxNorm files](https://www.nlm.nih.gov/research/umls/rxnorm/docs/rxnormfiles.html) |

**Not suitable as direct pair bulk (documented for completeness):**

| Source | Why not |
| --- | --- |
| openFDA **`/drug/drugsfda`** (`https://download.open.fda.gov/drug/drugsfda/drug-drugsfda-0001-of-0001.json.zip`, **29,491** records) | Top-level keys `application_number`, `products`, `sponsor_name`, `submissions` only — **no indication text** (verified API sample Nov 2026) |
| openFDA **Orange Book** (**48,990** records) | Approvals / patents / exclusivity — **not labeled indication narrative** |
| **DailyMed pharmacologic class indexing** (`pharmacologic_class_indexing_spl_files.zip`, **2,966** files) | EPC / chemical class → substance **NORETHINDRONE**, not patient indications (sample XML Nov 2026) |
| **SNOMED CT US Edition** | Requires **UMLS Affiliate Licence**; terminology, not drug–indication pairs — [US Edition page](https://www.nlm.nih.gov/healthit/snomedct/us_edition.html) |
| **MEDLINE / PubMed baseline** | Citations and MeSH — **no bulk drug ↔ indication string product** for training pairs |

### Inferences

- For **minimal extraction logic**, prefer **MEDI-2_UMLS.csv** or **SIDER `meddra_all_indications.tsv.gz`** when the training target is a **normalized generic name** and input is **short indication phrasing**; use **openFDA label JSON** when you need **FDA label wording** and the largest coverage.
- Pair yield from openFDA: treat **`purpose`** and **`indications_and_usage`** as disjoint pools (165,940 vs 255,809); many records have one but not the other (85351 with generic + either field, API Nov 2026).
- DailyMed SPL and openFDA label JSON describe the **same SPL ecosystem**; openFDA is pre-flattened JSON; DailyMed XML preserves section codes for filtering.

### Gaps

- **RxNorm prescribe ZIP** could not be unpacked here (`RxNorm_full_prescribe_current.zip` returned a short HTML document, not a ZIP); **row counts for `may_be_treated_by` relationships** remain **unknown** until a successful download.
- **MedlinePlus** and other NIH consumer pages used inside MEDI are **not** offered as a single bulk indication↔drug file in this research pass.

---

## What is the exact curl URL and JSON/table field path for indication text and drug name?

### Takeaway

Use the catalog URLs above. **JSON paths** for openFDA are `results[].indications_and_usage` + `results[].openfda.generic_name`. **SPL XML** paths verified on a Glimepiride label: section **`34067-9`** text + `genericMedicine/name`. **SIDER** uses README column positions; **MEDI** uses `STR` + `DRUG_DESC`.

### Cited Findings

**openFDA bulk manifest (all label part URLs):**

```bash
curl -sS 'https://api.fda.gov/download.json' | python3 -c "
import json,sys
for p in json.load(sys.stdin)['results']['drug']['label']['partitions']:
    print(p['records'], p['file'])
"
```

Example part download:

```bash
curl -LO 'https://download.open.fda.gov/drug/label/drug-label-0001-of-0014.json.zip'
```

Inside each ZIP, JSON objects use:

- Indication text: **`results[i].indications_and_usage[j]`** (string fragments); OTC: **`results[i].purpose[j]`**
- Generic drug name: **`results[i].openfda.generic_name[j]`**

**DailyMed SPL (single label):**

```bash
curl -LO 'https://dailymed.nlm.nih.gov/dailymed/downloadzipfile.cfm?setId=0003458f-352a-46fa-9d99-230daa76ae29'
```

XML (HL7 v3, namespace `urn:hl7-org:v3`):

- Indication narrative: section with **`code/@code="34067-9"`** (`displayName="INDICATIONS & USAGE SECTION"`) → child **`text`**
- Generic name: **`genericMedicine/name`** (e.g. `Glimepiride`)

**MEDI-2 UMLS:**

```bash
curl -LO 'https://www.vumc.org/wei-lab/sites/default/files/public_files/MEDI-2_UMLS.csv'
```

Columns: **`DRUG_DESC`**, **`STR`** (indication text), **`RXCUI`**, **`CUI`**.

**SIDER:**

```bash
curl -LO 'https://sideeffects.embl.de/media/download/meddra_all_indications.tsv.gz'
curl -LO 'https://sideeffects.embl.de/media/download/drug_names.tsv'
```

`meddra_all_indications.tsv.gz` columns (no header row): **1** STITCH id, **4** concept name (label text), **7** MedDRA name; `drug_names.tsv`: **1** STITCH id, **2** name.

**RxNorm RRF join pattern (after unzip):**

- `RXNREL.RRF` columns per [RxNorm technical documentation §12.7](https://www.nlm.nih.gov/research/umls/rxnorm/docs/techdoc.html): `RXCUI1|…|RELA|RXCUI2|…`
- Filter `RELA` = `may_be_treated_by` or `may_be_prevented_by`; resolve `STR` for both CUIs via `RXNCONSO.RRF`.

### Inferences

- Scripts should **normalize drug side** to **ingredient/generic** (`openfda.generic_name`, `genericMedicine/name`, MEDI `DRUG_DESC`, SIDER `drug_names.tsv`) and **drop brand-only** fields unless the training target is explicitly brand.
- For SPL, **flatten `text` with itertext()**; nested `<paragraph>` / `<list>` is common.

### Gaps

- openFDA **fields explorer** (`https://open.fda.gov/fields/druglabel.json`) returned **403** in this environment; field list was taken from live API samples instead.

---

## How many records does each file contain (from a file or page opened)?

### Takeaway

Counts below were taken from **`download.json`**, openFDA **`_exists_` queries**, DailyMed **REST metadata**, streaming row counts on SIDER gzip, or **published** MEDI statistics—not guessed.

### Cited Findings

| Dataset | Count | How obtained |
| --- | ---: | --- |
| openFDA drug label (total) | **265,130** | `https://api.fda.gov/download.json` → `results.drug.label.total_records` (export **2026-11-27**) |
| openFDA drug label partition 1 | **20,000** | same manifest, partition `drug-label-0001-of-0014.json.zip` |
| Labels with `indications_and_usage` | **255,809** | `https://api.fda.gov/drug/label.json?limit=1&search=_exists_:indications_and_usage` |
| Labels with `purpose` | **165,940** | `search=_exists_:purpose` |
| DailyMed SPL index | **159,018** | `https://dailymed.nlm.nih.gov/dailymed/services/v2/spls.json?pagesize=1` → `metadata.total_elements` |
| dm_spl_release_human_rx_part1 | **14,974** files | [DailyMed download page](https://dailymed.nlm.nih.gov/dailymed/spl-resources-all-drug-labels.cfm) |
| SIDER `meddra_all_label_indications.tsv.gz` | **447,150** | Streamed gzip line count, Nov 2026 |
| SIDER `meddra_all_indications.tsv.gz` | **30,835** | Streamed gzip line count, Nov 2026 |
| MEDI-2 | **186,064** pairs, **3,031** drugs | [Scientific Reports 2021](https://doi.org/10.1038/s41598-021-98579-4); [MEDI page](https://www.vumc.org/wei-lab/medi) |
| MEDI-C.csv | **223,621** lines | full download `wc -l`, Nov 2026 |
| MEDI-2_UMLS.csv | **36,349** lines | full download `wc -l`, Nov 2026 (vs **186,064** pairs in publication) |
| openFDA drugsfda | **29,491** | `download.json` / API `meta.results.total` |
| RxNorm `may_be_treated_by` rows (prescribable) | **unknown** | ZIP not retrieved successfully |

### Inferences

- Effective **training pair** count is much smaller than 265k if you require non-empty indication strings and a resolved generic name.
- SIDER **447k** rows are **label–indication–MedDRA** tuples (many rows per drug–concept); deduplication is needed for unique pairs.

### Gaps

- Full DailyMed **unzipped SPL** count across all part ZIPs was not summed locally (adds listed file counts on the download page only).

---

## Which sources are CC0, U.S. government works, or otherwise redistributable as extracted keyword–name pairs?

### Takeaway

**openFDA** is explicitly **CC0**. **NLM DailyMed / RxNorm prescribable** are described as **U.S. government works / no licence required (prescribable)**. **SIDER MedDRA mapping files** are **CC BY-SA 4.0** (derivative sharing obligation). **MEDI** is **free** but **licence not stated** on the download page. **RxNorm full** requires **UMLS Metathesaurus licence**. **SNOMED CT** requires **affiliate licence**.

### Cited Findings

- openFDA: “public domain … **Creative Commons CC0 1.0 Universal**” — [https://open.fda.gov/license/](https://open.fda.gov/license/)
- NLM: “Works produced by the **U.S. government are not subject to copyright protection** in the United States” — [NLM web policies](https://www.nlm.nih.gov/web_policies.html)
- RxNorm Current Prescribable: “**without any licensing restrictions** … **No license required; public domain**” — [prescribable docs](https://www.nlm.nih.gov/research/umls/rxnorm/docs/prescribe.html)
- RxNorm full monthly: “**license agreement required**” / UMLS — [RxNorm files](https://www.nlm.nih.gov/research/umls/rxnorm/docs/rxnormfiles.html)
- SIDER MedDRA downloads: “**Creative Commons Attribution-Share Alike 4.0 License**” — [SIDER download](http://sideeffects.embl.de/download/)
- MEDI: “download of MEDI is **for free**” — [MEDI page](https://www.vumc.org/wei-lab/medi); paper data availability: [https://www.vumc.org/wei-lab/medi](https://www.vumc.org/wei-lab/medi)
- SNOMED CT US Edition: distributed to **licensed** individuals via UTS — [US Edition](https://www.nlm.nih.gov/healthit/snomedct/us_edition.html)

### Inferences

- Safest **unrestricted redistribution** of extracted **(indication phrase, generic name)** pairs: **openFDA CC0** and **NLM government SPL text** (still avoid copying proprietary adjunct sources mixed into MEDI).
- If you ship **SIDER-derived** pairs, **CC BY-SA 4.0** may require **share-alike** on the derived dataset.
- Training on **facts** (drug X used for condition Y) is generally separate from **label prose** licensing, but compliance teams should review **MEDI** (WebMD/Mayo) and **UMLS** terms if you redistribute extracted text.

### Gaps

- Whether **VUMC MEDI CSV** grants redistribution of extracted pairs is **not** spelled out in the fetched pages (only “free download”).

---

## Which fields are dosing, administration, or warning text that must not be used as training text?

### Takeaway

In **openFDA label JSON** and **SPL XML**, exclude dosage, administration, warnings, contraindications, overdosage, and most “use in specific populations” sections. Prefer **`indications_and_usage` / `purpose` / section `34067-9`** only; strip route/dose phrases when they appear inside indication sections.

### Cited Findings

**openFDA `drug/label` — fields to exclude from training input (non-exhaustive; all are dosing / safety / instructions):**

| JSON field | Role |
| --- | --- |
| `dosage_and_administration` | Dosing and administration |
| `dosage_forms_and_strengths` | Strengths / forms |
| `how_supplied` / `storage_and_handling` | Packaging / storage |
| `warnings`, `boxed_warning`, `warnings_and_cautions` | Warnings |
| `contraindications` | Contraindications |
| `adverse_reactions` | Side effects |
| `drug_interactions` | Interactions |
| `overdosage` | Overdose management |
| `patient_medication_information`, `medication_guide`, `spl_patient_package_insert` | Patient instructions |
| `information_for_patients`, `instructions_for_use` | How to use |
| `precautions`, `general_precautions`, `laboratory_tests` | Precautions / monitoring |
| `use_in_specific_populations`, `pregnancy_or_breast_feeding`, `pediatric_use`, `geriatric_use`, `nursing_mothers` | Population-specific safety/use |
| `clinical_pharmacology`, `pharmacokinetics`, `mechanism_of_action`, `clinical_studies` | Clinical detail (often includes regimens) |
| `spl_unclassified_section` | Mixed content — treat as **unsafe** unless filtered |

**Allowed / primary indication fields (with content review):**

| JSON field | Role |
| --- | --- |
| `indications_and_usage` | Primary labeled indications (may still mention “adjunct to diet and exercise”) |
| `purpose` | OTC stated uses (often symptom-level) |

**SPL LOINC section codes observed on a prescription label (Glimepiride, setId `0003458f-352a-46fa-9d99-230daa76ae29`, Nov 2026):**

| Code | displayName | Use for training |
| --- | --- | --- |
| **34067-9** | INDICATIONS & USAGE SECTION | **Yes** (primary) |
| 34068-7 | DOSAGE & ADMINISTRATION SECTION | **No** |
| 43678-2 | DOSAGE FORMS & STRENGTHS SECTION | **No** |
| 34070-3 | CONTRAINDICATIONS SECTION | **No** |
| 43685-7 | WARNINGS AND PRECAUTIONS SECTION | **No** |
| 43684-0 | USE IN SPECIFIC POPULATIONS SECTION | **No** |
| 34081-0 / 34082-8 | PEDIATRIC / GERIATRIC USE | **No** |
| 34088-5 | OVERDOSAGE SECTION | **No** |

**SIDER / MEDI:** use indication columns only (`STR`, MedDRA name columns). **Do not** use `meddra_all_se.tsv.gz` or `meddra_freq.tsv.gz` (side effects / frequencies). **Do not** use MEDI prevalence or resource-flag columns as training text.

### Inferences

- Even **`indications_and_usage`** often contains **non-indication boilerplate** (“adjunct to diet and exercise”); constraint “public factual associations only” may require **post-filtering** beyond field selection.
- **`purpose`** on homeopathic labels can include **disclaimer text** (seen in openFDA sample: “not accepted medical evidence”) — filter by product_type or regex.

### Gaps

- Complete openFDA field inventory was not loaded from the blocked fields JSON; the exclusion list above is based on API samples and standard SPL structure, not an official “safe fields” allowlist from FDA.