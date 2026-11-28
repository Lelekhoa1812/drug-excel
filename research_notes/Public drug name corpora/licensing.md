# Public drug name corpora — licensing and redistribution

Research cut-off: November 2026. Primary sources only; licence names and URLs quoted from official pages.

---

## What licence applies to each source?

### Takeaway

US FDA and NLM sources mostly use **public domain / CC0** or **NLM download terms** (no fee; attribution and redistribution conditions). **RxNorm full releases** require a **free UMLS Metathesaurus Licence Agreement** and may mix NLM public-domain fields with **SRL-restricted** third-party vocabularies. **WHO INN strings** are described as public property; **WHO publications and datasets** use **CC BY-NC-SA 3.0 IGO** or separate **data terms**. **EMA** keeps copyright but grants broad **commercial and non-commercial reproduction** with attribution. **PubChem** is aggregate: **per-record provenance licences** apply. **DrugBank** splits **CC0 Open Data** (names/vocabulary) from **CC BY-NC 4.0** academic dumps and **contractual Terms of Use** that restrict copying and resale.

### Cited Findings

| Source | Stated licence / terms | Official URL |
|--------|------------------------|--------------|
| **RxNorm** (full releases) | UMLS Metathesaurus Licence Agreement (free); NLM-created normalized names/codes (RXCUI, etc.) described as **U.S. government public domain**; proprietary source vocabularies per **Source Restriction Level (SRL)** §12 | [RxNorm Terms of Service](https://www.nlm.nih.gov/research/umls/rxnorm/docs/termsofservice.html), [UMLS Metathesaurus Licence Agreement](https://www.nlm.nih.gov/research/umls/knowledge_sources/metathesaurus/release/license_agreement.html) |
| **RxNorm API** (RxNav) | No licence for most endpoints; returns **SAB=RXNORM** content from NLM; `/proprietary` may expose restricted sources with UMLS API key | [RxNav Terms of Service](https://lhncbc.nlm.nih.gov/RxNav/TermsofService.html), [RxNorm API overview](https://lhncbc.nlm.nih.gov/RxNav/APIs/RxNormAPIs.html) |
| **openFDA** (all endpoints incl. NDC, Orange Book, drug label JSON) | **Creative Commons CC0 1.0 Universal** dedication for data unless otherwise noted; **Terms of Service** governs the API service | [openFDA Data Licensing](https://open.fda.gov/license/), [openFDA Terms of Service](https://open.fda.gov/terms/) |
| **DailyMed** (SPL bulk FTP) | **NLM Terms and Conditions** for FTP downloads (no royalties); **NLM Web Policies** on government vs third-party copyright | [NLM Terms and Conditions (FTP)](https://www.nlm.nih.gov/databases/download/terms_and_conditions.html), [NLM Web Policies — Copyright](https://www.nlm.nih.gov/web_policies.html) |
| **FDA Orange Book** (data files on fda.gov / via openFDA) | FDA site content **not copyrighted / public domain**; openFDA Orange Book JSON under **CC0** | [FDA Website Policies — Linking/Copying](https://www.fda.gov/about-fda/about-website/website-policies), [openFDA license](https://open.fda.gov/license/) |
| **FDA NDC Directory** | Same pattern: **public domain** on fda.gov; **CC0** via openFDA `drug/ndc` | [FDA Website Policies](https://www.fda.gov/about-fda/about-website/website-policies), [openFDA NDC API](https://open.fda.gov/apis/drug/ndc/) |
| **WHO INN** (recommended names as such) | INNs placed in **public domain**; may be used **without restriction** to identify substances | [WHO Guidance on INN](https://www.who.int/teams/health-product-and-policy-standards/inn/guidance-on-inn) |
| **WHO INN** (publications, cumulative lists, PDFs) | Most WHO publications: **CC BY-NC-SA 3.0 IGO**; separate **WHO Data Terms** for machine-readable datasets | [WHO Copyright/Licensing](https://www.who.int/about/policies/publishing/copyright), [WHO Data Terms and Conditions](https://www.who.int/about/policies/publishing/data-policy/terms-and-conditions) |
| **WHO INN Global Data Hub (INNHub)** | Restricted service; **non-commercial use only**; substantial reproduction requires **prior written authorization** | [INNHub Copyright Code of Conduct](https://extranet.who.int/tools/inn_global_data_hub/) |
| **EMA medicine tables / JSON** | © EMA; **may be reproduced/distributed** for commercial and non-commercial use if **EMA acknowledged in each copy** | [EMA Legal Notice](https://www.ema.europa.eu/en/about-us/about-website/legal-notice) |
| **PubChem** | **No single licence**; bulk download generally allowed; each **data contributor** may impose licences shown in provenance | [PubChem Downloads](https://pubchem.ncbi.nlm.nih.gov/docs/downloads), [NCBI Policies](https://www.ncbi.nlm.nih.gov/home/about/policies/) |
| **DrugBank Open Data** (Vocabulary, Structures) | **Creative Commons CC0 1.0** | [DrugBank Releases](https://go.drugbank.com/releases/latest) |
| **DrugBank** (academic XML/SDF bundles) | **Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)** | [DrugBank Releases](https://go.drugbank.com/releases/latest) |
| **DrugBank** (website / account) | **DrugBank Terms of Use** (OMx); academic downloads require **application/verification** | [DrugBank Terms of Use](https://go.drugbank.com/legal/terms_of_use) |

### Inferences

- Treat **openFDA drug/label** and **DailyMed SPL** as **different legal packaging** of similar underlying submissions: openFDA asserts **CC0** with a **third-party copyright carve-out**; DailyMed FTP follows **NLM terms** without resolving manufacturer copyright in label prose.
- **Orange Book** and **NDC** product fields (generic name, proprietary name, applicant, etc.) align with **U.S. government public domain** statements; **trademark** rights in brand names are **not** waived by CC0 (per CC0 considerations on [openFDA license](https://open.fda.gov/license/)).

### Gaps

- **DailyMed SPL label body text**: no official statement that manufacturer-submitted SPL prose is public domain. NLM disclaims advising on non-government copyright ([NLM Web Policies](https://www.nlm.nih.gov/web_policies.html)).
- **Orange Book data ZIP** on accessdata.fda.gov: no explicit CC0 deed on that download page; rights are inferred from [FDA Website Policies](https://www.fda.gov/about-fda/about-website/website-policies) and [openFDA](https://open.fda.gov/license/).
- **DrugBank** full Terms of Use text for academic redistribution in VCS was not fully retrieved (summary page only at [DrugBank Terms of Use](https://go.drugbank.com/legal/terms_of_use)).

---

## May a project store extracted generic and brand names in a git repository?

### Takeaway

**Generally yes** for **minimal name lists** drawn from **FDA CC0**, **FDA/NLM public domain**, **EMA with attribution file**, **WHO INN strings**, **RxNorm SAB=RXNORM / API-only NLM fields**, **DrugBank Open Data (CC0)**, and **PubChem records whose provenance shows permissive terms**—subject to attribution, endorsement, and source-specific bans on **raw vocabulary redistribution**. **Risk rises** when the git corpus includes **full RxNorm/UMLS releases**, **SRL 3/4 source strings**, **CC BY-NC material (WHO publications, DrugBank academic)**, or **PubChem rows tied to restrictive contributor licences**.

### Cited Findings

- **openFDA (CC0)**: copy, modify, distribute, commercial use allowed without permission ([openFDA Terms](https://open.fda.gov/terms/)).
- **FDA fda.gov**: contents **not copyrighted**; may be republished freely ([FDA Website Policies](https://www.fda.gov/about-fda/about-website/website-policies)).
- **NLM FTP (DailyMed, etc.)**: republish/redistribute allowed if attribution, no false endorsement, and **current data or conspicuous stale-data notice** ([NLM FTP Terms](https://www.nlm.nih.gov/databases/download/terms_and_conditions.html)).
- **EMA**: reproduce/distribute in any format if **EMA acknowledged in each copy** ([EMA Legal Notice](https://www.ema.europa.eu/en/about-us/about-website/legal-notice)).
- **WHO INN names**: use **without any restriction** to identify substances ([WHO INN Guidance](https://www.who.int/teams/health-product-and-policy-standards/inn/guidance-on-inn)).
- **RxNorm NLM fields**: public domain; may be **freely distributed and copied** with requested acknowledgement ([RxNorm Terms of Service](https://www.nlm.nih.gov/research/umls/rxnorm/docs/termsofservice.html)).
- **UMLS/RxNorm full release**: **prohibited** from distributing Metathesaurus or **subsets** except as integral part of apps not for vocabulary redistribution, or as allowed in §12 ([UMLS Licence Agreement §3](https://www.nlm.nih.gov/research/umls/knowledge_sources/metathesaurus/release/license_agreement.html)).
- **UMLS SRL Category 3**: excludes incorporation in **publicly accessible** systems **including the Internet** for material from those sources ([UMLS Licence §12.3](https://www.nlm.nih.gov/research/umls/knowledge_sources/metathesaurus/release/license_agreement.html)).
- **DrugBank Open Data (CC0)**: may be used freely including commercial ([DrugBank Releases](https://go.drugbank.com/releases/latest)).
- **DrugBank Terms of Use**: “Don’t copy, resell, or use DrugBank to build products without explicit permission and/or a commercial license” ([DrugBank Terms of Use](https://go.drugbank.com/legal/terms_of_use)) — conflicts with CC0 only if data is **not** from the labelled Open Data subset.
- **PubChem**: consult **per-source licence** in provenance before redistribution ([PubChem Downloads](https://pubchem.ncbi.nlm.nih.gov/docs/downloads)).

### Inferences

- A **public git repo** holding **only derived name pairs** (INN, USAN, RxNorm string, Orange Book ingredient, NDC proprietary name) with **SOURCE manifest and attribution** is aligned with **CC0 / public domain / EMA / INN** sources.
- Committing **entire RxNorm RRF tables** or **proprietary-vocabulary atoms** likely violates **UMLS §3** if the repo is a **vocabulary redistribution** rather than an application artifact.
- **CC BY-NC 4.0** DrugBank academic extracts in a **public repo used for commercial ML** likely violate **NonCommercial** unless project scope is strictly non-commercial research.

### Gaps

- UMLS licence does not mention **git** explicitly; whether a **training corpus repo** counts as “distribution of a subset” vs “integral part of an application” is **not defined** in the agreement — legal review advised for **public** repositories.

---

## May a project store full label text?

### Takeaway

**Unclear / high risk** for **verbatim SPL sections** (indications, dosage forms, clinical pharmacology, etc.) in a **committed corpus**, despite **permissive API/FTP terms**, because **multiple official sources state label content may be third-party copyrighted**. **Safer paths** for training: **store IDs and pointers** (SET ID, openFDA id, URL), **extract non-proprietary fields** FDA publishes as government data, or **rely on CC0 openFDA JSON** with documented **third-party carve-out** and counsel review.

### Cited Findings

- openFDA: data **generally CC0**, but **“Some data on openFDA may not be public domain, such as copies of copyrightable works made available to the FDA by private entities”**; rights may be **limited like fair use** ([openFDA Terms — Data Rights](https://open.fda.gov/terms/)).
- openFDA drug/label: labels are **manufacturer/distributor SPL submissions** reformatted to JSON ([Drug Labeling Overview](https://open.fda.gov/apis/drug/label/)).
- NLM Web Policies: **non-government** contributed content **may be protected**; user must determine restrictions ([NLM Web Policies — Copyright](https://www.nlm.nih.gov/web_policies.html)).
- NLM FTP Terms: allow **republish/redistribute raw data** with attribution and currency rules but **do not grant clearance** on embedded third-party copyright ([NLM FTP Terms](https://www.nlm.nih.gov/databases/download/terms_and_conditions.html)).
- DailyMed SPL bulk downloads are offered under same FTP regime ([DailyMed SPL Resources](https://dailymed.nlm.nih.gov/dailymed/spl-resources.cfm)).

### Conflicting text (quote)

1. **NLM**: “Works produced by the U.S. government are not subject to copyright protection in the United States. Any such works found on National Library of Medicine (NLM) Web sites may be freely used or reproduced without permission in the U.S.” ([NLM Web Policies](https://www.nlm.nih.gov/web_policies.html))
2. **openFDA**: “Some data on openFDA may not be public domain, such as **copies of copyrightable works** made available to the FDA by private entities.” ([openFDA Terms](https://open.fda.gov/terms/))

### Inferences

- **FDA regulatory metadata** in labels (e.g. structured codes) may be separable from **narrative label sections** written by sponsors; the corpus design should **not assume** all SPL text is CC0.
- For **local ML**, storing **section titles + drug names + codes** is lower risk than storing **full label narrative**.

### Gaps

- No FDA/NLM document found (November 2026) that **expressly licenses** bulk republication of **full SPL narrative** for **ML training** in a public repository.

---

## What attribution does each licence require?

### Takeaway

| Source | Required / requested attribution |
|--------|----------------------------------|
| **RxNorm / RxNav** | Requested product statement: *“This product uses publicly available data courtesy of the U.S. National Library of Medicine (NLM)…”* ([RxNorm ToS](https://www.nlm.nih.gov/research/umls/rxnorm/docs/termsofservice.html)); academic cite Nelson et al. 2011 |
| **UMLS** | Acknowledge NLM, year and version; **no endorsement** ([UMLS §10](https://www.nlm.nih.gov/research/umls/knowledge_sources/metathesaurus/release/license_agreement.html)) |
| **NLM FTP (DailyMed)** | **“Courtesy of the U.S. National Library of Medicine”** clearly and conspicuously ([NLM FTP Terms](https://www.nlm.nih.gov/databases/download/terms_and_conditions.html)) |
| **NLM public-domain works** | Requested: “Courtesy of the National Library of Medicine” or “Source: National Library of Medicine” ([NLM Web Policies](https://www.nlm.nih.gov/web_policies.html)) |
| **openFDA** | Attribution **not required** under CC0; **requested**: `Data provided by the U.S. Food and Drug Administration (https://open.fda.gov)` ([openFDA Terms](https://open.fda.gov/terms/)) |
| **FDA fda.gov** | Credit FDA **appreciated but not required** ([FDA Website Policies](https://www.fda.gov/about-fda/about-website/website-policies)) |
| **EMA** | **EMA must be acknowledged as source in each copy** of material ([EMA Legal Notice](https://www.ema.europa.eu/en/about-us/about-website/legal-notice)) |
| **WHO INN strings** | No attribution rule on **INN as public property** ([WHO INN Guidance](https://www.who.int/teams/health-product-and-policy-standards/inn/guidance-on-inn)) |
| **WHO CC BY-NC-SA 3.0 IGO** | Cite title, place, year, licence ([WHO Copyright](https://www.who.int/about/policies/publishing/copyright)) |
| **WHO Datasets** | `WHO, title of dataset, year, date of access, [country acknowledgement if applicable]` ([WHO Data Terms](https://www.who.int/about/policies/publishing/data-policy/terms-and-conditions)) |
| **PubChem** | NCBI disclaimer/copyright notice **evident to users**; cite per [PubChem Citation Guidelines](https://pubchem.ncbi.nlm.nih.gov/docs/citation-guidelines) |
| **DrugBank CC BY-NC 4.0** | Attribution per CC BY-NC 4.0; cite DrugBank in publications ([DrugBank Releases](https://go.drugbank.com/releases/latest)) |
| **DrugBank CC0 Open Data** | CC0 has no attribution requirement (moral rights/patent carve-outs per deed) |

### Inferences

- A corpus `SOURCES.md` should map **each shard** to the **strictest** attribution in that row (EMA “each copy” is stricter than FDA “appreciated”).

### Gaps

- None material for listed sources.

---

## Which sources are U.S. government works or otherwise public domain?

### Takeaway

**Clear U.S. government / public domain (for government-authored portions):** NLM-created **RxNorm normalization**, **NLM site government works**, **FDA fda.gov** pages and **openFDA CC0 datasets** (to extent of federal dedication), **Orange Book/NDC directory fields** as FDA-published government data. **Public domain by policy (not U.S. gov):** **WHO INN recommended names** as global public property. **Not public domain:** **EMA** (© EMA), **WHO publications** (CC BY-NC-SA 3.0 IGO copyright retained), **DrugBank** database (except **CC0 Open Data** subset), **most PubChem contributor content** (varies).

### Cited Findings

- RxNorm NLM-created names/codes: **public domain** as U.S. government work ([RxNorm ToS](https://www.nlm.nih.gov/research/umls/rxnorm/docs/termsofservice.html)).
- NLM: U.S. government works **not subject to copyright** in the U.S. ([NLM Web Policies](https://www.nlm.nih.gov/web_policies.html)).
- FDA: site contents **not copyrighted**; **public domain** ([FDA Website Policies](https://www.fda.gov/about-fda/about-website/website-policies)).
- openFDA: **CC0 1.0 Universal** dedication ([openFDA license](https://open.fda.gov/license/)).
- WHO INN: **public domain / public property** ([WHO INN Guidance](https://www.who.int/teams/health-product-and-policy-standards/inn/guidance-on-inn)).
- NCBI: information **created by or for the U.S. government** on NCBI site is **public domain**; **PubChem** explicitly includes **contributor-copyrighted** material ([NCBI Policies](https://www.ncbi.nlm.nih.gov/home/about/policies/)).

### Inferences

- **Brand names** remain **trademarks** even when listing text is public domain.

### Gaps

- **Manufacturer SPL narrative** in DailyMed: may be **non-government work**; status **unclear** without per-label determination.

---

## Which sources forbid redistribution or require registration?

### Takeaway

| Source | Registration / access gate | Redistribution restrictions |
|--------|---------------------------|-----------------------------|
| **RxNorm full download** | **Free UMLS licence + UTS account** required ([RxNorm ToS](https://www.nlm.nih.gov/research/umls/rxnorm/docs/termsofservice.html)) | **No distribution of UMLS subsets** except narrow exceptions ([UMLS §3](https://www.nlm.nih.gov/research/umls/knowledge_sources/metathesaurus/release/license_agreement.html)); **SRL 3** bans public Internet redistribution of some vocabularies ([§12.3](https://www.nlm.nih.gov/research/umls/knowledge_sources/metathesaurus/release/license_agreement.html)) |
| **RxNorm API** | No licence for most calls; **UTS API key** for higher limits / restricted sources ([RxNav ToS](https://lhncbc.nlm.nih.gov/RxNav/TermsofService.html)) | API use ≠ raw file redistribution |
| **openFDA** | **API key** required (free); signing up agrees to ToS ([Authentication](https://open.fda.gov/apis/authentication/)) | **No prohibition** on data redistribution under CC0 (service rate limits apply) |
| **DailyMed FTP** | FTP download acceptance of NLM terms | **Redistribution allowed** with attribution + currency/stale notice ([NLM FTP Terms](https://www.nlm.nih.gov/databases/download/terms_and_conditions.html)) |
| **Orange Book / NDC files** | No registration for public downloads | **No federal redistribution ban** stated ([FDA Website Policies](https://www.fda.gov/about-fda/about-website/website-policies)) |
| **WHO INN lists (web/PDF)** | Open download for recommended lists (e.g. [INN RL 95](https://www.who.int/publications/m/item/inn-rl-95)) | **INNHub**: substantial reproduction needs **written authorization**; **non-commercial only** ([INNHub](https://extranet.who.int/tools/inn_global_data_hub/)) |
| **WHO datasets** | Agree to data terms by use ([WHO Data Terms](https://www.who.int/about/policies/publishing/data-policy/terms-and-conditions)) | **Must not sell** datasets; NC/endorsement limits |
| **EMA JSON/tables** | No API key | **Broad redistribution permitted** with attribution ([EMA Legal Notice](https://www.ema.europa.eu/en/about-us/about-website/legal-notice)) |
| **PubChem bulk** | No account for many FTP dumps | Some contributor sets **no bulk download** ([PubChem Downloads](https://pubchem.ncbi.nlm.nih.gov/docs/downloads)) |
| **DrugBank** | **Academic verification**; downloads **temporarily paused** (2026) ([Releases](https://go.drugbank.com/releases/latest)) | **Terms of Use** restrict copying/resale; **Open Data CC0** is exception; **academic CC BY-NC** forbids commercial use |

### Inferences

- **Lowest-friction name sources for a public git corpus (November 2026):** Orange Book / NDC via openFDA or FDA files, WHO INN guidance names, EMA medicine tables (with attribution), DrugBank **Open Data** vocabulary CSV when downloads resume, RxNorm API–derived **RXNORM** strings (not full RRF dump).

### Gaps

- **GMDN** fields inside some openFDA device-related data require **GMDN Agency licence** for certain commercial/AI uses ([openFDA license — GMDN](https://open.fda.gov/license/)) — out of scope for drug names but noted for mixed corpora.

---

## Practical split: name lists vs full label text

### Takeaway

| Corpus layer | Suggested sources (licence summary) | Store in git? | Train locally? |
|--------------|-------------------------------------|---------------|----------------|
| **Generic / INN / active ingredient names** | WHO INN (public property), Orange Book, NDC, EMA tables, RxNorm RXNORM atoms, DrugBank Open Vocabulary (CC0) | **Yes**, with `SOURCES.md` attributions | **Yes**, subject to NC marks (WHO pub extracts, DrugBank academic) |
| **Brand / proprietary names** | Same FDA/EMA/RxNorm sources; mind **trademarks** | **Yes** for factual listings | **Yes** |
| **Structured regulatory metadata** | NDC, RxCUI, application numbers, SPL set IDs | **Yes** | **Yes** |
| **Full SPL label sections** | DailyMed XML, openFDA `drug/label` | **Defer** until copyright resolved | **Defer** or use **on-demand API** with legal review |

### Cited Findings

- openFDA third-party copyright carve-out ([openFDA Terms](https://open.fda.gov/terms/)).
- RxNorm split: NLM public domain vs proprietary SRL sources ([RxNorm ToS](https://www.nlm.nih.gov/research/umls/rxnorm/docs/termsofservice.html)).
- DrugBank pricing table: **“Model training: None”** on Academic tier; **“By agreement”** on Commercial ([DrugBank Pricing](https://go.drugbank.com/pricing/)).

### Inferences

- A **two-tier repo layout** (`names/` vs `labels/` with labels **gitignored** or **LFS + private**) matches official uncertainty on label prose.

### Gaps

- Project-specific **commercial vs academic** intent affects **CC BY-NC** and **WHO NC** sources.

---

## Source index (official licence URLs)

1. RxNorm Terms of Service — https://www.nlm.nih.gov/research/umls/rxnorm/docs/termsofservice.html  
2. UMLS Metathesaurus Licence Agreement — https://www.nlm.nih.gov/research/umls/knowledge_sources/metathesaurus/release/license_agreement.html  
3. RxNav Terms of Service — https://lhncbc.nlm.nih.gov/RxNav/TermsofService.html  
4. openFDA Data Licensing (CC0 1.0) — https://open.fda.gov/license/  
5. openFDA Terms of Service — https://open.fda.gov/terms/  
6. NLM FTP Terms and Conditions — https://www.nlm.nih.gov/databases/download/terms_and_conditions.html  
7. NLM Web Policies — https://www.nlm.nih.gov/web_policies.html  
8. FDA Website Policies — https://www.fda.gov/about-fda/about-website/website-policies  
9. DailyMed SPL Resources — https://dailymed.nlm.nih.gov/dailymed/spl-resources.cfm  
10. EMA Legal Notice — https://www.ema.europa.eu/en/about-us/about-website/legal-notice  
11. WHO INN Guidance — https://www.who.int/teams/health-product-and-policy-standards/inn/guidance-on-inn  
12. WHO Copyright — https://www.who.int/about/policies/publishing/copyright  
13. WHO Data Terms — https://www.who.int/about/policies/publishing/data-policy/terms-and-conditions  
14. INNHub Code of Conduct — https://extranet.who.int/tools/inn_global_data_hub/  
15. PubChem Downloads — https://pubchem.ncbi.nlm.nih.gov/docs/downloads  
16. NCBI Policies — https://www.ncbi.nlm.nih.gov/home/about/policies/  
17. DrugBank Releases — https://go.drugbank.com/releases/latest  
18. DrugBank Terms of Use — https://go.drugbank.com/legal/terms_of_use  

---

*Not legal advice. NLM and FDA state they do not provide legal advice on copyright ([RxNorm ToS](https://www.nlm.nih.gov/research/umls/rxnorm/docs/termsofservice.html), [NLM FTP Terms](https://www.nlm.nih.gov/databases/download/terms_and_conditions.html)).*