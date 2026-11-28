# Public drug name corpora

**Catalog research date:** 28 November 2026 (Australia). Counts below come from files or pages opened on that date unless noted as older.

---

## Which public sources publish generic names, brand names, and identifiers at scale?

### Takeaway
US FDA/NLM sources (openFDA bulk JSON, FDA NDC text, RxNorm prescribe, DailyMed SPL, Orange Book, NSDE) are the best curl-friendly corpora for English generic and brand strings plus NDC/RxCUI/UNII. PubChem `Drug-Names.tsv.gz` and the EU-wide PubChem synonym dumps add chemical-level aliases. WHO publishes INN lists as publications, not flat bulk files. DrugBank open vocabulary downloads were paused as of June 2026.

### Cited Findings

#### Master catalog (verified bulk URLs, November 2026)

| Source | Role | Curl URL (Nov 2026) | Format | Update cadence | API key / license |
| --- | --- | --- | --- | --- | --- |
| **openFDA download index** | Manifest for all FDA JSON bulk parts | `https://api.fda.gov/download.json` | JSON | Per-endpoint export dates in manifest | No API key for bulk files — [Downloads](https://open.fda.gov/apis/downloads/) |
| **openFDA NDC Directory** | Finished product listings; trade + generic + NDC + harmonized IDs | `https://download.open.fda.gov/drug/ndc/drug-ndc-0001-of-0001.json.zip` | JSON in zip | Daily (`export_date` 2026-11-27 in manifest) | No key — [NDC overview](https://open.fda.gov/apis/drug/ndc/) |
| **FDA NDC Directory (native)** | Same underlying listings; tab files | `https://www.accessdata.fda.gov/cder/ndctext.zip` (also `ndcxls.zip`) | Tab-separated `product.txt` + `package.txt` in zip | Daily (zip `last-modified` 2026-11-27) | No key — [NDC Directory](https://www.fda.gov/drugs/drug-approvals-and-databases/national-drug-code-directory) |
| **openFDA Orange Book** | Approved products; ingredients + brand | `https://download.open.fda.gov/drug/orangebook/drug-orangebook-0001-of-0001.json.zip` | JSON in zip | Monthly openFDA; FDA zip updated monthly — [Orange Book data files](https://www.fda.gov/drugs/drug-approvals-and-databases/orange-book-data-files) |
| **FDA Orange Book (native)** | Tilde-delimited products/patents/exclusivity | `https://www.fda.gov/media/76860/download` → `EOBZIP_2026_10.zip` | `products.txt` ~-delimited ASCII | Monthly (`content-disposition` filename 2026-11-13) | No key |
| **openFDA Drugs@FDA** | Application-level products; active ingredients | `https://download.open.fda.gov/drug/drugsfda/drug-drugsfda-0001-of-0001.json.zip` | JSON in zip | Daily Mon–Fri — [Drugs@FDA](https://open.fda.gov/apis/drug/drugsfda/) | No key |
| **openFDA drug labeling** | SPL labels; `openfda.brand_name`, `generic_name`, `substance_name` | 14 parts, e.g. `https://download.open.fda.gov/drug/label/drug-label-0001-of-0014.json.zip` (see manifest) | JSON in zip | Weekly — [Drug labeling](https://open.fda.gov/apis/drug/label/) | No key |
| **FDA NSDE** | SPL-derived marketed product names + NDC11 | `https://download.open.fda.gov/Comprehensive_NDC_SPL_Data_Elements_File.zip` | CSV | Daily — [NSDE](https://www.fda.gov/industry/structured-product-labeling-resources/nsde) | No key |
| **RxNorm Current Prescribable** | Normalized US drug/ingredient atoms (RXNORM + MTHSPL) | `https://download.nlm.nih.gov/rxnorm/RxNorm_full_prescribe_current.zip` (dated: `.../RxNorm_full_prescribe_11022026.zip`) | Pipe-delimited RRF in zip, UTF-8 | Monthly + weekly — [RxNorm files](https://www.nlm.nih.gov/research/umls/rxnorm/docs/rxnormfiles.html) | **No UMLS license** for prescribe subset — [Prescribable doc](https://www.nlm.nih.gov/research/umls/rxnorm/docs/prescribe.html) |
| **RxNorm full monthly** | All sources (FDB, VA, etc.) | `https://download.nlm.nih.gov/umls/kss/rxnorm/RxNorm_full_current.zip` | RRF zip | Monthly | **UTS account + UMLS license** — [RxNorm overview](https://www.nlm.nih.gov/research/umls/rxnorm/overview.html) |
| **DailyMed SPL bulk** | Full label XML (names inside SPL) | Multi-part HTTPS under [Download all drug labels](https://dailymed.nlm.nih.gov/dailymed/spl-resources-all-drug-labels.cfm); periodic example: `https://dailymed-data.nlm.nih.gov/public-release-files/dm_spl_monthly_update_oct2026.zip` | SPL XML in zip | Daily / weekly / monthly options on page | No key |
| **DailyMed RxNorm mappings** | Set ID ↔ RxNorm | `https://dailymed-data.nlm.nih.gov/public-release-files/rxnorm_mappings.zip` | Zip (page says 1 file) | Updated with SPL (Nov 27 2026 on page) — [Mapping files](https://dailymed.nlm.nih.gov/dailymed/spl-resources-all-mapping-files.cfm) | No key |
| **EMA medicines table** | EU centralised brand + INN/active substance | `https://www.ema.europa.eu/en/documents/report/medicines-output-medicines-report_en.xlsx` | XLSX | Overnight — [Download medicine data](https://www.ema.europa.eu/en/medicines/download-medicine-data) | No key |
| **PubChem Drug-Names** | DailyMed-active-ingredient-focused synonym list | `https://ftp.ncbi.nlm.nih.gov/pubchem/Compound/Extras/Drug-Names.tsv.gz` | TSV.gz | Regenerated with Compound updates — [README-Extras](https://ftp.ncbi.nlm.nih.gov/pubchem/Compound/Extras/README-Extras) | No key |
| **PubChem CID-Synonym-filtered** | All structure-consistent CID ↔ names | `https://ftp.ncbi.nlm.nih.gov/pubchem/Compound/Extras/CID-Synonym-filtered.gz` | gzip text (CID\\tname) | ~daily on FTP (2026-11-19) — [Extras index](https://ftp.ncbi.nlm.nih.gov/pubchem/Compound/Extras/) | No key |
| **WHO INN** | Global nonproprietary names | **No public bulk CSV/TSV**; list publications on [INN lists](https://www.who.int/teams/health-product-and-policy-standards/inn/inn-lists) | PDF/HTML publications | Twice yearly recommended lists — [INN schemas](https://www.who.int/teams/health-product-and-policy-standards/inn/inn-schemas) | INN Global Data Hub restricted — [INNHub](https://extranet.who.int/tools/inn_global_data_hub/) |
| **DrugBank Open Data** | Vocabulary CSV + structures SDF | Listed at [releases/latest](https://go.drugbank.com/releases/latest) but download links show **Temporarily unavailable** (v5.1.22, 2026-06-27) | CSV / SDF (CC0 open subset) | N/A while paused | Academic/full sets need account; NC license on full DB |
| **NHS dm+d (UK)** | UK medicine descriptions | Via [NHS TRUD](https://isd.digital.nhs.uk/trud/users/guest/filters/0/home) subscription (release 11.3.0, 23 Nov 2026) | XML in zip | Weekly — [dm+d release](https://www.nhsbsa.nhs.uk/pharmacies-gp-practices-and-appliance-contractors/nhs-dictionary-medicines-and-devices-dmd/release-dmd-files) | Free TRUD account; OGL on subscribe |

#### Scale sources (by corpus type)

- **US finished products (largest trade/generic strings):** FDA `product.txt` / openFDA NDC / NSDE / DailyMed SPL. — counts below.
- **US normalized nomenclature:** RxNorm prescribe `RXNCONSO.RRF` (`STR` + `TTY` + `SAB`). — [Technical doc §12.4](https://www.nlm.nih.gov/research/umls/rxnorm/docs/techdoc.html).
- **US approval reference (ingredient + trade, no NDC):** Orange Book `products.txt` or openFDA Orange Book JSON.
- **Global chemical synonyms (not drug-only):** PubChem `CID-Synonym-filtered.gz`; drug-focused subset `Drug-Names.tsv.gz`.
- **EU centrally authorised brands + INN:** EMA medicines XLSX.
- **Global INN (substance level):** WHO cumulative list (>8,000 INNs stated) via publications only — [INN schemas](https://www.who.int/teams/health-product-and-policy-standards/inn/inn-schemas).

### Inferences

- For a **character-level name model** focused on US prescribing labels, combine **RxNorm prescribe** (normalized strings + term types) with **openFDA NDC** or **NDC `product.txt`** (proprietary + nonproprietary columns) and optionally **Orange Book** for additional approved product trade names.
- **PubChem `Drug-Names.tsv.gz`** is a compact bridge from drug strings to CIDs; **CID-Synonym-filtered** is far larger and mixes drugs with general chemicals.
- Use **`https://download.nlm.nih.gov/rxnorm/`** for prescribe zips; the parallel path under `.../umls/kss/rxnorm/RxNorm_full_prescribe_*.zip` redirected to UTS login on 28 Nov 2026 (full monthly zips at that path still use UTS for licensed full RxNorm).

### Gaps

- **Distinct generic vs brand counts for full RxNorm `RXNCONSO`** (all atoms): full prescribe zip parse did not complete in time; cite **active concept counts by term type** from November 2026 prescribe release notes instead.
- **Distinct synonym count** in `CID-Synonym-filtered.gz` (~1.0 GB compressed): not computed here.
- **EMA JSON bulk URL** for medicines: documented on [EMA JSON page](https://www.ema.europa.eu/en/about-us/about-website/download-website-data-json-data-format) but direct `.json` file URL was not extracted from HTML in this pass.
- **WHO cumulative INN machine-readable bulk**: no open download located; only PDF list publications and restricted INNHub.

---

## What are the exact download URLs, formats, and update cadence?

### Takeaway
Prefer `curl -L -O` on the table URLs above. openFDA publishes a single manifest (`download.json`) with `export_date`, `records`, and partition URLs. FDA-native zips use tab or tilde delimiters; RxNorm uses UTF-8 pipe RRF.

### Cited Findings

- openFDA bulk files are **zipped JSON** matching API shape; some endpoints split into many parts; re-download all parts on each update — [Downloads](https://open.fda.gov/apis/downloads/).
- Manifest snapshot (opened 2026-11-28): **NDC** 138,803 records; **Orange Book** 48,990; **Drugs@FDA** 29,491; **drug label** 265,130 (14 parts); all `export_date` **2026-11-27** — `https://api.fda.gov/download.json`.
- FDA NDC text zip contains **`product.txt`** (product-level) and **`package.txt`** (NDC package rows) — opened `ndctext.zip` 2026-11-28.
- Orange Book FDA zip served as **`EOBZIP_2026_10.zip`** with `products.txt`, `patent.txt`, `exclusivity.txt` — `https://www.fda.gov/media/76860/download`.
- RxNorm prescribe monthly **2026-11-02** file name on files page: `RxNorm_full_prescribe_11022026.zip`; generic alias `RxNorm_full_prescribe_current.zip` at `download.nlm.nih.gov/rxnorm/` returned HTTP 200 — [RxNorm files](https://www.nlm.nih.gov/research/umls/rxnorm/docs/rxnormfiles.html).
- RxNorm RRF files are **pipe-delimited UTF-8** — [RxNorm files](https://www.nlm.nih.gov/research/umls/rxnorm/docs/rxnormfiles.html).
- DailyMed periodic monthly pattern on live page: `dm_spl_monthly_update_<monYYYY>.zip` (e.g. `oct2026`); weekly pattern example `dm_spl_weekly_update_111626_112026.zip` — [All drug labels](https://dailymed.nlm.nih.gov/dailymed/spl-resources-all-drug-labels.cfm).
- PubChem extras format: **`Drug-Names.tsv.gz`** columns `#synonym`, `Drug_name`, `PubChem_CID`, `URL` — [README-Extras](https://ftp.ncbi.nlm.nih.gov/pubchem/Compound/Extras/README-Extras).
- EMA medicines XLSX returned HTTP 200 on 2026-11-28 — `https://www.ema.europa.eu/en/documents/report/medicines-output-medicines-report_en.xlsx`.

### Inferences

- Automate updates with `curl -sfL https://api.fda.gov/download.json` and filter `results.drug.*.partitions[].file`.
- For RxNorm prescribe, pin dated zips (`RxNorm_full_prescribe_YYYYMMDD.zip`) rather than `current` in production pipelines.

### Gaps

- DailyMed **full release** is dozens of multi-GB parts; URL list changes when parts are re-split — scrape [spl-resources-all-drug-labels](https://dailymed.nlm.nih.gov/dailymed/spl-resources-all-drug-labels.cfm) at fetch time.

---

## How many records exist, and which fields hold generic, brand, and synonyms?

### Takeaway
Record counts are endpoint-specific (NDC rows ≠ Orange Book rows ≠ RxNorm atoms). Use the column/JSON field map below; distinct name counts were computed from downloaded files where noted.

### Cited Findings

#### Record counts (from opened data or official counters)

| Source | Records (28 Nov 2026) | Distinct generic-like | Distinct brand-like | Notes |
| --- | ---: | ---: | ---: | --- |
| openFDA NDC JSON | 138,803 | 19,136 `generic_name` | 40,464 `brand_name` | Parsed bulk JSON |
| FDA NDC `product.txt` | 117,094 rows | 15,909 `NONPROPRIETARYNAME`; 10,163 `SUBSTANCENAME` | 37,316 `PROPRIETARYNAME` | Parsed `ndctext.zip` |
| openFDA Orange Book JSON | 48,990 product rows | 2,386 `active_ingredients[].name` | 7,647 `brand_name` | Parsed bulk JSON |
| FDA Orange Book `products.txt` | 48,990 rows | 2,764 ingredient strings | 7,647 trade names | `EOBZIP_2026_10.zip` |
| openFDA Drugs@FDA | 29,491 applications | 2,926 active ingredient names | 8,420 `products[].brand_name` | Parsed bulk JSON |
| FDA NSDE CSV | 673,891 rows (incl. header) | unknown (no separate generic column) | 121,164 `Proprietary Name` | Parsed NSDE zip |
| openFDA drug label | 265,130 labels | use `openfda.generic_name`, `openfda.substance_name` | `openfda.brand_name` | Manifest total only |
| PubChem Drug-Names | 92,519 data lines (92,520 lines incl. header) | `Drug_name` + `#synonym` | same file | `wc -l` on gzip |
| EMA medicines XLSX | 2,765 data rows (2,774 sheet rows − 9 metadata/header rows) | `International non-proprietary name (INN) / common name`, `Active substance` | `Name of medicine` | Parsed XLSX XML 2026-11-28 |
| RxNorm prescribe (Nov 2026) | **Active concepts by TTY** (not all atoms) | 5,886 active **IN** (ingredient) | 4,141 active **BN** (brand name) | [Prescribe release notes 2026-11-02](https://www.nlm.nih.gov/research/umls/rxnorm/docs/2026/rxnorm_releasenotes_prescribe_11022026.html) |

#### Canonical field map

| Source | Generic / ingredient | Brand / trade | Synonyms / aliases | Identifiers |
| --- | --- | --- | --- | --- |
| **NDC `product.txt`** | `NONPROPRIETARYNAME`, `SUBSTANCENAME` | `PROPRIETARYNAME`, `PROPRIETARYNAMESUFFIX` | — | `PRODUCTNDC`, `APPLICATIONNUMBER` |
| **openFDA NDC JSON** | `generic_name`; ingredients in `active_ingredients[].name` | `brand_name`, `brand_name_base` | — | `product_ndc`, `openfda.rxcui`, `openfda.unii`, `openfda.spl_set_id` |
| **Orange Book `products.txt`** | `Ingredient` | `Trade Name` | — | `Appl_No`, `Product_No` |
| **openFDA Orange Book** | `active_ingredients[].name` | `brand_name` | — | `application_number`, `product_number` |
| **Drugs@FDA JSON** | `products[].active_ingredients[].name` | `products[].brand_name` | — | `application_number` |
| **openFDA label JSON** | `openfda.generic_name`, `openfda.substance_name` | `openfda.brand_name` | label sections (narrative) | `openfda.product_ndc`, `openfda.rxcui`, `set_id` |
| **NSDE CSV** | — (proprietary only in opened columns) | `Proprietary Name` | — | `Item Code`, `NDC11`, `Application Number or Monograph ID` |
| **RxNorm `RXNCONSO.RRF`** | `STR` where `TTY=IN` (ingredient), `MIN`, `PIN` | `STR` where `TTY=BN` | other `STR` rows / `SAB=MTHSPL` | `RXCUI`, `RXAUI`, `CODE` |
| **PubChem Drug-Names** | `Drug_name` | often same row | `#synonym` | `PubChem_CID` |
| **PubChem CID-Synonym** | name column | name column | multiple rows per CID | CID |
| **EMA XLSX** | `International non-proprietary name (INN) / common name`, `Active substance` | `Name of medicine` | — | `EMA product number` |

- RxNorm term types **IN** = ingredient, **BN** = brand name, **SCD/SBD** = clinical drug (generic/branded) strings with strength/dose form — [Overview](https://www.nlm.nih.gov/research/umls/rxnorm/overview.html), [Technical doc §12.4](https://www.nlm.nih.gov/research/umls/rxnorm/docs/techdoc.html).
- DailyMed human Rx full release parts sum to **55,207** SPL files across six `dm_spl_release_human_rx_part*.zip` (file counts on page, 26 Nov 2026) — [Download all drug labels](https://dailymed.nlm.nih.gov/dailymed/spl-resources-all-drug-labels.cfm).

### Inferences

- **`SUBSTANCENAME` vs `NONPROPRIETARYNAME`** in NDC can differ (salt form, formatting); for generic token models, dedupe rules matter.
- Orange Book and openFDA Orange Book JSON agree on **48,990** product rows and **7,647** distinct trade names in Nov 2026 extract.

### Gaps

- **Distinct `STR` values** in RxNorm prescribe `RXNCONSO.RRF` (all TTYs) not counted here.
- **NSDE** has no dedicated nonproprietary column in the CSV header opened; generic text may require joining SPL or NDC sources.

---

## Which sources download without an API key?

### Takeaway
All listed FDA openFDA bulk files, FDA NDC/Orange Book/NSDE zips, RxNorm **prescribable** zips at `download.nlm.nih.gov/rxnorm/`, DailyMed public-release zips, PubChem FTP extras, and EMA medicines XLSX work without API keys in this research. Full RxNorm monthly, UTS-automated downloads, NHS TRUD, and DrugBank require accounts; DrugBank open files were unavailable.

### Cited Findings

- openFDA bulk: “download manually” / `download.json` — no API key mentioned — [Downloads](https://open.fda.gov/apis/downloads/).
- openFDA live API: rate limits apply; still no API key in public docs for standard queries — [NDC overview](https://open.fda.gov/apis/drug/ndc/).
- RxNorm prescribe subset: “does not require a license” — [Prescribable content](https://www.nlm.nih.gov/research/umls/rxnorm/docs/prescribe.html); full RxNorm requires UTS account — [Overview](https://www.nlm.nih.gov/research/umls/rxnorm/overview.html).
- UTS Download API requires `apiKey` for licensed releases — [Automating downloads](https://documentation.uts.nlm.nih.gov/automating-downloads.html).
- PubChem bulk: prefer FTP; REST limited to 5 req/s — [PUG REST](https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest).
- EMA download page: bulk tables, no auth stated — [Download medicine data](https://www.ema.europa.eu/en/medicines/download-medicine-data).
- DrugBank: all academic and open downloads **temporarily paused** — [DrugBank 5.1.22 releases](https://go.drugbank.com/releases/latest).
- NHS dm+d: TRUD account + subscription acceptance — [TRUD home](https://isd.digital.nhs.uk/trud/users/guest/filters/0/home).

### Inferences

- **No-key pipeline:** `download.json` → NDC + Orange Book + label JSON + RxNorm prescribe + PubChem Drug-Names.
- **Account-gated pipeline:** RxNorm full (commercial source strings), dm+d, DrugBank (when restored), WHO INNHub.

### Gaps

- Whether future RxNorm prescribe zips remain at unauthenticated `download.nlm.nih.gov/rxnorm/` vs UTS-only paths should be re-checked on each monthly release.

---

## What character set and typical name length do these names use?

### Takeaway
US listing corpora are overwhelmingly ASCII Latin letters, digits, spaces, and punctuation (median name length ~18 characters on NDC columns). RxNorm and PubChem declare UTF-8; non-ASCII is rare in US proprietary fields but possible in PubChem IUPAC and international sources.

### Cited Findings

- RxNorm release files: **Unicode UTF-8** — [RxNorm files](https://www.nlm.nih.gov/research/umls/rxnorm/docs/rxnormfiles.html).
- PubChem **CID-IUPAC.gz**: names may contain **UTF-8** characters — [README-Extras](https://ftp.ncbi.nlm.nih.gov/pubchem/Compound/Extras/README-Extras).
- NDC `product.txt` length stats (117,094 rows, computed 2026-11-28):

  | Field | Median chars | 95th %ile | Max | Non-ASCII rows |
  | --- | ---: | ---: | ---: | ---: |
  | `PROPRIETARYNAME` | 18 | 50 | 367 | 28 |
  | `NONPROPRIETARYNAME` | 18 | 63 | 512 | 0 |
  | `SUBSTANCENAME` | 18 | 73 | 2560 | 0 |

- Orange Book and FDA delimited files are **ASCII** text — [Orange Book data files](https://www.fda.gov/drugs/drug-approvals-and-databases/orange-book-data-files).
- WHO INN publications include **Latin, English, French, Spanish, Arabic, Chinese, Russian** names in cumulative list layout — [INN guidance PDF](https://cdn.who.int/media/docs/default-source/international-nonproprietary-names-%28inn%29/who-pharm-s-nom-1570.pdf) (document date 2017; layout still referenced on [INN schemas](https://www.who.int/teams/health-product-and-policy-standards/inn/inn-schemas)).

### Inferences

- A character model vocabulary of **ASCII + limited UTF-8** covers most US FDA/NLM bulk extracts; add UTF-8 if training on PubChem IUPAC or multilingual WHO/EMA fields.
- Long tails (max 512–2560) are often multi-ingredient or semicolon-separated strings — normalization before character modeling is advisable.

### Gaps

- Length distributions for RxNorm `STR`, PubChem `Drug-Names`, and SPL-derived titles were not computed here.

---

## Quick-fetch cheat sheet (copy-paste)

```bash
# Manifest
curl -fL -o download.json https://api.fda.gov/download.json

# Core US bulk extracts
curl -fL -O https://download.open.fda.gov/drug/ndc/drug-ndc-0001-of-0001.json.zip
curl -fL -O https://www.accessdata.fda.gov/cder/ndctext.zip
curl -fL -O https://download.open.fda.gov/drug/orangebook/drug-orangebook-0001-of-0001.json.zip
curl -fL -O https://www.fda.gov/media/76860/download
curl -fL -O https://download.nlm.nih.gov/rxnorm/RxNorm_full_prescribe_current.zip
curl -fL -O https://ftp.ncbi.nlm.nih.gov/pubchem/Compound/Extras/Drug-Names.tsv.gz
curl -fL -O https://www.ema.europa.eu/en/documents/report/medicines-output-medicines-report_en.xlsx
```