# LibreOffice Calc limits and recalculation evidence (deep formula workbooks)

**Research date:** November 2026  
**Scope:** Documented Calc capacity limits and published (third-party or LibreOffice) evidence on recalculation time. Vendor-documented limits are separated from performance estimates and user anecdotes. No recalculation times were measured in this research.

---

## What are the current LibreOffice Calc limits for rows, columns, formula length, and sheets?

### Takeaway

As of LibreOffice **25.2 / 26.2** official guides, default grid limits match the Excel 2007+ grid: **1,048,576 rows × 16,384 columns** per sheet, up to **10,000 sheets** per document. Optional **“Enable very large spreadsheets”** raises supported row count for reading files to **16,000,000** (columns remain 16,384). Formula complexity is capped by **8,192 internal tokens** per formula (not a published character count). **25.2** and **26.2** release notes describe UX and interoperability changes, not higher grid limits.

### Cited Findings

**Grid and workbook structure (vendor — LibreOffice Calc Guide / Getting Started)**

- Up to **10,000 sheets** per spreadsheet; each sheet up to **1,048,576 rows** and **16,384 columns** — [Calc Guide 25.2, Ch. 1](https://books.libreoffice.org/en/CG252/CG25201-Introduction.html); [Calc Guide 26.2, Ch. 16 Defaults](https://books.libreoffice.org/en/CG262/CG26216-SettingUpCustomizing.html); [Getting Started 24.8, Ch. 3](https://books.libreoffice.org/en/GS248/GS24803-GettingStartedWithCalc.html)
- Maximum cells per sheet in principle **1,048,576 × 16,384 = 1,073,741,824** (~2³⁰) when the full grid is addressable — secondary summary aligned with vendor row/column limits — [libreofficehelp.com limits article](https://www.libreofficehelp.com/maximum-number-rows-columns-cells-libreoffice-calc/) (aggregator; numbers match official guides)
- **Very large spreadsheets:** optional setting allows Calc to **read files with up to 16 million rows** and **16,384 columns**; documentation warns this can slow the system — [Calc Guide 25.2, Ch. 16](https://books.libreoffice.org/en/CG252/CG25216-SettingUpCustomizing.html); [Calc Guide 26.2, Ch. 16](https://books.libreoffice.org/en/CG262/CG26216-SettingUpCustomizing.html)
- **Sheet name rule:** up to **10,000** individual sheets, each with a **distinct name** — [Renaming Sheets (Help)](https://help.libreoffice.org/latest/en-US/text/scalc/guide/rename_table.html)

**Formula length and complexity (vendor — Help / Calc Guide error appendices)**

- **Err 512 / Formula overflow:** total **internal tokens** (operators, variables, brackets) in a formula **exceeds 8,192** — [Error Codes in LibreOffice Calc (Help)](https://help.libreoffice.org/latest/en-US/text/scalc/05/02140000.html); [Calc Guide 26.2, Appendix B](https://books.libreoffice.org/en/CG262/CG26219-CalcErrorCodes.html)
- **Err 513:** formula **identifier** (name) **exceeds 1,024 UTF-16 code points**; string operation results **exceed 256M UTF-16 characters (~512 MiB)** — [Help: Error Codes](https://help.libreoffice.org/latest/en-US/text/scalc/05/02140000.html)
- **Err 538 / array or matrix size:** sort limit **2 × max rows** (for 1,048,576 rows → **2,097,152** entries); same code when a **temporary matrix cannot be allocated** due to size — [Help: Error Codes](https://help.libreoffice.org/latest/en-US/text/scalc/05/02140000.html); [Calc Guide 26.2, Appendix B](https://books.libreoffice.org/en/CG262/CG26219-CalcErrorCodes.html)
- **Err 514:** internal calculation **stack overflow** — [Help: Error Codes](https://help.libreoffice.org/latest/en-US/text/scalc/05/02140000.html)
- Older Calc Guide text still lists **150 matrices** created by a formula as triggering Err 512 alongside the 8,192-token limit; **current Help (latest) and Calc Guide 26.2 Appendix B mention only the 8,192-token rule** for Err 512 — [Calc Guide 6.2 PDF via wiki](https://wiki.documentfoundation.org/images/archive/c/c2/20200427210549%21CG62-CalcGuide.pdf) vs [Help latest](https://help.libreoffice.org/latest/en-US/text/scalc/05/02140000.html)

**Related calculation limits (vendor)**

- **Iterative references:** configurable **maximum iteration steps** and **minimum change** under **Tools → Options → LibreOffice Calc → Calculate → Iterative references**; **Err 523** if convergence fails within those settings — [Calculate (Help)](https://help.libreoffice.org/latest/en-US/text/shared/optionen/01060500.html); [Error Codes (Help)](https://help.libreoffice.org/latest/en-US/text/scalc/05/02140000.html)
- **Data validation** lists / custom formulas: **up to 255 characters saved in Excel-format** files (interop constraint) — [Criteria (Help)](https://help.libreoffice.org/latest/en-US/text/scalc/01/12120100.html)

**Release notes (2025–2026 — no structural grid changes)**

- **25.2 (Feb 2025):** Calc changes include duplicate-record dialog, Solver, AutoCalculate status bar icon, function wizard UX — not row/column/sheet maximums — [LibreOffice 25.2 What's New](https://whatsnew.libreoffice.org/25.2/); [TDF blog 25.2](https://blog.documentfoundation.org/blog/2025/02/06/libreoffice-25-2/)
- **26.2:** Calc changes include xmlMaps, sort dialog, XLSX defaults, clipboard Biff12 — not documented limit changes — [LibreOffice 26.2 What's New](https://whatsnew.libreoffice.org/26.2/)

**Comparison only — Microsoft Excel (not LibreOffice)**

- **1,048,576 rows × 16,384 columns** per worksheet — [Excel specifications and limits (Microsoft Support)](https://support.microsoft.com/en-us/office/excel-specifications-and-limits-16729b02-7003-403a-beeb-ec954eacd94c)
- **32,767 characters** per cell; **8,192 characters** of formula contents; **255** function arguments; **64** nesting levels — same Microsoft page
- Workbook sheet count **limited by available memory** (default one sheet), unlike Calc’s fixed **10,000** cap — same Microsoft page

### Inferences

- LibreOffice documents a **hard token limit (8,192)** and several **allocator / matrix size** failures; it does **not** publish an Excel-style **“formula length in characters”** specification. In practice, Excel’s **8,192-character** formula cap and Calc’s **8,192-token** cap are related but **not identical** measures.
- Default Calc and Excel **grid dimensions align**; Calc additionally documents an **optional 16M-row read path** Excel does not offer on the standard grid.
- **10,000 sheets** is a **LibreOffice-specific hard cap**; Excel’s sheet limit is **memory-bound**, not a fixed number in Microsoft’s spec table.

### Gaps

- **Maximum plain-text characters stored in one Calc cell** is **not stated** in Calc Guide **25.2/26.2** introduction chapters or current Help error pages. Older official Calc Guide **6.2** documentation gives **32,767** characters per cell ([CG62 PDF](https://wiki.documentfoundation.org/images/archive/c/c2/20200427210549%21CG62-CalcGuide.pdf)) — confirm whether this still holds in 26.2 before treating it as current vendor spec.
- Secondary source **libreofficehelp.com** claims **2³¹** characters per cell; that conflicts with the **32,767** figure in the same article’s comments — treat as **unreliable** without primary confirmation.

---

## Does Calc document a timeout, a memory cap, or a shared-formula restriction?

### Takeaway

LibreOffice documents **no global recalculation timeout** and **no fixed workbook RAM limit**. It documents **deferral of recalculation on file load**, **iterative-calculation step limits**, and **runtime errors when internal structures overflow or matrices cannot be allocated**. **Shared formulas** (formula groups) are an **internal storage/execution optimization**, not a user-facing quota; official docs describe **multithreaded calculation of formula groups** but do **not** publish a maximum group size.

### Cited Findings

**Recalculation behaviour (vendor — no timeout)**

- **F9:** recalculates dirty dependents (scope depends on AutoCalculate) — [Recalculate (Help)](https://help.libreoffice.org/latest/en-US/text/scalc/01/06080000.html)
- **Ctrl+Shift+F9:** **Recalculate Hard** — forces all formulas, including non-volatile functions — [Recalculate hard (Help)](https://help.libreoffice.org/latest/en-US/text/scalc/01/recalculate_hard.html)
- **AutoCalculate** on/off; large/complex models may warrant disabling AutoCalculate — [Calc Guide 26.2, Ch. 9](https://books.libreoffice.org/en/CG262/CG26209-FormulasAndFunctions.html)

**Load-time recalculation policy (vendor — not a CPU timeout)**

- **Recalculation on file load** can take **significant time** on very large files — [Calc Guide 26.2, Ch. 16](https://books.libreoffice.org/en/CG262/CG26216-SettingUpCustomizing.html)
- Options: **Never / Always / Prompt** recalculate when opening **Excel 2007+** workbooks; similar deferral for **ODF not saved by Calc**; **ODF saved by Calc** can cache formula results — same chapter
- Wording addresses **when** recalc runs on open, **not** a maximum duration

**Iterative calculation “timeout” (vendor — formula iteration only)**

- **Iterations** checkbox, **Steps**, and **Minimum Change** under **Calculate** options; **Err 522** circular refs if iterations off; **Err 523** if iterative calc does not converge within steps — [Calculate (Help)](https://help.libreoffice.org/latest/en-US/text/shared/optionen/01060500.html); [Error Codes (Help)](https://help.libreoffice.org/latest/en-US/text/scalc/05/02140000.html)

**Memory and internal capacity (vendor — error-driven, not a published RAM cap)**

- **Err 514 / 527:** internal overflow / encapsulated references — [Help: Error Codes](https://help.libreoffice.org/latest/en-US/text/scalc/05/02140000.html)
- **Err 538:** failure to allocate a **temporary matrix** when size requirements exceed available capacity — same Help page

**Shared formulas / formula groups (vendor implementation; no published user limit)**

- Calc **groups identical adjacent formulas** for storage; source code splits and merges groups by row bounds (`SharedFormulaUtil`) — [LibreOffice `sharedformula.cxx` API doc](https://docs.libreoffice.org/sc/html/sharedformula_8cxx_source.html) (implementation reference, not end-user spec)
- **Enable multithreaded calculation** (default on): parallelizes **formula groups** where many adjacent cells share the same formula with relative addressing; **column-oriented** layouts benefit more — [Calc Guide 26.2, Ch. 9](https://books.libreoffice.org/en/CG262/CG26209-FormulasAndFunctions.html); [Calculate (Help)](https://help.libreoffice.org/latest/en-US/text/shared/optionen/01060500.html)
- **`MAX_CONCURRENCY`** environment variable can cap worker threads (clamped to hardware concurrency) — [LibreOffice core `threadpool.cxx` report](https://report.dev.libreoffice.org/sources/threadpool.cxx_247.html) (implementation; not framed as a memory cap)

**“Group and outline” rows/columns (unrelated to shared formulas)**

- **Data → Group** defines **outline groups** for hiding rows/columns — [Group (Help)](https://help.libreoffice.org/latest/en-US/text/scalc/01/12080300.html)

**Environment variables mentioned in engineering sources (not official end-user memory limits)**

- Historical **`SC_NO_THREADED_CALCULATION`** env var discussed in a 2017 commit message as a way to disable threaded calc — [LibreOffice/core commit 5222910](https://github.com/LibreOffice/core/commit/5222910f969390c64c18866834d9af53e7c4c189) (engineering note; Help now uses UI setting)

### Inferences

- For **full-workbook** recalc, the binding constraints in documentation are **scale limits** (rows, tokens, matrices) and **operational choices** (AutoCalculate, defer-on-load), not a **wall-clock abort**.
- **Shared formulas reduce storage and enable threading**; they are **not documented as a restriction** on how many cells may share one formula pattern. Practical scaling is still bounded by **grid size** and **recalc cost**.

### Gaps

- No LibreOffice Help or Calc Guide page was found that states **“maximum formulas per workbook”** or **“maximum shared formula group length.”**
- Whether **Err 512** still applies to **>150 matrices** per formula in **26.2** is unclear after Help simplified the Err 512 text — verify against current source or release QA.

---

## What published reports exist of multi-minute full-workbook recalculation, and what workbook size did they use?

### Takeaway

**Vendor documentation** states large formula workbooks may need **minutes to days** but gives **no measured timings**. **Peer-reviewed benchmarking** (Calc **6.0.3.2**, 2018) reports **sub-minute to ~tens of seconds** for **≤500k rows** and **≤1,000** duplicate COUNTIF formulas—not millions of formulas. The clearest **multi-minute** published **user report** describes **~300,000 formulas** on **~3,000-row sheets** (~**4 minutes** per single-cell edit, LO **5.0.3.2**, 2015). **No citable source was found** that **measures full-workbook recalculation time for millions of formulas** in current (25.x/26.x) Calc.

### Cited Findings — vendor qualitative (estimates, not benchmarks)

- Large spreadsheets: computations **“can be time-consuming, taking minutes, hours, or even days”**; **per-cell formulas on massive data** are called out as a common performance mistake — [Calc Guide 26.2, Ch. 9](https://books.libreoffice.org/en/CG262/CG26209-FormulasAndFunctions.html)
- **Recalculating formulas can take significant time while loading very large files** — [Calc Guide 26.2, Ch. 16](https://books.libreoffice.org/en/CG262/CG26216-SettingUpCustomizing.html)

### Cited Findings — published measurements (third party / academic)

| Source | Calc version | Workbook / formula scale | Operation timed | Reported duration | Notes |
|--------|--------------|--------------------------|-----------------|-------------------|--------|
| [Mailing list: Calc 5.0.3.2 AutoCalculate](https://listarchives.libreoffice.org/global/users/2015/msg04178.html) | **5.0.3.2** (also 4.4.6.3) | **~300,000 formulas**; **~3,000 rows × 2 sheets** | Single cell value change; user measured **~3:59 CPU** via `top` with AutoCalculate **off** | **~4 minutes** | User report, not controlled benchmark; claims recalc still runs with AutoCalculate disabled |
| [Rahman et al., “Benchmarking Spreadsheet Systems”](https://sajjadur.net/files/benchmarking_spreadsheets.pdf) | **6.0.3.2** on Ubuntu; **single-threaded** experiments | Up to **500k rows**; **1–1,000** instances of `=COUNTIF(J2:Jm,"1")` on 500k-row data | Recalc after **one cell** update | Figure 12: **~15–60+ s** scale on y-axis for 100–1000 formula instances (Calc); **not millions** of formulas | SIGMOD 2018; desktop experiments **single-threaded** despite threaded Calc builds |
| Same paper | **6.0.3.2** | **Formula-value** vs value-only datasets to **500k rows** | **File open** (includes formula recalc) | Calc exceeds **500 ms** interactivity at **~150 rows** (formula-value open) | Open ≠ F9 full recalc, but triggers embedded formula evaluation |
| [Michael Meeks, FOSDEM 2018 slides](https://archive.fosdem.org/2018/schedule/event/ode_arithmetic/attachments/slides/2388/export/events/attachments/ode_arithmetic/slides/2388/calc_threading.pdf) | **~6.0** threaded calc engineering | Example: **re-calculating 100k formulae on 1m doubles** | Engineer's **internal** benchmark | **~8.5 s → ~0.86 s** with **8 threads** on cited hardware | Engineering talk, not millions of distinct formulas |
| [Super User: LO 6.4, 220k rows](https://superuser.com/questions/1583069/libreoffice-6-4-calc-uses-only-one-cpu-core-and-most-computers-have-now-from-8) | **6.4** | **~220,000 rows**, **55 MB** .ods | Column center / number format / **open >10 min** | **3–4 min** UI ops; **>10 min** open | User anecdote; **formula count not stated**; conflates UI and load |

### Cited Findings — engineering / news (threading context, not full-workbook million-formula recalc)

- Threaded **formula-group** calculation landed ~LibreOffice **6.0**; default-on when OpenCL not used — [Phoronix, Nov 2017](https://www.phoronix.com/news/LibreOffice-Calc-Threading); [core commit 5222910](https://github.com/LibreOffice/core/commit/5222910f969390c64c18866834d9af53e7c4c189)

### Inferences

- **Documented grid limits (~1B cells/sheet)** far exceed what published recalc studies exercise; **performance breaks below vendor scale limits**, especially when **every row carries formulas** (Calc Guide warning).
- Reported **multi-minute** waits in sources usually involve **hundreds of thousands of formulas**, not necessarily **millions**; scaling is **roughly linear** in row/formula count in Rahman et al. for COUNTIF-style workloads.
- **Modern multithreading** (documented default in 26.2) improves **columnar shared-formula groups** but **does not change** documented **token/grid limits**; it is **not a substitute** for array/consolidation strategies in the Calc Guide.

### Gaps

- **No peer-reviewed or LibreOffice-published benchmark** was found for **≥1,000,000 formulas** and **full F9 / Ctrl+Shift+F9** duration on **25.x or 26.x**.
- **[tryorbye.com](https://www.tryorbye.com/products/libreoffice/issues/calc-slow-freezing)** and similar blogs were **excluded** as weak sources per research guidelines.
- **Bugzilla** threads (e.g. [tdf#133085](https://bugs.documentfoundation.org/show_bug.cgi?id=133085)) describe slowness on **~1,000-row** formula-heavy files but **lack reproducible full-workbook recalc timings** suitable for million-formula conclusions.

---

## Quick reference — LibreOffice Calc vendor limits vs Excel (comparison)

| Item | LibreOffice Calc (documented) | Microsoft Excel (comparison only) |
|------|-------------------------------|-----------------------------------|
| Rows × columns (default) | 1,048,576 × 16,384 | 1,048,576 × 16,384 |
| Optional larger row read | Up to **16,000,000** rows (setting) | Not in standard Excel spec table |
| Sheets | **10,000** max | Limited by memory |
| Formula complexity | **8,192 tokens**; identifier **1,024** UTF-16 code points | **8,192 characters** formula contents |
| Sort / matrix ceiling | **2,097,152** entries (2× rows) | (Excel has separate array limits) |
| Recalc timeout | **Not documented** | **Not documented** |
| Published RAM cap | **Not documented** (allocator errors only) | Many items “limited by memory” |

Sources: LibreOffice rows/columns/sheets — [CG25201](https://books.libreoffice.org/en/CG252/CG25201-Introduction.html), [CG26216](https://books.libreoffice.org/en/CG262/CG26216-SettingUpCustomizing.html); formula tokens — [Help error codes](https://help.libreoffice.org/latest/en-US/text/scalc/05/02140000.html); Excel — [Microsoft specifications](https://support.microsoft.com/en-us/office/excel-specifications-and-limits-16729b02-7003-403a-beeb-ec954eacd94c).