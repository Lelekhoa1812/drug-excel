# Deeper sheet after sharing / GitHub blob size

Research date: 30 November 2026. Scope: GitHub per-blob limits for normal Git pushes, binary-vs-decimal sizing, and OOXML shared formulas (`<f t="shared">`) for `.xlsx` size and compatibility.

## What is GitHub’s hard reject and warning threshold for a single Git blob?

### Takeaway
As of November 2026, GitHub’s official docs state a **warning** when a tracked file is **larger than 50 MiB** (push still succeeds) and a **hard block** when it is **larger than 100 MiB** (push rejected, error `GH001`). A separate **25 MiB** cap applies only to files added through the GitHub web UI. Official copy uses **MiB**, not decimal MB; converted to bytes: warning threshold **52,428,800** bytes (50×1,048,576), hard limit **104,857,600** bytes (100×1,048,576), browser upload cap **26,214,400** bytes (25×1,048,576).

### Cited Findings
- GitHub warns on push when a file is **larger than 50 MiB**; the push still succeeds — [About large files on GitHub](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)
- GitHub **blocks** files **larger than 100 MiB** in regular Git repositories — [About large files on GitHub](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)
- Browser upload is limited to **25 MiB** per file — [About large files on GitHub](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github); [Adding a file to a repository](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository)
- Repository activity limits describe single-object enforcement at **100 MB** (wording differs from the MiB-based large-files page) — [Repository limits](https://docs.github.com/en/repositories/creating-and-managing-repositories/repository-limits)
- Push rejection error code **GH001** names an oversized blob; example remote text cites **"exceeds GitHub's file size limit of 100.00 MB"** — [Stack Overflow: GitHub issue during git push](https://stackoverflow.com/questions/78570030/github-issue-during-git-push-origin-main)
- GitHub Enterprise Importer guidance maps post-migration single-file cap to **100 MiB** and uses **104857600** bytes in shell examples as the 100 MiB boundary — [gh-abcs-admin migration guide (GitHub-hosted doc)](https://github.com/githubabcs/gh-abcs-admin/blob/main/docs/14-github-enterprise-importer-ado-guide.md)
- Migration planning docs refer to individual files **over 100MB** in prose (no byte figure) — [Planning your migration to GitHub](https://docs.github.com/en/migrations/overview/planning-your-migration-to-github)

### Inferences
- The enforceable ceiling for a normal Git blob on GitHub.com is best read as **100 MiB (104,857,600 bytes)** because the canonical large-files documentation consistently says **MiB**.
- The warning band starts **above 52,428,800 bytes** (strictly greater than 50 MiB per GitHub wording).
- Blobs at or below the limit in **working tree** size may still fail push if an **older commit** in the pushed history contains an oversized blob; GitHub checks objects in the push, not only the latest tree — [ErrNotes: remote rejected 100MB](https://errsolved.com/en/git-push-large-file-rejected/)

### Gaps
- No **primary GitHub page** states the literal byte values **104,857,600** or **52,428,800**; those follow IEC **mebibyte** definition (1 MiB = 1,048,576 bytes) applied to GitHub’s MiB thresholds.
- **Repository limits** uses **“100 MB”** while **About large files** uses **“100 MiB”**; unclear whether two policies differ or the same binary limit is labeled inconsistently.

---

## Does GitHub count “100 MB” as 100×1024×1024 or 100×1,000×000?

### Takeaway
GitHub **documents** file limits in **mebibytes (MiB)**, i.e. **powers of 1024**. **100 MiB = 104,857,600 bytes**, not 100,000,000 bytes. Push **error messages** often display **“MB”** and decimal-style sizes (e.g. `405.55 MB`), which is presentation on the remote message, not the documented unit.

### Cited Findings
- GitHub large-file policy text uses **MiB** for **25 MiB**, **50 MiB**, and **100 MiB** — [About large files on GitHub](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)
- `git-sizer` (GitHub’s recommended sizing tool) labels sizes in **B**, **KiB**, **MiB** with **MiB = 1024 KiB** — [github/git-sizer](https://github.com/github/git-sizer/)
- Example `GH001` output: **“recommended maximum file size of 50.00 MB”** and **“file size limit of 100.00 MB”** while blob sizes use decimal megabyte-style figures — [Stack Overflow: GitHub issue during git push](https://stackoverflow.com/questions/78570030/github-issue-during-git-push-origin-main)

### Inferences
- For staying under the hard cap, treat the limit as **104,857,600 bytes** (100×1024×1024), not 100×1,000×1,000.
- A file whose OS reports **~100 MB** (decimal) might still pass if uncompressed blob size is **≤ 104,857,600 bytes**; conversely, **101 “MB”** in a decimal file manager can still mean **< 100 MiB** binary.

### Gaps
- No published GitHub engineering note confirms the server compares `stat` size against **104857600** versus **100000000**; inference rests on **MiB** documentation plus community examples.

---

## How do OOXML shared formulas change `.xlsx` size?

### Takeaway
In SpreadsheetML, a **shared-formula group** stores the formula **text once** on the **master** cell (`t="shared"`, `ref=…`, `si=…`). **Follower** cells typically use a short `<f t="shared" si="N"/>` with **no formula body**, so repeated column fills shrink **worksheet XML** compared with duplicating full `<f>…</f>` on every row. Cached **`<v>`** (and other cell payload) per cell is **not** removed by sharing, so total **`.zip`** savings depend on formula length, row count, and compression.

### Cited Findings
- ECMA-376 SpreadsheetML **`f`** element: formula type **shared**; **`si`** identifies the group; **master** holds the expression; followers **need not** have formula text in **`f`** — [ECMA-376 SpreadsheetML `f` (docx4java mirror)](https://webapp.docx4java.org/OnlineDemo/ecma376/SpreadsheetML/f.html)
- OOXML primer: formulas are “pervasive” and “often can be optimized”; shared form stores the primary formula plus propagation metadata so loaders derive the rest — [Shared Formulas (OOXML Part 3 primer)](https://c-rex.net/samples/ooxml/e1/Part3/OOXML_P3_Primer_Shared_topic_ID0EVFGK.html)
- Follower cells hold **empty** `f` element content; readers **reconstruct** by offset from the master — [HotXLS shared formula article](https://blog.loslab.com/en-gb/hotxls-component/hotxls-xlsx-shared-formula-si-expansion-delphi.html)
- Reference corpus case **`xlsx/shared-formula`**: master `B1` has `t='shared' ref='B1:B5' si='0'` and text `A1+1`; sibling `B3` has `t='shared' si='0'` **without** `@ref` — [OOXML reference corpus](https://loadfix.github.io/ooxml-reference-corpus/case/xlsx__shared-formula.html)
- Brian Jones (Microsoft): fill-down pattern uses **`t="shared"`** with **`ref`** on the first row and **`si`** on dependents — [Simple SpreadsheetML file (part 2)](https://learn.microsoft.com/en-us/archive/blogs/brian_jones/simple-spreadsheetml-file-part-2-of-3)

### Inferences
- For sheets with **many identical R1C1-pattern formulas** (e.g. one logical expression copied down a column), converting duplicated normal formulas to shared groups reduces **sheet XML** size roughly by **(N−1) × (average duplicated formula string length minus short follower markup)**; exact **`.xlsx`** byte reduction is file-specific and was **not measured** in this research (no local workbook measurements per assignment constraints).
- Shared formulas **do not** deduplicate **stored values**, styles, or most non-formula parts; they mainly target redundant **formula character data** inside `sheet*.xml`.

### Gaps
- No authoritative benchmark giving **percent** or **absolute** savings for a given row/column count without measuring a particular workbook.

---

## Are `f t="shared"` formulas valid OOXML, and does LibreOffice Calc calculate them?

### Takeaway
**Yes** — **`shared`** is a normative **`ST_CellFormulaType`** value in SpreadsheetML (ECMA-376 / ISO 29500). **LibreOffice Calc** imports XLSX shared groups via its `oox` XLS path: it maps master and followers, builds formula cells, uses cached `<v>` when present, and **recalculates** (including **on load once**) when cache is missing—consistent with treating shared followers as real formulas.

### Cited Findings
- **`ST_CellFormulaType`** includes **`shared (Shared formula)`** with **`si`** and **`ref`** semantics (Open XML SDK mirrors the standard) — [CellFormula class (Microsoft Learn / Open XML SDK)](https://learn.microsoft.com/en-us/dotnet/api/documentformat.openxml.spreadsheet.cellformula?view=openxml-2.8.1)
- Spec clause cited in corpus: **ECMA-376 Part 1, §18.3.1.40** element **`f`** — [OOXML reference corpus: shared-formula](https://loadfix.github.io/ooxml-reference-corpus/case/xlsx__shared-formula.html)
- Calc **`SheetDataContext`**: on **`XML_shared`**, validates shared ref, registers map entry, sets shared formula by id — [LibreOffice `sheetdatacontext.cxx`](https://docs.libreoffice.org/sc/html/sheetdatacontext_8cxx_source.html)
- Calc **`applySharedFormulas`**: compiles master token string per shared id, attaches **`ScFormulaCell`** to follower addresses, clones token array when column differs; empty cached value → **`SetDirty`** and **`AddRecalcMode(ONLOAD_ONCE)`** — [LibreOffice `formulabuffer.cxx`](https://docs.libreoffice.org/sc/html/formulabuffer_8cxx_source.html)
- LibreOffice **Calc Guide 25.2** describes automatic/manual/hard recalculation (F9, Ctrl+Shift+F9) for formula cells generally — [CalcGuide: Formulas and Functions](https://books.libreoffice.org/en/CG252/CG25209-FormulasAndFunctions.html)
- **Tools → Options → LibreOffice Calc → Formula → Recalculation on file load** for **Excel 2007 and newer** (Always / Never / Prompt) — [LibreOffice Help: Formula options](https://help.libreoffice.org/latest/en-US/text/shared/optionen/01060900.html)
- Historical import bug **fdo#39023** (2011) for shared XLSX formulas; follow-up work addressed incorrect display/import — [LibreOffice dev list, shared formulas patch](https://listarchives.libreoffice.org/global/dev/2011/msg09203.html)
- Commit message **tdf#153767**: harder import of OOXML **boolean** shared-formula results with recalc when needed — [libreoffice-commits mail archive](https://www.mail-archive.com/libreoffice@lists.freedesktop.org/msg325160.html)

### Inferences
- Shared formulas are **standards-based**, not an Excel-only wire hack; third-party libraries (e.g. **office_oxide**, **HotXLS**) document the same master/follower expansion behavior — [office_oxide `shared_formula.rs`](https://docs.rs/office_oxide/latest/src/office_oxide/xlsx/shared_formula.rs.html)
- LibreOffice **calculates** shared formulas after import when cells are marked dirty or the user triggers recalc; cached Excel results may display **without** immediate recalc depending on **Recalculation on file load** and **AutoCalculate** settings — [LibreOffice Help: Formula options](https://help.libreoffice.org/latest/en-US/text/shared/optionen/01060900.html)

### Gaps
- No November-2026 LibreOffice release note was found that **exclusively** certifies shared-formula parity with Excel for every function; support evidence is **spec + Calc source + bug-fix history**.
- LibreOffice end-user help does **not** name **`t="shared"`** explicitly; behavior is inferred from XLSX import code paths.