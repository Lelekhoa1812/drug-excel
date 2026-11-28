# Symptom text drug suggestions — licensing

**Research objective:** Decide what a public git repository may commit when it stores symptom keywords paired with generic drug names derived from FDA Structured Product Labeling (SPL), and how the product must disclaim medical use.

**Scope note:** This is a research memo from official publisher terms, not legal advice. Where FDA applies **Creative Commons CC0 1.0 Universal** to openFDA while also warning that **private submissions may retain third-party copyright**, both statements are quoted and the commit decision is split by data type.

**Licence names and official URLs (current as accessed November 2026):**

| Publisher | Licence / policy name | Official URL |
|-----------|----------------------|--------------|
| FDA (openFDA data) | **CC0 1.0 Universal** dedication (public domain where allowed) | https://open.fda.gov/license/ ; https://open.fda.gov/terms/ |
| FDA (www.fda.gov pages) | Public domain (no copyright **unless otherwise noted**) | https://www.fda.gov/about-fda/about-website/website-policies |
| NLM (site-wide) | U.S. government works not copyrighted in the U.S.; third-party content may be copyrighted | https://www.nlm.nih.gov/web_policies.html |
| NLM (bulk data FTP) | **National Library of Medicine Terms and Conditions** (attribution + no implied endorsement) | https://www.nlm.nih.gov/databases/download/terms_and_conditions.html |
| openFDA SPL dataset page | Listed as **“Public Domain and CC0”** | https://open.fda.gov/data/spl/ |

---

## What do openFDA and NLM say about copyright in label indication text versus structured name fields?

### Takeaway

openFDA treats **platform content, data, documentation, and code** as **CC0 / public domain** with a **carve-out for “copies of copyrightable works made available to the FDA by private entities”**—which fits manufacturer-submitted SPL **narrative sections** such as `indications_and_usage`. **Structured name fields** (`generic_name`, `brand_name`) are short factual identifiers; **USAN/generic nonproprietary names are in the public domain** and **brand names implicate trademarks**, not copyright in the name string itself. NLM mirrors the federal public-domain rule for **government-produced** pages but states that **manufacturer-contributed labeling on DailyMed is not reviewed by NLM** and that **users must determine copyright** for non-government material.

### Cited Findings

- openFDA **Terms of Service**: “Unless otherwise noted, the content, data, documentation, code, and related materials on openFDA is public domain and made available with a **Creative Commons CC0 1.0 Universal** dedication.” — [openFDA Terms of Service](https://open.fda.gov/terms/)
- openFDA **same page (carve-out)**: “Some data on openFDA may not be public domain, such as **copies of copyrightable works made available to the FDA by private entities**. FDA may make these works available under the **fair use** provision of the Copyright Act or as a result of regulatory directives. Therefore, your rights to use those works may be similarly limited.” — [openFDA Terms of Service](https://open.fda.gov/terms/)
- openFDA **Data Licensing**: Under **CC0**, “FDA has dedicated the work to the public domain… You can copy, modify, distribute and perform the work, even for commercial purposes, all without asking permission”; **CC0 does not affect patent or trademark rights**; “you should **not imply endorsement** by the author or the affirmer.” — [openFDA Data Licensing](https://open.fda.gov/license/)
- openFDA **SPL dataset** metadata lists licence: **“Public Domain and CC0.”** — [openFDA Structured Product Labeling](https://open.fda.gov/data/spl/)
- openFDA **drug label API**: Data come from **manufacturer/distributor SPL submissions**; sections include **`indications_and_usage`** (narrative statements of indications) and OTC **`purpose`**; openFDA **annotates and converts to JSON**. — [Drug Labeling API overview](https://open.fda.gov/apis/drug/label/)
- openFDA **field schema**: **`generic_name`** = “Generic name(s) of the drug product” (structured, exact match field); **`indications_and_usage`** = narrative “statement of each of the drug product’s indications for use… relief of symptoms…” (non-exact text array). — [Drug labeling searchable fields](https://open.fda.gov/fields/druglabel.yaml)
- FDA **website policies**: “Unless otherwise noted, the contents of the FDA website (www.fda.gov)—both text and graphics—are **not copyrighted**. They are in the **public domain** and may be republished… **Credit to FDA as the source is appreciated but not required.**” — [FDA Website Policies](https://www.fda.gov/about-fda/about-website/website-policies)
- NLM **Copyright (web policies)**: “Works produced by the U.S. government are **not subject to copyright protection in the United States**” on NLM sites; “When using NLM Web sites, you may encounter… content contributed by or licensed from **private individuals, companies, or organizations** that may be protected by U.S. and international copyright laws.” “**It is your responsibility** to determine and satisfy copyright or other use restrictions when using materials that are not in the public domain. **NLM cannot guarantee the copyright status** for any item.” — [NLM Web Policies](https://www.nlm.nih.gov/web_policies.html)
- DailyMed **About**: Labeling is **“submitted to the Food and Drug Administration (FDA) by companies”**; NLM provides DailyMed; **NLM does not review any SPL content prior to publication.** — [DailyMed About](https://dailymed.nlm.nih.gov/dailymed/about-dailymed.cfm)
- FDA **prescription labeling FAQ**: Prescribing Information is **“Proposed by the drug company, reviewed by the FDA, and, if acceptable, approved by the FDA.”** — [FDA FAQ on prescription labeling](https://www.fda.gov/drugs/fdas-labeling-resources-human-prescription-drugs/frequently-asked-questions-about-labeling-prescription-medicines)
- **USAN (generic nonproprietary names)**: “By definition, **nonproprietary names are entirely in the public domain and are not subject to trademark rights**.” — [AMA USAN naming guidelines](https://www.ama-assn.org/about/united-states-adopted-names-usan/united-states-adopted-names-naming-guidelines)

### Inferences

- **Structured `generic_name` values** align with public-domain nonproprietary naming policy and are **not the same licensing object** as full **`indications_and_usage` paragraphs** copied from manufacturer SPL prose.
- **Indication section text** is company-drafted labeling content distributed through FDA/NLM infrastructure; **openFDA CC0 applies to FDA’s openFDA offering** but **explicitly warns rights may be limited** for private entity works—so **narrative indication sentences are higher legal risk to republish verbatim** than derived factual extractions.
- **openFDA’s JSON conversion** is government-created structure around submitted text; committing **only derived keyword ↔ generic_name pairs** is farther from republishing the **copyright-sensitive narrative** than committing **full indication strings**.

### Gaps

- No **FDA or NLM primary-source statement** was found that definitively says “manufacturer SPL indication prose is/is not copyrighted” in a single sentence; the **openFDA third-party carve-out** is the controlling FDA primary language.
- **Fair use** limits for verbatim SPL redistribution in a public dataset are **not quantified** in FDA terms (only referenced). **Counsel review** may still be needed for large-scale verbatim indication archiving.

---

## May a project commit pairs of (symptom keyword, generic name) when the keyword was found inside an indication field?

### Takeaway

**Under publisher terms, committing normalized (symptom keyword, generic name) pairs is materially safer than committing indication paragraphs**, especially when generic names are **USAN/public-domain strings**, keywords are **ordinary medical terms** (not copied creative prose), and the repo **does not store doses, administration, or synthesis-related sections** (project constraint). Attribution should follow openFDA/NLM guidance, and the product must **not imply FDA/NLM endorsement**. Trademark risk remains for **brand names** if those are included (CC0 does not clear trademarks).

### Cited Findings

- openFDA allows **copy, modify, distribute** of openFDA data under **CC0 1.0 Universal**, with third-party copyright caveat above. — [openFDA Terms](https://open.fda.gov/terms/) ; [openFDA License](https://open.fda.gov/license/)
- **Generic names** in openFDA are a dedicated structured field distinct from narrative indications. — [druglabel.yaml `generic_name`](https://open.fda.gov/fields/druglabel.yaml)
- **USAN / nonproprietary names** are **public domain**. — [AMA USAN guidelines](https://www.ama-assn.org/about/united-states-adopted-names-usan/united-states-adopted-names-naming-guidelines)
- **CC0**: “In no way are the **patent or trademark rights** of any person affected by CC0.” — [CC0 1.0 deed](https://creativecommons.org/publicdomain/zero/1.0/)
- NLM: Users must resolve copyright for **non-government** material; government attribution language is for **NLM government works**. — [NLM Web Policies](https://www.nlm.nih.gov/web_policies.html)

### Inferences

- A **keyword** such as “headache” extracted from an indication section is a **term/concept label**, not a reproduction of the full creative expression of the indication section; pairing it with a **public-domain generic name** functions as a **factual index** similar in spirit to openFDA’s own field decomposition (separate `generic_name` vs `indications_and_usage`).
- **Provenance metadata** in git (e.g., SPL set id, openFDA download date, mapping method) supports transparency and aligns with FDA’s preference that copiers **track currency** of label-derived information. — [FDA Website Policies on copying](https://www.fda.gov/about-fda/about-website/website-policies)
- Prefer **`generic_name` only** (not `brand_name`) in committed pairs unless trademark compliance is explicitly handled.

### Gaps

- FDA terms do **not** explicitly bless “derived keyword extracts” as a category; inference is from **CC0 + separation of fields + public-domain generic names**, not a direct rule on ML extraction.
- **Database copyright** (selection/arrangement of pairs) in non-U.S. jurisdictions is **not addressed** in FDA/NLM policies.

---

## May a project commit the indication sentence itself?

### Takeaway

**Committing full indication sentences (verbatim SPL / `indications_and_usage` text) is the highest-risk option.** openFDA’s **CC0** dedication conflicts in practice with its **third-party copyright carve-out** for material submitted by private entities; NLM places **user responsibility** on determining rights for non-government works; DailyMed content is **manufacturer-submitted** and **not verified by FDA/NLM for posting purposes**. A public repo **may still rely on CC0 for openFDA-json copies** for many government-ported datasets, but **verbatim manufacturer labeling prose is exactly what the carve-out describes**.

### Cited Findings

- openFDA **third-party carve-out** (quoted in section 1). — [open.FDA Terms](https://open.fda.gov/terms/)
- openFDA drug label **Disclaimer**: Labeling is **“the most recent drug listing information companies have submitted**… content has **neither been altered nor verified by FDA**”; may not match currently distributed or approved labeling. — [Drug Labeling API](https://open.fda.gov/apis/drug/label/)
- **FDA Online Label Repository** (labels.fda.gov): Same disclaimer pattern—company-submitted listing information under **21 CFR part 207**, reformatted for reading, **not verified by FDA**. — [FDA Online Label Repository](https://labels.fda.gov/)
- NLM: **Private contributed content may be copyright protected**; user must determine restrictions. — [NLM Web Policies](https://www.nlm.nih.gov/web_policies.html)
- DailyMed: **“In use” labeling** is company-submitted; **NLM does not review SPL content prior to publication.** — [DailyMed About](https://dailymed.nlm.nih.gov/dailymed/about-dailymed.cfm)
- Contrast—MedlinePlus **ASHP drug monographs** are **explicitly copyrighted** third-party text (not SPL); NLM says do not reproduce without permission—illustrates NLM’s treatment of **non-government drug writeups** vs federal pages. — [MedlinePlus using content](https://medlineplus.gov/about/using/usingcontent/) ; [MedlinePlus drug information page](https://medlineplus.gov/druginformation.html)

### Inferences

- **If the repo goal is to minimize licensing conflict**, store **keywords + generic_name + optional SPL set id / openFDA id**, not **full indication paragraphs**.
- **If verbatim sentences are required** for auditability, consider **storing a stable pointer** (SPL document id, openFDA URL, DailyMed link) and fetching text at runtime, plus **legal review** for redistribution.
- **Do not commit** `dosage_and_administration`, `how_supplied`, or other sections implicated by the user constraint—those fields exist in the same SPL corpus ([druglabel.yaml](https://open.fda.gov/fields/druglabel.yaml)) but are out of product scope.

### Gaps

- Whether **short excerpts** (one sentence) vs **full indication section** changes outcome under fair use is **not specified** in FDA/NLM terms.

---

## What attribution is required?

### Takeaway

**Attribution is requested or administratively required depending on channel, but wording differs.** openFDA: **not required** but **credit requested** with a specific example line. FDA.gov: **credit appreciated, not required**. NLM web policies: **acknowledge NLM** for government works on NLM sites. NLM **bulk data Terms and Conditions**: **must** acknowledge NLM and **must not imply endorsement**. **CC0** adds: do **not imply endorsement** by FDA as affirmer.

### Cited Findings

- openFDA **Attribution**: “While **not required**, when using content, data… from openFDA in your own work, we ask that proper credit be given. An example citation is provided below: **Data provided by the U.S. Food and Drug Administration (https://open.fda.gov)**” — [openFDA Terms](https://open.fda.gov/terms/)
- FDA **Website Policies**: “Credit to the U.S. Food and Drug Administration as the source is **appreciated but not required**”; if copying, FDA **strongly recommends** date copied + link to source. — [FDA Website Policies](https://www.fda.gov/about-fda/about-website/website-policies)
- NLM **Copyright**: For government works on NLM sites, “Please acknowledge NLM as the source… **‘Courtesy of the National Library of Medicine’** or **‘Source: National Library of Medicine.’**” — [NLM Web Policies](https://www.nlm.nih.gov/web_policies.html)
- NLM **Data Distribution Terms**: Users agree to “**acknowledge NLM as the source**” with phrase **“Courtesy of the U.S. National Library of Medicine”** in a clear and conspicuous manner, and **“not indicate or imply that NLM has endorsed** its products/services/applications.” — [NLM Terms and Conditions](https://www.nlm.nih.gov/databases/download/terms_and_conditions.html)
- **CC0**: “When using or citing the work, you should **not imply endorsement** by the author or the affirmer.” — [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
- openFDA **License**: Same non-endorsement under CC0 considerations. — [openFDA License](https://open.fda.gov/license/)

### Inferences

For a public git repo and app, a practical **minimum** that satisfies the strictest applicable terms:

1. `DATA_SOURCE.md` or README: “Derived from openFDA drug labeling (SPL). **Data provided by the U.S. Food and Drug Administration (https://open.fda.gov)**. Structured Product Labeling via **DailyMed / National Library of Medicine**. **Courtesy of the U.S. National Library of Medicine.**”
2. State **date of extract** and **openFDA/SPL release** used (aligns with FDA copy guidance on currency).
3. Prominent **“Not endorsed by FDA or NLM”** (satisfies CC0 + NLM FTP terms).

### Gaps

- If data are **only** pulled via openFDA API (not NLM FTP), NLM FTP “must acknowledge” clause may be **arguably inapplicable**—but DailyMed/SPL provenance still makes NLM courtesy text **good practice** given NLM’s copyright framing of DailyMed as an NLM service hosting company submissions.

---

## What must the product say so a user does not read a name suggestion as a diagnosis, a dose, or an instruction to take a drug?

### Takeaway

FDA and NLM **do not provide app-specific UI copy**, but their **medical disclaimers** consistently state: information is **not a substitute for professional advice**, **not verified** or **not current** for labeling-derived databases, and **does not constitute medical advice**. A product should **mirror that posture in plain language**, state that listings are **label-derived associations not diagnoses**, **include no dosing or use instructions**, and tell users to **consult a qualified health professional** before treatment decisions. FDA also warns that **out-of-date label information can have serious public health consequences** when reused offline.

### Cited Findings

- FDA **Website Policies — Website Content**: “The health and medical information on our website is **not intended to take the place of advice or treatment from healthcare professionals**.” — [FDA Website Policies](https://www.fda.gov/about-fda/about-website/website-policies)
- FDA **Website Policies — copying**: Copying FDA docs without tracking updates “can lead to **serious public health consequences**” if advice is not up to date; recommends **date copied + link to source**. — [FDA Website Policies](https://www.fda.gov/about-fda/about-website/website-policies)
- openFDA **drug label API Disclaimer** (substance): Company-submitted listing information; **not altered nor verified by FDA**; may not match approved or distributed labeling; OTC monograph / unapproved product caveats. — [Drug Labeling API](https://open.fda.gov/apis/drug/label/)
- NLM **Medical Information disclaimer**: “It is **not the intention of NLM to provide specific medical advice**, but rather to provide users with information to better understand health and disease. **NLM urges you to consult with a qualified health professional** for diagnosis and for answers to your personal medical questions.” — [NLM Web Policies](https://www.nlm.nih.gov/web_policies.html)
- NLM **Endorsement**: “NLM **does not endorse or recommend any commercial products**, processes, or services.” — [NLM Web Policies](https://www.nlm.nih.gov/web_policies.html)
- FDA **Online Label Repository disclaimer** (parallel to openFDA on listing vs approval). — [labels.fda.gov](https://labels.fda.gov/)
- openFDA **CC0**: Do **not imply FDA endorsement**. — [openFDA License](https://open.fda.gov/license/)

### Inferences

Recommended **user-facing disclaimer elements** (synthesized from FDA/NLM language, editable by counsel):

1. **Not medical advice:** “This tool does not provide medical advice, diagnosis, or treatment.” (aligns with NLM Medical Information disclaimer.)
2. **Not instructing use:** “A drug name shown for a symptom is **not a recommendation to take** that drug. **Do not use this app for dosing or how to take medicines.**”
3. **Label-derived, may be stale:** “Associations come from **FDA-registered drug labeling submitted by manufacturers** and may be **incomplete, out of date, or not verified by FDA.**” (openFDA / labels.fda.gov disclaimers.)
4. **Professional care:** “**Ask a doctor, pharmacist, or other qualified health professional** about symptoms and medicines.” (FDA Website Content + NLM Medical Information.)
5. **No government endorsement:** “**Not affiliated with, endorsed, or sponsored by** FDA, NIH, or NLM.” (CC0 + NLM endorsement disclaimer.)
6. **Emergency:** Standard care line for urgent symptoms (not sourced to FDA; common practice gap—see Gaps).

**UI behavior** (non-legal but supports intent): show **generic names only** by default; link out to **DailyMed or openFDA** for official labeling; **never display** dosage/administration fields per project constraint.

### Gaps

- FDA **CDS Software** guidance ([January 2026 guidance page](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/clinical-decision-support-software)) regulates **device vs non-device CDS** but does **not** replace copyright terms and may matter for **regulatory classification** if the product suggests treatments—**not researched to conclusion** here beyond noting CDS risk is separate from **copyright/commit policy**.

---

## Git repository commit decision (synthesis)

| Artifact | Commit? | Basis |
|----------|---------|--------|
| `(symptom_keyword, generic_name)` pairs + provenance ids | **Yes — preferred** | **CC0 1.0** openFDA; public-domain generic names; minimal reproduction of manufacturer prose; avoids narrative carve-out surface |
| Normalized keyword list only | **Yes** | Facts/ordinary terms; not SPL prose |
| Verbatim `indications_and_usage` / `purpose` sentences or paragraphs | **Risky — avoid unless counsel approves** | openFDA **third-party copyright** warning; manufacturer-drafted SPL; NLM **user responsibility** for non-government works |
| `brand_name` in committed data | **Caution** | **Trademark** not cleared by **CC0** ([openFDA License](https://open.fda.gov/license/)) |
| Doses, administration, synthesis-adjacent sections | **No (project constraint + safety)** | Out of scope; higher harm if misread as instructions |

**Suggested repo files:** `LICENSE-DATA.md` citing **CC0 1.0 Universal** for openFDA-sourced structured data; `NOTICE` with FDA + NLM attribution strings above; `DISCLAIMER.md` with medical/endorsement language; `DATA_PROVENANCE.md` with download date and API version.

**Conflicting terms (quoted both):**

- **CC0 dedication:** “You can copy, modify, distribute… all without asking permission.” — [openFDA Terms](https://open.fda.gov/terms/)
- **Third-party limit:** “Some data on openFDA may not be public domain, such as **copies of copyrightable works made available to the FDA by private entities**… your rights to use those works may be similarly limited.” — [openFDA Terms](https://open.fda.gov/terms/)

**Resolution for this project:** Treat **CC0** as governing **openFDA’s dataset distribution and structured fields**; treat **verbatim indication prose** as falling under the **third-party warning** unless and until **legal review** says otherwise. Prefer **derived keyword + generic_name** commits.