# Scaled drug search design — Prompt sheet

Research scope: visual patterns for a high-quality **single-query / single-answer** search screen, mapped to what Excel can format on one **Prompt** worksheet. Product intent: symptom sentence in → one primary **generic drug-name spelling** out, plus short confidence and a plain-language boundary (not diagnosis, dose, or treatment). Australian English for user-facing sentences. Current workbook behaviour is described from `src/export.py` (`sheet_front`) and `README.md` as of November 2026.

---

## What typography, spacing, colour, and hierarchy do high-quality search pages use?

### Takeaway

Strong search screens put **one query control** at the top, use **near-black body text on white or very light grey**, reserve **colour for links and focus—not for the answer**, and present **one primary result block** with **smaller, quieter secondary text** (counts, disclaimers, metadata). Type scales cluster around **16–19px regular** for input and body, with **one larger step** for the answer itself.

### Cited Findings

- GOV.UK body and search input use **19px / weight 400**, with **line height ~25–28px** on the type scale; secondary body uses the **16px** step (`govuk-body-s`). — [GOV.UK type scale](https://design-system.service.gov.uk/styles/type-scale/)
- GOV.UK functional colours: primary text **`#0b0c0c`**, secondary text **`#484949`**, page/body background **`#ffffff`**, template/surface tint **`#f4f8fb`**, input border **`#0b0c0c`**, neutral border **`#cecece`**, brand link **`#1a65a6`**, focus ring **`#ffdd00`** (focus only, not decoration). — [GOV.UK colour](https://design-system.service.gov.uk/styles/colour/)
- Measured GOV.UK homepage search combobox: **~580×50px**, **white** fill, **no shadow**, **6px padding**, **19px** input type; submit uses brand blue, not the input field. — [GOV.UK design measurements (aggregator)](https://oh-my-design.kr/design-systems/govuk)
- GOV.UK search UX: autocomplete stays **subordinate** (max **5** suggestions, keywords in **bold**, content **pushes down** rather than overlaying); on results pages, **results count is deliberately less prominent** so the list stays scannable. — [Inside GOV.UK search refresh](https://insidegovuk.blog.gov.uk/2024/12/12/making-it-quicker-and-easier-to-search-on-gov-uk/)
- Material 3 search bar: container **56dp** tall, **full** corner radius (pill), **Body Large** for hint and typed text (**16pt / 400 / 24pt line height**), hint uses **on-surface-variant**, input uses **on-surface**, bar sits on **surface-container-high** (tonal elevation, not a warning colour). — [M3 Search tokens](https://tokencatalog.dev/md3/components/search); [M3 Search guidelines](https://m3.material.io/components/search/guidelines)
- Google **featured snippet** pattern (single-answer queries): a **visually distinct card at the top**, **answer content before** source title/link, supporting metadata **quieter** than the answer; historically reduced green URLs to **grey breadcrumbs** to de-emphasise chrome. — [Google featured snippets help](https://support.google.com/websearch/answer/9351707?hl=en); [ACM SERP evolution analysis](https://dl.acm.org/doi/fullHtml/10.1145/3576840.3578320)
- Nielsen Norman Group: featured snippets are a **card excerpt** answering the query; users exhibit **non-linear “pinball” scanning** when many SERP features compete—**one clear primary block** reduces cognitive load. — [NN/G key SERP features](https://www.nngroup.com/articles/key-serp-features/)

### Inferences

- For this product, hierarchy should be: **(1)** short prompt label → **(2)** query field → **(3)** single result string → **(4)** one-line confidence → **(5)** multi-line disclaimer in secondary colour. Avoid a third competing “hero” (e.g. both per-letter tiles **and** a large concatenated name).
- Spacing rhythm from GOV.UK (multiples of **5px**) maps cleanly to Excel row heights in **points** (1 pt ≈ 1.33 px at 96 DPI): e.g. **20 / 25 / 30 / 40 / 50 pt** rows read as calm vertical rhythm.
- **Do not use success green or warning yellow** for the main input/result states; those colours read as **clinical proceed / caution** in health contexts. Prefer **neutral ink + white** for input and result, like GOV.UK search and M3 “on-surface”.

### Gaps

- Google does not publish a single canonical “search results type scale” document comparable to GOV.UK/M3; snippet typography is inferred from SERP archaeology and help pages, not a live spec sheet.
- GOV.UK **GDS Transport** is not available in Excel; mapping must use **Calibri / Arial / Segoe UI** (see next section).

---

## Which of those choices can Excel do, and which cannot?

### Takeaway

Excel can reproduce **hierarchy, hex fills, borders, row heights, column widths, merged cells, wrap, alignment, and hidden gridlines** well enough for a calm search screen. It **cannot** reproduce **custom web fonts, shadows, focus rings, rounded pill inputs, icons, or real interactive components**; those need simplification or omission.

### Cited Findings

- Workbook supports **16 million colours (24-bit)**, **row height 0–409 points** (default **15 pt** for 11 pt Calibri), **column width 0–255 characters**, up to **32,767 characters** per cell. — [Excel specifications and limits](https://support.microsoft.com/en-us/office/excel-specifications-and-limits)
- Row height is **in points**; changing font size auto-adjusts row height unless height is set manually; **AutoFit** recalculates wrapped text. — [Change row height and column width](https://support.microsoft.com/en-us/office/change-the-column-width-and-row-height)
- Cell styling supports **font name/size/bold/italic/colour**, **fill (solid or pattern)**, **borders (weights/styles)**, **alignment (wrap, indent, horizontal/vertical)**, and **reusable cell styles**; styles follow the workbook theme. — [Cell styles](https://support.microsoft.com/en-us/office/apply-create-or-remove-a-cell-style); [Cell background colour](https://support.microsoft.com/en-us/office/add-or-change-the-background-color-of-cells-in-excel)
- **65,490** unique cell format combinations per workbook—reuse styles; avoid per-cell one-offs across 64 columns. — [Excel specifications](https://support.microsoft.com/en-us/office/excel-specifications-and-limits); [Too many cell formats](https://learn.microsoft.com/en-us/troubleshoot/microsoft-365-apps/excel/too-many-different-cell-formats-in-excel)
- Default body font in **Microsoft 365** is moving to **Aptos Narrow 11**; older installs use **Calibri 11**—both are sans-serif substitutes for GOV.UK/M3 stacks, not geometric matches. — [Make cells bigger (font defaults)](https://excelchamps.com/range/make-cells-bigger/)

### Inferences

| Web search pattern | Excel equivalent | Fidelity |
| --- | --- | --- |
| 50px-tall search field | Row height **~37–50 pt**, merged **B:F**, wrap + vertical centring | Good |
| 1 px dark input border | `Border` thin/medium, colour `#0B0C0C` or `#CECECE` | Good |
| Tonal “surface” bar (M3) | Solid fill `#F4F8FB` or `#F3F3F3` on merged input area | Good |
| Pill / full-radius bar | Not native; **square corners** only | Poor — accept square |
| Leading search icon | Unicode in cell (e.g. “Search”) or omit | Partial |
| Focus ring `#FFDD00` | No real keyboard focus style on a cell beyond selection border | Poor — omit |
| Drop shadow on card | No cell shadow | None |
| Featured-snippet “card” | Merged cell + **light border** `#CECECE` + white fill | Partial |
| Autocomplete list | Not without VBA/script | None — N/A for this product |
| Secondary grey metadata | `Font color #484949`, size **10–11 pt** | Good |
| Hide complexity | `column_dimensions.hidden`, `row_dimensions.hidden`, `showGridLines = False` | Good |

- **Consolas per-letter grid** is technically easy in Excel but **fights** the search metaphor; prefer **one merged result cell** fed by existing `PROPER` concatenation (`A7` formula pattern), and **hide** rows/columns used only for per-position inference.
- **Conditional formatting** can still drive the hidden token strip on other sheets; the **Prompt** face should not expose 64 single-letter cells to the user.

### Gaps

- Excel does not document a fixed formula linking **font size → minimum row height** across fonts (Calibri vs Arial differ); spec values below should be validated with **AutoFit** once per target Excel version (Mac vs Windows).

---

## What is a strict visual critique of the current Prompt sheet?

### Takeaway

The current **Prompt** tab reads as a **developer demo** (character grid + green “success” styling), not a **single-answer search screen**. Yellow input, green scattered letters, monospace tiles, and micro-metadata rows **increase clinical and prescription connotations** and **invert hierarchy** (loud mechanics, quiet disclaimer).

### Cited Findings

- Current implementation (`sheet_front`): **A1** uses fill **`#FFF8C5`** (yellow tint), **16 pt bold** Calibri, **medium** border **`#D4A72C`**; instruction in **B1**. — `src/export.py` in repo (export generator)
- **Row 3** spans **P ≈ 64** columns (**B onward**), each cell **Consolas 26 pt bold** with **thin** borders **`#D0D7DE`**, showing one letter via `Tokens`/`VocabChar` formulas. — `src/export.py`
- **Conditional formatting** on row 3: model-predicted letters → font **`#1A7F37`**, fill **`#DAFBE1`**; user-typed letters → grey on **`#F6F8FA`**. — `src/export.py`
- **Rows 4–5** show per-column **“who wrote it”** and **top probability** at **7 pt** colour **`#AFB8C1`**. — `src/export.py`
- **A7** shows `PROPER` concatenation at **22 pt bold green `#1A7F37`**; **B7** disclaimer **10 pt italic grey `#6E7781`**. — `src/export.py`
- README tells users the drug name appears as **“letters in green”** on **Prompt**. — `README.md`
- GOV.UK reserves **yellow (`#ffdd00`)** for **focus**, not fill decoration; **green (`#0f7a52`)** is the **success** functional colour—both are poor semantic matches for a **non-clinical name lookup**. — [GOV.UK colour](https://design-system.service.gov.uk/styles/colour/)

### Inferences

| Issue | Why it hurts |
| --- | --- |
| **Yellow input cell** | Reads as **caution / highlight tape**, not neutral query entry (conflicts with GOV.UK/M3 neutral inputs). |
| **64-column letter runway** | Looks like **encoding, dosing grids, or lab panels**, not one search hit; scans as **horizontal noise**. |
| **Consolas 26 pt tiles** | Monospace **per-character** display evokes **Rx labels, NDC blocks, or terminal output**, not consumer search. |
| **Green result treatment** | **Success / “go”** semantics; in health UI, green often means **safe to proceed**—contradicts “not a treatment” copy. |
| **Dual result surfaces (row 3 + A7)** | Two heroes; user must reconcile **tiles vs PROPER word**. |
| **Disclaimer quieter than result** | NN/G and GOV.UK patterns put **critical secondary text** readable at **body-s** scale, not **whisper italic** under a loud green title. |
| **Per-column confidence strip** | Dashboard/debug pattern; search UIs aggregate confidence **once** under the answer (if shown at all). |
| **Bold 16 pt symptom input** | Query text should be **regular weight**; bold belongs on **labels** or **titles**, not the typing field (M3/GOV.UK input is 400). |

**Clinical / prescription risk signals to remove from Prompt face:** traffic-light colours, monospace letter grid, bordered “dose chart” matrix, and green “approval” styling. **Keep maths sheets plain** (existing grey/tensor styling is appropriate off the Prompt tab).

### Gaps

- No formal user testing on the current sheet; critique is from **design-system fit** and **semantic colour** analysis only.

---

## What are exact colours, font sizes, row heights, and row order for a calmer search screen?

### Takeaway

Use a **single visible column block (rows 2–12)** on white, **neutral ink** throughout, **one merged input** and **one merged result**, **hide** the 64-letter strip, and place **Australian English boundary copy** directly under a **single grey confidence line**. Align tokens to GOV.UK/M3 neutrals, not success/warning hues.

### Cited Findings

- Neutral text/surface tokens as above: **`#0B0C0C`**, **`#484949`**, **`#FFFFFF`**, **`#F4F8FB`**, **`#CECECE`**. — [GOV.UK colour](https://design-system.service.gov.uk/styles/colour/)
- Input typography benchmark **19px (~14.25 pt)** regular; secondary **16px (~12 pt)**. — [GOV.UK type scale](https://design-system.service.gov.uk/styles/type-scale/); [M3 search Body Large 16pt](https://tokencatalog.dev/md3/components/search)
- Disclaimer substance (not medical advice, not dosing, consult professional) aligns with NLM/FDA posture cited in project licensing notes. — `research_notes/Symptom text drug suggestions/licensing.md` (repo)

### Inferences — concrete **Prompt** layout spec

**Sheet chrome**

| Setting | Value |
| --- | --- |
| `showGridLines` | `False` |
| Tab colour | `#484949` (neutral; not brand blue or green) |
| Visible columns | **A–F** only (hide **G onward** on Prompt; per-letter formulas may remain in hidden columns for `A7` / export compatibility) |
| Sheet background | Default **white** (`#FFFFFF`) |

**Typography palette (all Calibri unless noted)**

| Role | Font | Size (pt) | Weight | Colour (hex) |
| --- | --- | --- | --- | --- |
| Sheet title | Calibri | 20 | Bold | `#0B0C0C` |
| Field labels | Calibri | 11 | Regular | `#484949` |
| Query input (A1) | Calibri | 14 | Regular | `#0B0C0C` |
| Primary result | Calibri | 28 | Semibold/Bold | `#0B0C0C` |
| Confidence line | Calibri | 11 | Regular | `#484949` |
| Disclaimer body | Calibri | 11 | Regular | `#484949` |
| Footer stats (optional) | Calibri | 10 | Regular | `#858686` |

**Fills and borders**

| Element | Fill | Border |
| --- | --- | --- |
| Query cell **A1** (merged **A1:F1**) | `#FFFFFF` | Bottom only: thin `#0B0C0C`; optional full box thin `#CECECE` |
| Result cell **A5** (merged **A5:F5**) | `#FFFFFF` | thin `#CECECE` all sides OR bottom-only divider under result |
| Disclaimer block **A8:F9** | `#F4F8FB` | none or top hairline `#CECECE` |

**Column widths (character units)**

| Column | Width |
| --- | --- |
| A | 2 (left margin gutter) |
| B | 14 |
| C | 14 |
| D | 14 |
| E | 14 |
| F | 14 |

(Adjust so merged **B:F** ≈ **70 characters** readable width—similar to a narrow content column, not full GOV.UK 580px without zoom.)

**Row order and heights**

*(Keep **Prompt!A1** as the formula anchor for `Tokens`; merge **A1:F1** for display. Hide today’s letter grid on rows 3–5.)*

| Row | Height (pt) | Content | Notes |
| --- | --- | --- | --- |
| 1 | 44 | **A1** merged **A1:F1** | Symptom query; white fill, **14 pt regular** ink (not bold yellow) |
| 2 | 20 | **B2** (optional hint) | `Type everyday symptom words, then press Enter` — **11 pt** `#484949` |
| 3–5 | 15 | *(hidden)* | Existing per-letter + metadata formulas; **hide rows** from user |
| 6 | 18 | **B6:** `Suggested generic name spelling` | Result label |
| 7 | 40 | **A7** merged **A7:F7** | `=PROPER(...)` — **only** primary result; **28 pt bold ink**, no green |
| 8 | 20 | **B8** | Single aggregated confidence line (replace per-column row 5) |
| 9 | 12 | *(empty)* | Spacer |
| 10 | 52 | Merge **B10:F11** | Disclaimer block on fill `#F4F8FB` |
| 12+ | 15 default | **A12–A14** | Footer stats / credits — **10 pt** `#858686` |

**Rows to hide from users (keep for formulas)**

| Rows | Purpose |
| --- | --- |
| 3–5 (current letter grid) | Hide entirely on Prompt after migration, **or** relocate to a hidden `Debug` sheet |
| 4–5 metadata | Remove from face; confidence consolidated at row 8 |

**Australian English — suggested strings**

- Title: **Drug name lookup**
- Input label: **Describe symptoms in everyday words**
- Result label: **Suggested generic name spelling**
- Confidence (template): **{n}% model confidence** (short; no “prescribe” wording)
- Disclaimer (primary): **This shows how a generic medicine name is spelt in public medicine labels near words like yours. It is not a diagnosis, a dose, or a treatment recommendation.**
- Disclaimer (secondary): **Associations come from label text submitted by medicine sponsors and may be incomplete or out of date. Ask a doctor or pharmacist about your symptoms and medicines.**

**Implementation note (repo):** Today’s `sheet_front` uses **A1** input, **row 3** letters, **A7** PROPER string. Lowest-risk path: **restyle A1**, **hide rows 3–5 and columns B–end from view**, **delete green conditional formatting on Prompt**, **merge A7:F7** for display, **demote** B7 disclaimer into merged **B11:F12** with fills above.

**Colour tokens quick reference**

| Token | Hex | Use on Prompt |
| --- | --- | --- |
| Ink | `#0B0C0C` | Title, input text, result |
| Secondary | `#484949` | Labels, confidence, disclaimer |
| Muted | `#858686` | Footer |
| Border | `#CECECE` | Result box, input optional |
| Input border strong | `#0B0C0C` | Bottom edge of query field |
| Surface tint | `#F4F8FB` | Disclaimer background |
| **Avoid** | `#FFF8C5`, `#DAFBE1`, `#1A7F37`, `#D4A72C` | Current yellow/green clinical cues |

### Gaps

- Exact **confidence aggregation** formula for one cell (max/mean of per-position model probabilities) needs engineering choice; not specified in public UI guidelines.
- **LibreOffice vs Excel** rendering of row height and border weights may differ slightly; verify after restyle (`README.md` notes Excel testing gap).
- Legal copy should pass counsel; strings above follow project NLM/FDA-aligned notes, not formal legal review.