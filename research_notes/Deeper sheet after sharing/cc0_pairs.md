# CC0 keyword-to-generic-name pairs (openFDA drug labels)

**Pair schema:** `keyword` | `generic_name` | `count`  
**Name join path:** `openfda.generic_name[]` and/or `openfda.substance_name[]` on same label record  
**Licence baseline:** openFDA drug-label bulk/API — **CC0 1.0 Universal** ([openFDA license](https://open.fda.gov/license/)); SPL dataset metadata **Public Domain and CC0** ([openFDA SPL](https://open.fda.gov/data/spl/)); third-party SPL prose carve-out — [openFDA Terms](https://open.fda.gov/terms/)  
**Field semantics primary source:** [openFDA `druglabel.yaml`](https://open.fda.gov/fields/druglabel.yaml)  
**As of:** November 2026

---

## Allowed fields (after all project exclusions)

| field_path | licence | pair role |
| --- | --- | --- |
| `indications_and_usage` | CC0 1.0 (openFDA) | keyword source (Rx; in use) |
| `purpose` | CC0 1.0 (openFDA) | keyword source (OTC; in use) |
| `openfda.generic_name` | CC0 1.0 (openFDA) | name side |
| `openfda.substance_name` | CC0 1.0 (openFDA) | name side |

**No additional openFDA label text field is both indication-positive and allowed under November 2026 constraints.**

---

## Which openFDA drug-label fields are CC0 and indication-like, other than indications_and_usage and purpose?

### Takeaway
Every top-level SPL string field in the drug-label JSON inherits openFDA **CC0 1.0** distribution; only **`spl_unclassified_section`** (+ `_table`) is a remaining schema-defined section that can hold indication-shaped SPL prose. All other CC0 fields that mention symptoms or “indications” are consult/contraindication/population-limitation sections, not approved-use statements.

### Cited Findings

**CC0 applies to the drug-label endpoint as a whole**

- openFDA content/data/documentation: **CC0 1.0 Universal** — [openFDA license](https://open.fda.gov/license/)
- Drug-label SPL data page: **License: Public Domain and CC0** — [openFDA SPL](https://open.fda.gov/data/spl/)
- Carve-out: copies of copyrightable works from private entities may not be public domain; may be marked — [openFDA Terms](https://open.fda.gov/terms/)

**Indication-like CC0 fields (excluding `indications_and_usage`, `purpose`)**

| field_path | openFDA schema intent | indication-like? |
| --- | --- | --- |
| `spl_unclassified_section` | Information not classified into other fields; ~40% prevalence (2009–2014 cohort per schema note) | **Sometimes** (orphan indication/purpose text) — [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |
| `spl_unclassified_section_table` | same content, table encoding | same |
| `ask_doctor` | Consult physician for **existing conditions or symptoms** before use; warnings when consumer should not use until consulted | **Symptom vocabulary, wrong frame** (pre-use consult) — [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |
| `ask_doctor_table` | same | same |
| `ask_doctor_or_pharmacist` | Consult for drug/drug or drug/food **interactions** | **No** (interaction consult) — [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |
| `ask_doctor_or_pharmacist_table` | same | same |
| `pediatric_use` | Limitations on **pediatric indications**, monitoring, hazards | **No** (population limits/hazards) — [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |
| `pediatric_use_table` | same | same |
| `geriatric_use` | Limitations on **geriatric indications**, monitoring, hazards | **No** — [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |
| `geriatric_use_table` | same | same |
| `information_for_patients` | Safe/effective use, driving, concomitant substances | **No** (precautions) — [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |
| `information_for_patients_table` | same | same |
| `spl_patient_package_insert` | PPI patient-use text | **No** (instructions/precautions) — [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |
| `instructions_for_use` | Safe handling/use | **No** — [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |
| `description` | Product identity, ingredients, **pharmacologic class** | **No** (identity/class, not uses) — [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |
| `health_claim` | Schema: “Documentation forthcoming.” | **Unknown / sparse** — [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |
| `openfda.pharm_class_epc` | Established pharmacologic class tied to an **approved indication** of the moiety (e.g. `Thiazide Diuretic [EPC]`) | **Class label, not lay symptom keyword** — [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |

### Inferences

- **`spl_unclassified_section`** is the only non-excluded, CC0, SPL section that may add **new** keyword co-occurrences beyond `indications_and_usage` / `purpose`; content is uncontrolled (dose, warnings, duplicate indication prose).
- Project constraint **do not mine `ask_doctor`** removes the only other high-coverage OTC field that lists symptom words beside a product.

### Gaps

- No November 2026 full-bulk prevalence counts for `spl_unclassified_section` vs `purpose` on the project’s 265,130-record export.
- CC0 dedication does not resolve manufacturer copyright on SPL prose; pairs store keywords only, not sentences.

---

## Which of those fields are the wrong polarity (warnings, do_not_use, stop_use, contraindications, dosage) and must be excluded?

### Takeaway
OTC **Drug Facts** negative-polarity sections and Rx **contraindication / warning / dose** sections are CC0 on the platform but must **not** feed keyword→generic_name pairs (contraindication, stop, avoidance, overdose, or dosing signal).

### Cited Findings

| field_path | polarity | schema basis |
| --- | --- | --- |
| `do_not_use`, `do_not_use_table` | contraindication / do not use | [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |
| `stop_use`, `stop_use_table` | discontinue; consult physician | [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |
| `when_using`, `when_using_table` | side effects / avoid while using | [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |
| `contraindications`, `contraindications_table` | should not be used; risk outweighs benefit | [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |
| `warnings`, `warnings_table` | Rx warnings (incl. serious/cautionary) | [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |
| `boxed_warning`, `boxed_warning_table` | serious contraindications/warnings | [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |
| `dosage_and_administration`, `dosage_and_administration_table` | dose/regimen/administration | [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |
| `dosage_forms_and_strengths`, `dosage_forms_and_strengths_table` | forms/strengths (dose-like tokens) | [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |
| `overdosage`, `overdosage_table` | overdose management | [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |
| `ask_doctor`, `ask_doctor_table` | consult before use if symptoms/conditions | [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |
| `adverse_reactions`, `adverse_reactions_table` | undesirable effects | [druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml) |

**Also exclude (project policy; same CC0 licence, wrong signal or dose/synthesis leakage):**

| field_path | reason |
| --- | --- |
| `clinical_pharmacology`, `clinical_pharmacology_table` | mechanism/pharmacology narrative |
| `drug_interactions`, `drug_interactions_table` | interaction avoidance |
| `pregnancy`, `pregnancy_table`, `pregnancy_or_breast_feeding`, `teratogenic_effects`, `labor_and_delivery`, `nursing_mothers` | pregnancy/lactation risk |
| `spl_product_data_elements` | strengths/composition tokens |
| `package_label_principal_display_panel` | branding/carton text |
| `active_ingredient`, `inactive_ingredient` | ingredient lists (name tokens, not symptom vocabulary) |

### Inferences

- Wrong-polarity sections can share symptom **nouns** with indication sections; mining them inflates **false-positive** keyword→name edges unless polarity is inverted (out of scope).
- **Dose fields** violate product constraint (no dosing in corpus).

### Gaps

- OTC vs Rx field coverage not re-measured on full bulk in this pass.

---

## Is there any CC0 source other than openFDA labels that pairs a lay symptom word with a generic name without share-alike or non-commercial terms?

### Takeaway
**No authoritative primary source** besides **openFDA drug-label bulk** (SPL sections + harmonized names) meets **CC0 / U.S. government work without SA/NC** for lay symptom keyword ↔ generic name pairs. FAERS is CC0 but is **out of scope** for this product; curated corpora are **SA and/or NC**; RxNorm prescribe subset has **no indication relationship file**; re-parsing DailyMed SPL does not add new licence signal.

### Cited Findings — out of scope (licence confirmation)

| source | licence | lay symptom ↔ generic? |
| --- | --- | --- |
| **MEDI** | **CC BY-NC-SA 3.0** — [VUMC MEDI](https://www.vumc.org/cpm/medi) | pre-built indication strings + drug names |
| **SIDER** (MedDRA indication TSVs) | **CC BY-SA 4.0** on MedDRA-mapped downloads — [SIDER download](http://sideeffects.embl.de/download/) | MedDRA/label indication concepts + STITCH→name |
| **ChEMBL** | **CC BY-SA 3.0** — [ChEMBL licensing](https://chembl.github.io/chembl-licensing/) | `drug_indication` disease terms + molecules |
| **DrugBank** | **Terms of Use** (academic/non-commercial; redistribution/derivative restrictions) — [DrugBank Terms](https://trust.drugbank.com/drugbank-trust-center/terms-of-use) | indications in proprietary DB |
| **openFDA FAERS** | **CC0** — [openFDA FAERS](https://open.fda.gov/data/faers/) | `patient.drug.drugindication` + optional `openfda.generic_name` (reporter-entered, unvalidated) |

**CC0 / gov adjacent — names or duplicate SPL, not new pair corpora**

| source | licence | symptom keyword ↔ generic? |
| --- | --- | --- |
| **DailyMed SPL XML** | NLM: U.S. gov works + third-party SPL; not openFDA CC0 page | **Same SPL indication text** as openFDA if LOINC sections parsed — [DailyMed About](https://dailymed.nlm.nih.gov/dailymed/about-dailymed.cfm) |
| **RxNorm Current Prescribable** | **No licensing restrictions** (gov work) — [RxNorm prescribe](https://www.nlm.nih.gov/research/umls/rxnorm/docs/prescribe.html) | **No** `may_be_treated_by` in prescribe `RXNREL` bundle |
| **openFDA NDC / Orange Book / drugsfda** | CC0 — [openFDA license](https://open.fda.gov/license/) | product/ingredient names only |
| **Third-party Kaggle “CC0” drug CSVs** | uploader-declared CC0 | often compiled from Drugs.com/Lexicomp-style pages — **not FDA primary** |

### Inferences

- **FAERS** + Zenodo FAERS indication extracts are CC0 on metadata but **semantics ≠ label indication mining** and are **excluded by project constraint**.
- **Full RxNorm/UMLS** may contain `may_be_treated_by` edges; **UMLS licence** required — not CC0.

### Gaps

- No exhaustive scan of all Zenodo CC0 pharmaceutical pair dumps (November 2026).
- Kaggle CC0 datasets may still embed **non-CC0 upstream text**; not audited field-by-field here.

---

## Product reference — excluded sources (do not commit)

| source | reason |
| --- | --- |
| MEDI | CC BY-NC-SA 3.0 |
| SIDER indication files | CC BY-SA 4.0 (+ MedDRA) |
| ChEMBL `drug_indication` | CC BY-SA 3.0 |
| DrugBank | proprietary Terms |
| openFDA FAERS `patient.drug.drugindication` | project exclusion; reporter text |
| `ask_doctor`, `ask_doctor_table` | project exclusion; consult polarity |

---

## Product reference — pair output

**Commit shape (example rows, illustrative counts):**

```
keyword	generic_name	count
headache	ibuprofen	142
cough	dextromethorphan	89
```

**Provenance tags (recommended):** `field_path` ∈ `{indications_and_usage, purpose}` only unless policy explicitly extends to `spl_unclassified_section`.