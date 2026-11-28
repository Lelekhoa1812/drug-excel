# Scaled drug search design — additional bulk sources (November 2026)

**Assignment:** Widen drug-name search **beyond** the project’s current **openFDA drug-label keyword pairs** (265,130 label records; `indications_and_usage` / `purpose` → `openfda.generic_name`) and the **12,022-name** normalized vocabulary in `data/drugs.txt`. Those baselines are assumed; this note covers **additional** curl-friendly corpora only.

**Research date:** 29 November 2026. Counts are from files or APIs opened/counted that day unless noted as manifest-only.

---

## Which additional public files pair a short condition or symptom keyword with a generic name?

### Takeaway

The best **new** pair corpora are **MEDI** (ready-made indication strings + `DRUG_DESC`), **SIDER 4.1 MedDRA indication TSVs** (condition labels + STITCH→name), **ChEMBL `drug_indication`** (EFO/MeSH disease strings + molecule names), **DailyMed SPL bulk** (same SPL ecosystem as openFDA but XML section codes), and **openFDA FAERS event bulk** (`patient.drug.drugindication` + harmonized `openfda.generic_name`). **openFDA `drugsfda`**, **NDC**, and **Orange Book** add product names only—**no indication text** for keyword mining.

### Cited Findings

#### Baseline (already in repo — not counted as new discoveries)

| Role | Notes |
| --- | --- |
| openFDA drug label JSON (14 ZIP parts) | 265,130 records; pairs from `indications_and_usage` / `purpose` + `openfda.generic_name` — [openFDA label downloads](https://open.fda.gov/apis/drug/label/), manifest [download.json](https://api.fda.gov/download.json) |
| `data/drugs.txt` | 12,022 unique names from NDC, Orange Book, Drugs@FDA, label name fields, RxNorm prescribe IN/PIN/BN, EMA, etc. — `data/SOURCES.md` |

#### Additional pair-oriented bulk catalog

| Source | Curl URL (representative) | Format | Record count (observed / published) | Indication / keyword field | Generic / drug name field | Licence |
| --- | --- | --- | --- | --- | --- | --- |
| **MEDI-2 UMLS (text indications)** | `https://www.vumc.org/wei-lab/sites/default/files/public_files/MEDI-2_UMLS.csv` | CSV | **36,349** lines incl. header (`wc -l`, Nov 2026); paper cites **186,064** pairs — [MEDI](https://www.vumc.org/wei-lab/medi) | **`STR`** (e.g. `Bladder infection`) | **`DRUG_DESC`**; join **`RXCUI`** | Free download; **no CC0** on site; ensemble cites RxNorm/Mayo/WebMD — [MEDI download](https://www.vumc.org/wei-lab/medi) |
| **MEDI-C (ICD + text)** | `https://www.vumc.org/wei-lab/sites/default/files/public_files/MEDI-C.csv` | CSV | **223,621** lines incl. header (`wc -l`, Nov 2026) | **`INDICATION_DESC`** (+ ICD **`CODE`**) | **`DRUG_DESC`**; **`RXCUI`** | Same as MEDI |
| **MEDI-2 ICD table** | `https://www.vumc.org/wei-lab/sites/default/files/public_files/MEDI-2.csv` | CSV | Not line-counted here | **`INDICATION_DESC`** with ICD-9/10 | **`DRUG_DESC`** | Same as MEDI |
| **SIDER compound indications** | `https://sideeffects.embl.de/media/download/meddra_all_indications.tsv.gz` | TSV.gz (no header) | **30,835** data rows (streaming `wc -l`, Nov 2026) | Col **4** `concept name`; col **7** MedDRA name — [SIDER README](https://sideeffects.embl.de/media/download/README) | Col **1** STITCH flat id → **`drug_names.tsv`** col **2** | **CC BY-SA 4.0** (MedDRA-mapped files) — [SIDER download](http://sideeffects.embl.de/download/) |
| **SIDER label indication mentions** | `https://sideeffects.embl.de/media/download/meddra_all_label_indications.tsv.gz` | TSV.gz | **447,150** data rows (streaming `wc -l`, Nov 2026) | Col **5** label `concept name`; col **7** MedDRA name | STITCH id + `drug_names.tsv` | CC BY-SA 4.0 |
| **SIDER drug name map** | `https://sideeffects.embl.de/media/download/drug_names.tsv` | TSV | **1,430** lines (`wc -l`, Nov 2026) | — (lookup) | Col **2** generic-style name | Included in SIDER bundle |
| **ChEMBL drug indications (API)** | `https://www.ebi.ac.uk/chembl/api/data/drug_indication.json?limit=1` (paginate via `page_meta`) | JSON | **60,055** rows (`page_meta.total_count`, Nov 2026) | **`efo_term`**, **`mesh_heading`** (disease/condition labels) | Join **`molecule_chembl_id`** → `https://www.ebi.ac.uk/chembl/api/data/molecule/{id}.json` field **`pref_name`** | **CC BY-SA 3.0** — [ChEMBL FTP README](https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBLdb/latest/README) |
| **ChEMBL drug indications (offline)** | `https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBLdb/latest/chembl_37_sqlite.tar.gz` | SQLite dump (`drug_indication` + `molecule_dictionary`) | Same logical rows as API (**chembl_37**, release **01/05/2026** on FTP) | Table `drug_indication`: **`efo_term`**, **`mesh_heading`** | `molecule_dictionary.pref_name` via **`molregno`** / `molecule_chembl_id` | CC BY-SA 3.0 |
| **DailyMed SPL full release** | Index: [all drug labels](https://dailymed.nlm.nih.gov/dailymed/spl-resources-all-drug-labels.cfm); example part: `https://dailymed-data.nlm.nih.gov/public-release-files/dm_spl_release_human_rx_part1.zip` | ZIP → SPL XML | **159,018** SPLs (`GET https://dailymed.nlm.nih.gov/dailymed/services/v2/spls.json?pagesize=1` → `metadata.total_elements`, db **Nov 27, 2026**) | Section **`34067-9`** (INDICATIONS & USAGE); OTC **`55105-3`** / **`59845-8`** | `//genericMedicine/name` | **U.S. government works** — [NLM web policies](https://www.nlm.nih.gov/web_policies.html) |
| **openFDA FAERS (adverse events)** | Manifest: `https://api.fda.gov/download.json` → `results.drug.event` ( **1,799** partitions); example: `https://download.open.fda.gov/drug/event/2024q4/drug-event-0001-of-0005.json.zip` | JSON in zip | **21,054,159** reports (`download.json` `total_records`, export **2026-11-27**) | **`patient.drug[].drugindication`** (often short MedDRA-style phrases, e.g. `PULMONARY HYPERTENSION`; also `PRODUCT USED FOR UNKNOWN INDICATION`) | **`patient.drug[].openfda.generic_name[]`** when harmonized; fallback **`medicinalproduct`** (noisier) | **CC0 1.0** — [openFDA license](https://open.fda.gov/license/) |
| **openFDA FAERS (API filter sanity)** | `https://api.fda.gov/drug/event.json?search=patient.drug.openfda.generic_name:*+AND+patient.drug.drugindication:*&limit=1` | JSON | **17,004,045** matching **reports** (`meta.results.total`, Nov 2026) | same | same | CC0 |
| **RxNorm prescribe `RXNREL`** | `https://download.nlm.nih.gov/rxnorm/RxNorm_full_prescribe_current.zip` (~**75 MB**; verified **Nov 2026** release `RxNorm_full_prescribe_11022026`) | RRF in zip | **`may_be_treated_by` / `may_be_prevented_by`: 0 rows** in prescribe `RRF/RXNREL.RRF` (stream grep, Nov 2026) | Those `RELA` values appear only in **full RxNorm** (`RxNorm_full_current.zip`, UMLS licence), not the prescribable subset | Full subset: ingredient **`STR`** via `RXNCONSO` only | **Prescribable subset: no licence / public domain** — [RxNorm prescribable](https://www.nlm.nih.gov/research/umls/rxnorm/docs/prescribe.html) |
| **DrugCentral indications** | `https://unmtid-dbs.net/download/DrugCentral/2027/db_dump/Drugcentral_2026-09-25.pgdump` | PostgreSQL custom dump | **Unknown** flat row count without restore; site cites **~4,950+** drugs — [DrugCentral about via ingest docs](https://ncatstranslator.github.io/translator-ingests/rigs/drugcentral_rig/) | SQL: `omop_relationship` / `omop_relationship_doid_view` where `relationship_name = 'indication'` → `concept_name`, `umls_cui` | `structures.name` via `struct_id` — [NCATS ingest guide](https://ncatstranslator.github.io/translator-ingests/rigs/drugcentral_rig/) | **Creative Commons** (accept on download) — [DrugCentral licence](https://drugcentral.org/privacy) |
| **Zenodo FAERS indication extract (third-party)** | `https://zenodo.org/records/1436000/files/faers_indications.csv` | CSV | **1,227** lines incl. header (`wc -l`, Nov 2026) | **`indications_label`** (pipe-separated) | **`drug_labels`** / **`drug_rxcui`** | Zenodo record marks **CC0** — [Zenodo 1436000](https://zenodo.org/records/1436000) |

#### openFDA drug endpoints checked — **not** keyword–name pair sources

| Endpoint | Curl bulk URL | Records (manifest **2026-11-27**) | Why skip for indication keywords |
| --- | --- | ---: | --- |
| **drugsfda** | `https://download.open.fda.gov/drug/drugsfda/drug-drugsfda-0001-of-0001.json.zip` | 29,491 | `products`, `submissions` only — **no indication fields** (API sample Nov 2026) |
| **ndc** | `https://download.open.fda.gov/drug/ndc/drug-ndc-0001-of-0001.json.zip` | 138,803 | Listing names/NDC — **already in name list** |
| **orangebook** | `https://download.open.fda.gov/drug/orangebook/drug-orangebook-0001-of-0001.json.zip` | 48,990 | Approval/patent rows — **no indication narrative** |
| **enforcement** | `https://download.open.fda.gov/drug/enforcement/drug-enforcement-0001-of-0001.json.zip` | 18,194 | Recall taxonomy — **not indications** |
| **shortages** | `https://download.open.fda.gov/drug/shortages/drug-shortages-0001-of-0001.json.zip` | 1,577 | Supply status — **not indications** |

### Inferences

- **Widest unique pair yield without SPL parsing:** **MEDI-C** (223k rows) + **SIDER label indications** (447k rows) + **ChEMBL** (60k curated disease terms). These overlap partially with openFDA keyword mining but use **normalized condition strings** rather than label prose spans.
- **FAERS** adds **usage-context indications** reporters enter (often diagnosis-like phrases). Treat as **noisy**; filter unknown-indication placeholders and prefer rows with **`openfda.generic_name`**.
- **DailyMed SPL** mirrors openFDA’s SPL universe; use only if XML section filtering is required—**do not store verbatim section text** in git; emit **keyword + generic** only (same licensing posture as existing openFDA pairs).
- **RxNorm `may_be_treated_by`** edges are **not in the prescribable bulk ZIP**; scaling condition–drug pairs from RxNorm needs **`RxNorm_full_current.zip`** (UTS/UMLS licence) or non-RxNorm sources (MEDI, ChEMBL, SIDER).

### Gaps

- **Full RxNorm** `may_be_treated_by` row count not measured (licence-gated archive; not downloaded here).
- **MEDI-2_HPS.csv** high-precision subset URL returned **HTTP 404** on Vanderbilt host (Nov 2026); **INDICATION_DESC** coverage in hosted **MEDI-2.csv** not line-counted here.
- **openFDA FAERS bulk ZIP** sampling failed (`curl` exit 56) for one partition; structure verified via API instead.
- **DrugCentral** flat indication export **does not exist** on the download page; pairs require **pg_restore** or public PostgreSQL queries.

---

## Which files add generic names the current 12,022-name list may lack?

### Takeaway

Names **not already merged** into `drugs.txt` are most likely from **PubChem Drug-Names** (~92k synonym rows), **ChEMBL `molecule_dictionary`** (~42k named clinical/preclinical compounds in recent releases), **SIDER/STITCH** (~1.4k mapped names), and **DrugCentral FDA approved list** (~2.3k strings)—many will be filtered out by the project’s **4–20 letter, a–z, salt-stripped** rules. **ChEMBL and PubChem** add the largest **chemical synonym tails**; **MEDI/SIDER** add **indication-linked drug coverage** more than orthography diversity.

### Cited Findings

| Source | Curl URL | Format | Record count | Field holding generic / drug string | Licence | Likely gap vs 12,022 list |
| --- | --- | --- | --- | --- | --- | --- |
| **PubChem Drug-Names** | `https://ftp.ncbi.nlm.nih.gov/pubchem/Compound/Extras/Drug-Names.tsv.gz` | TSV.gz | **92,520** lines incl. header (`wc -l`, Nov 2026) | **`Drug_name`**; also **`#synonym`** | NIH public data — [README-Extras](https://ftp.ncbi.nlm.nih.gov/pubchem/Compound/Extras/README-Extras) | Many **synonyms / salts / mixtures** absent after project filters |
| **PubChem CID-Synonym-filtered** | `https://ftp.ncbi.nlm.nih.gov/pubchem/Compound/Extras/CID-Synonym-filtered.gz` | gzip TSV | **Unknown** (multi‑GB; not counted) | Name column (col 2) | Same | Very large alias tail |
| **ChEMBL molecules (API)** | `https://www.ebi.ac.uk/chembl/api/data/molecule.json?limit=1` | JSON | **2,897,819** molecules total (`page_meta.total_count`, Nov 2026); **~42k named** drugs in release summaries for clinical candidates + approved — [ChEMBL FAQ](https://chembl.gitbook.io/chembl-interface-documentation/frequently-asked-questions/drug-and-compound-questions) | **`pref_name`** | CC BY-SA 3.0 | Research codes + withdrawn candidates |
| **ChEMBL SQLite** | `https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBLdb/latest/chembl_37_sqlite.tar.gz` | SQLite | Release **chembl_37** (01 May 2026) | `molecule_dictionary.pref_name` | CC BY-SA 3.0 | Bulk alternative to API pagination |
| **DrugCentral FDA approved** | `https://drugcentral.org/static/FDA_Approved.csv` | CSV | **2,331** lines (`wc -l`, Nov 2026) | Col **2** INN-style name (col **1** struct id) | CC on site — [DrugCentral licence](https://drugcentral.org/privacy) | Mostly **already in FDA corpora** |
| **DrugCentral SMILES/INN** | `https://unmtid-dbs.net/download/DrugCentral/2021_09_01/structures.smiles.tsv` | TSV | Not counted | INN in structure table (per download page) | CC | Chemical / INN crosswalk |
| **SIDER drug_names** | `https://sideeffects.embl.de/media/download/drug_names.tsv` | TSV | **1,430** lines | Col **2** | SIDER bundle | Small; **subset of PubChem/STITCH** |
| **openFDA FAERS medicinal product** | FAERS bulk (see above) | JSON | 21M reports | **`patient.drug.medicinalproduct`** (reporter text) | CC0 | Noisy trade/abbrev strings—not generic ground truth |
| **EMA medicines** (already in `drugs.txt` pipeline) | `https://www.ema.europa.eu/en/documents/report/medicines-output-medicines-report_en.xlsx` | XLSX | 2,765 data rows (prior project parse) | INN / active substance columns | EMA terms | **Already ingested** |

**Sources already feeding the 12,022 list** (do not re-ingest as “new” unless re-normalization changes filters): openFDA NDC (**138,803**), Orange Book (**48,990**), Drugs@FDA (**29,491**), label name fields, FDA NDC text, NSDE, RxNorm prescribe IN/PIN/BN, EMA — counts in `data/SOURCES.md`.

### Inferences

- **Pair mining** from MEDI/SIDER/ChEMBL may surface **generic strings** that never appeared in NDC/RxNorm fields but still map to known RxCUIs—worth a **set-diff against `drugs.txt`** after the same normalization.
- **PubChem Drug-Names** is the lightest **no-key** curl to expand orthographic aliases; expect **low yield after 4–20 letter filtering**.
- **ChEMBL** names include **development codes** (`CHEMBL…` parents aside); filter by `max_phase` / `molecule_type` before merging into autocomplete vocabulary.

### Gaps

- **Distinct new generics after project filters** (set difference vs `drugs.txt`) was **not computed** in this pass.
- **WHO INN cumulative list** still has **no official flat bulk CSV** — [WHO INN lists](https://www.who.int/teams/health-product-and-policy-standards/inn/inn-lists).

---

## What is the exact curl URL and the field path?

### Takeaway

Use the **catalog URLs** above. For scripts: **MEDI** columns `STR`/`INDICATION_DESC` + `DRUG_DESC`; **SIDER** README column indices + `drug_names.tsv`; **ChEMBL** paginate `drug_indication` and join `molecule.pref_name`; **DailyMed** XPath `section[@code='34067-9']/text` + `genericMedicine/name`; **FAERS** JSON paths under `patient.drug[]`.

### Cited Findings

**openFDA FAERS manifest (enumerate partitions):**

```bash
curl -sS 'https://api.fda.gov/download.json' | python3 -c "
import json,sys
ev=json.load(sys.stdin)['results']['drug']['event']
print(ev['total_records'], ev['export_date'])
for p in ev['partitions'][:3]:
    print(p['records'], p['file'])
"
```

**FAERS pair extraction paths (inside each report object):**

- Indication phrase: **`patient[i].drug[j].drugindication`**
- Generic: **`patient[i].drug[j].openfda.generic_name[k]`**

**MEDI-2 UMLS:**

```bash
curl -fLO 'https://www.vumc.org/wei-lab/sites/default/files/public_files/MEDI-2_UMLS.csv'
# Columns: RXCUI, DRUG_DESC, CUI, STR
```

**MEDI-C:**

```bash
curl -fLO 'https://www.vumc.org/wei-lab/sites/default/files/public_files/MEDI-C.csv'
# Columns: RXCUI, DRUG_DESC, SAB, CODE, INDICATION_DESC, ...
```

**SIDER:**

```bash
curl -fLO 'https://sideeffects.embl.de/media/download/meddra_all_indications.tsv.gz'
curl -fLO 'https://sideeffects.embl.de/media/download/drug_names.tsv'
```

**ChEMBL (paginated JSON):**

```bash
curl -fL -A 'Mozilla/5.0' 'https://www.ebi.ac.uk/chembl/api/data/drug_indication.json?limit=1000&offset=0'
# Fields: molecule_chembl_id, efo_term, mesh_heading
curl -fL -A 'Mozilla/5.0' 'https://www.ebi.ac.uk/chembl/api/data/molecule/CHEMBL1201823.json'
# Field: pref_name
```

**ChEMBL bulk (SQLite):**

```bash
curl -fLO 'https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBLdb/latest/chembl_37_sqlite.tar.gz'
# SQL join: drug_indication.molregno = molecule_dictionary.molregno → pref_name
```

**DailyMed SPL (single-label example):**

```bash
curl -fLO 'https://dailymed.nlm.nih.gov/dailymed/downloadzipfile.cfm?setId=0003458f-352a-46fa-9d99-230daa76ae29'
# XML: section code 34067-9 text + genericMedicine/name
```

**RxNorm prescribe (after unzip):**

```bash
curl -fLO 'https://download.nlm.nih.gov/rxnorm/RxNorm_full_prescribe_current.zip'
# Prescribe RXNREL: ingredient/clinical relationships only (no may_be_treated_by)
# For indication ontology pairs use licensed RxNorm_full_current.zip RXNREL instead
```

**PubChem names-only expansion:**

```bash
curl -fLO 'https://ftp.ncbi.nlm.nih.gov/pubchem/Compound/Extras/Drug-Names.tsv.gz'
# Columns: #synonym, Drug_name, PubChem_CID, URL
```

### Inferences

- **Keyword normalization** should run on **MEDI `STR`**, **ChEMBL `efo_term`**, **FAERS `drugindication`**, and **SIDER col 4/7** before merging with openFDA-derived pairs—sources use different casing and taxonomies.
- **ChEMBL API** needs a **User-Agent**; naked `curl` without `-A` returned empty bodies in one Nov 2026 attempt.

### Gaps

- **DrugCentral** pair SQL templates exist on the download site (`example_query.sql`) but were **not executed** here.

---

## Which licences allow a git repo to commit the extracted pairs?

### Takeaway

**Safest for public git:** derived **(keyword, generic_name)** pairs from **openFDA (CC0)** and **NLM DailyMed government SPL** (keyword extraction only, no prose), plus **RxNorm prescribable** relationship-derived pairs (**no licence** on subset). **MEDI** permits free download but **lacks explicit CC0**—commit **pairs** with **source tag and disclaimer**, not raw upstream prose. **SIDER MedDRA indication files** and **ChEMBL** require **CC BY-SA** compliance on **redistributed derivatives**. **DrugCentral** requires accepting **Creative Commons** terms on download. Do **not** commit **verbatim indication paragraphs**, **dosing**, or **administration** fields (project constraint).

### Cited Findings

| Source | Commit extracted (keyword, generic) pairs? | Basis |
| --- | --- | --- |
| **openFDA labels & FAERS** | **Yes** (preferred) | **CC0 1.0** — [openFDA licence](https://open.fda.gov/license/); third-party narrative carve-out argues for **pairs over prose** — see `research_notes/Symptom text drug suggestions/licensing.md` |
| **DailyMed SPL-derived pairs** | **Yes**, with NLM attribution; **no verbatim section essays** | U.S. government works + manufacturer SPL caveat — [NLM web policies](https://www.nlm.nih.gov/web_policies.html) |
| **RxNorm prescribable pairs** | **Yes** | “Does not require a license” — [prescribable doc](https://www.nlm.nih.gov/research/umls/rxnorm/docs/prescribe.html) |
| **MEDI / MEDI-C** | **Pairs likely OK**; document provenance; **no implied Vanderbilt/FDA endorsement** | Free academic download — [MEDI](https://www.vumc.org/wei-lab/medi); **not CC0** |
| **SIDER indication TSVs** | **Yes with CC BY-SA 4.0** obligations on distributed data | [SIDER download](http://sideeffects.embl.de/download/) |
| **ChEMBL indications** | **Yes with CC BY-SA 3.0** + ChEMBL version attribution | [ChEMBL FTP README](https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBLdb/latest/README) |
| **DrugCentral-derived pairs** | **Yes after accepting site licence** | [DrugCentral licence](https://drugcentral.org/privacy) |
| **PubChem name-only rows** | **Names yes** (NLM terms); pairs you derive yourself | [NLM download terms](https://www.nlm.nih.gov/databases/download/terms_and_conditions.html) |
| **Zenodo FAERS extract** | **Yes (CC0)** but small and third-party curated | [Zenodo 1436000](https://zenodo.org/records/1436000) |

### Inferences

- A **scaled search repo** can commit **multiple pair shards** keyed by `source=openfda_label|medi|sider|chembl|faers|rxnorm_rel` so consumers see **licence boundaries**.
- **Share-alike** sources (SIDER, ChEMBL) may require **separate files** or **LICENSE notices** if the repo is **MIT/Apache** elsewhere—legal review may be needed for **mixed-licence** monorepos.
- **Generic names** in pairs remain **USAN/public-domain style strings**; **brand strings** trigger **trademark** risk, not copyright — [CC0 deed](https://creativecommons.org/publicdomain/zero/1.0/).

### Gaps

- **MEDI** does not publish a **machine-readable licence URI**; reliance is on **free academic use** statements only.
- **Mixed-licence commit strategy** (single `pairs.tsv` vs per-source files) was **not** reviewed by counsel.

---

## Quick-fetch cheat sheet (additional sources only)

```bash
# Pair corpora
curl -fLO 'https://www.vumc.org/wei-lab/sites/default/files/public_files/MEDI-2_UMLS.csv'
curl -fLO 'https://www.vumc.org/wei-lab/sites/default/files/public_files/MEDI-C.csv'
curl -fLO 'https://sideeffects.embl.de/media/download/meddra_all_indications.tsv.gz'
curl -fLO 'https://sideeffects.embl.de/media/download/meddra_all_label_indications.tsv.gz'
curl -fLO 'https://sideeffects.embl.de/media/download/drug_names.tsv'
curl -fL -A 'Mozilla/5.0' -O 'https://www.ebi.ac.uk/chembl/api/data/drug_indication.json?limit=1000&offset=0'
curl -fLO 'https://download.nlm.nih.gov/rxnorm/RxNorm_full_prescribe_current.zip'

# Name expansion (no built-in indication pairs)
curl -fLO 'https://ftp.ncbi.nlm.nih.gov/pubchem/Compound/Extras/Drug-Names.tsv.gz'
curl -fLO 'https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBLdb/latest/chembl_37_sqlite.tar.gz'

# FAERS — use download.json to pull needed event partitions
curl -fL -o download.json 'https://api.fda.gov/download.json'
```