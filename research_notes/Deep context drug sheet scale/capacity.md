# Deep context drug sheet scale (capacity)

**Scope:** How far an unrolled character-level TinyGPT exported by `src/export.py` can scale when every activation is a spreadsheet formula and LibreOffice Calc must complete a full-workbook recalculation. **Measured** counts are from `llm.xlsx` and `model/meta.json` (November 2026). **ESTIMATE** items extrapolate from those measurements and `src/export.py` layout; they are not validated exports unless stated.

**Design invariant (repo):** No VBA; causal attention as lower-triangle `SUMPRODUCT` scores; per-position `MMULT` via legacy array formulas; one scalar weight per parameter cell (`export.py` `weights()`).

---

## What are the hard limits of Excel and LibreOffice Calc (rows, columns, formula length, file size, full-workbook recalc)?

### Takeaway

Grid geometry and formula-length caps are far above this project’s plausible sizes (millions of cells, not billions). **No documented hard limit** exists on full-workbook recalc time or `.xlsx` file bytes on 64-bit hosts; **memory**, **unique cell formats**, **15-digit arithmetic**, and **practical recalc latency** bind before row or column caps. LibreOffice is the project’s verified recalc engine (`src/verify.py`).

### Cited Findings

- Excel worksheet grid: **1,048,576 rows × 16,384 columns** per sheet; **32,767** characters in a cell; workbook sheet count **limited by available memory** — [Excel specifications and limits](https://support.microsoft.com/en-us/excel/excel-specifications-and-limits).
- Excel formula caps: **8,192** characters of formula contents; **16,384** bytes internal representation; **64** nesting levels; **255** function arguments; **1,024** operand stack — same source.
- Excel calculation: worksheet arrays **limited by available memory**; up to **64,000** worksheets in cross-sheet dependency chains; up to **4 billion** formulas may depend on one cell — same source.
- Excel numeric precision: **15 significant digits** on stored values — same source.
- Excel workbook styling: **65,490** unique cell formats per workbook — same source.
- Excel Data Model / 32-bit: **2 GB** virtual address space shared by process (not generic `.xlsx` open limit); **64-bit** Excel: workbook size **limited by memory and system resources** — same source.
- Microsoft recalc UX guidance (not a hard cap): sub-second feels instant; **manual calculation** becomes attractive when recalc reaches **~1–10+ seconds** — [Improving calculation performance](https://learn.microsoft.com/en-us/office/vba/excel/concepts/excel-performance/excel-improving-calculation-performance).
- LibreOffice Calc grid: **1,048,576 rows × 16,384 columns**; up to **10,000** sheets per workbook — [Calc Guide 26.2 Ch.1](https://books.libreoffice.org/en/CG262/CG26201-Introduction.html) (also [Calc Guide 7.4 PDF](https://wiki.documentfoundation.org/images/6/60/CG74-CalcGuide.pdf)).
- LibreOffice formula compiler: **8,192 internal tokens** → error **512 Formula overflow**; identifier strings **1,024 UTF-16 code points**; string result overflow **256M UTF-16 code points** — [Calc error codes](https://help.libreoffice.org/latest/en-US/text/scalc/05/02140000.html) and [CG262 error appendix](https://books.libreoffice.org/en/CG262/CG26219-CalcErrorCodes.html).
- LibreOffice **Err:538** (array/matrix allocation): sorting buffer **2 × row count** (≈2,097,152 entries at max rows); also raised when a **temporary matrix cannot be allocated** — same error appendix.
- Legacy Excel `MMULT` returned `#VALUE!` when the **result exceeded 5,461 cells** (pre-2007); current Excel documents **worksheet arrays limited by memory** — [MMULT VBA remarks](https://learn.microsoft.com/en-us/office/vba/api/excel.worksheetfunction.mmult) vs [Excel specifications](https://support.microsoft.com/en-us/excel/excel-specifications-and-limits).
- LibreOffice `MMULT`: **no published fixed matrix dimension cap**; community report of **160×160** `MMULT` success — [OpenOffice forum](https://forum.openoffice.org/en/forum/viewtopic.php?t=35626); function docs — [Array functions](https://help.libreoffice.org/latest/en-US/text/scalc/01/04060107.html).

### Inferences

| Limit class | Binding for excel-llm export layout? |
| --- | --- |
| Rows/columns per sheet | **No** at measured or 5M-parameter layouts (attention width ≈ `H×(P+1) + D`; P≤160, H≤8 still ≪16,384). |
| Formula 8,192 chars / 8,192 LO tokens | **No** for P≤160: longest measured formula **655** chars (`llm.xlsx`, November 2026). Softmax ranges grow **O(p)** in row index, not O(L). |
| `MMULT` output size | **No** for TinyGPT shapes: each row multiplies **1×D·D** or **1×M·D** (D≤256, M≤1024 in cited configs). |
| Parameter matrix as constants | **Yes indirectly**: **5M params ⇒ ~5M weight cells** plus activation formulas ⇒ **≥10⁷ populated cells** and multi‑tens‑MB files (**ESTIMATE** from ~10.5 bytes/cell on current book). |
| 65,490 unique formats | **Low risk** today: styles are centralised in `export.py` (`F_DATA`, conditional rules on ranges). |
| 15-digit precision | **Low** at baseline: LibreOffice check reported max abs error **~6×10⁻¹⁴** (user benchmark, 3-layer book). |
| Full-workbook recalc time | **Primary practical ceiling** (no spec limit); scales with formula count and cross-tab depth. |

### Gaps

- No Microsoft or LibreOffice document gives a **maximum recalc duration** or **maximum `.xlsx` bytes** for formula-only workbooks on 64-bit systems.
- **Excel 365 dynamic-array `MMULT`** vs this export’s **legacy `ArrayFormula` objects** were not re-benchmarked here; README notes limited Excel testing.
- **LibreOffice Err:538** threshold for this workbook’s many small `MMULT`s is not characterised—only documented for large single arrays.

---

## Current `llm.xlsx` baseline and per-layer formula increment (re-measured)

### Takeaway

The shipping workbook is **3 layers, 4 heads, D=64, MLP=128, P=64, vocab=29, 108,381 parameters**. Each additional layer pair (Attention + MLP tab) adds **47,680 formula cells**, matching the prior estimate when re-counted from live `llm.xlsx` (not the old “stop at 4 layers” design note).

### Cited Findings

- **MEASURED** `model/meta.json`: `n_layer=3`, `n_head=4`, `d_model=64`, `d_mlp=128`, `block_size=64`, `vocab_size=29`, **`n_params=108381`**.
- **MEASURED** `llm.xlsx` (openpyxl, 29 Nov 2026): **155,621** formula cells; **117,497** non-formula (mostly weight constants); **273,118** populated cells; file **2,860,093 bytes**; max formula length **655** characters.
- **MEASURED** per-sheet formula cells: Prompt **737** (includes search-index `SEARCH` grid); Tokens **1,092**; Embeddings **4,160**; each **Layer N Attention 30,720**; each **Layer N MLP 16,960**; Logits **6,592**; How it works **0**.
- **CALCULATED** fixed overhead (non-layer): **12,581** formulas; per-layer pair: **30,720 + 16,960 = 47,680**; **3-layer total = 12,581 + 3×47,680 = 155,621** (matches file count).
- **MEASURED** attention geometry (`src/export.py` L384–431): per head, **`scores` + `attn` lower triangles** each hold **Σ_{j≤p} 1 = P(P+1)/2** cells; at **P=64**, **2,080** cells per triangle × **2** kinds × **4** heads = **16,640** of the **30,720** attention formulas (**54%** of attention tab).
- **USER-BENCHMARK** (reported): LibreOffice verification of **6** prompts touched **282,368** compared activation cells in **~49 s**, max abs error **~6×10⁻¹⁴** (tensor compare in `src/verify.py`, not wall-clock spec).

### Inferences

- The old **~47,680** increment is **correct** for the current export; an analytic undercount (**46,208** activations/layer) omitted **~1,472** ancillary formulas per tab (e.g. `labels()` `=Tokens!…` column, layer-norm **mean** / **1/sd** cells, headers)—**MEASURED** sheet totals supersede the analytic sum.
- Moving **2→3 layers** added **+47,680** formulas and **+33,472** parameters (`TinyGPT` block count), consistent with `export.py` emitting **two new tabs per layer**.
- Prompt tab growth (**737** vs **~194** in an older 2-layer artefact note) reflects the **`pairs.tsv` search-index** columns (`_search_list`), not the transformer depth.

### Gaps

- **USER-BENCHMARK** recalc time is for **3 layers only**; it does not prove linear time scaling in depth or width.
- `compare()` cell count **≠** formula cell count (subset of exported activation tensors).

---

## Which cited TinyGPT sizes are plausible as formula workbooks (weights, MMULT, recalc)?

### Takeaway

All listed configs **fit grid and MMULT shapes** if exported with the current code. **12–48 layers at D=64, P=64** remain **storage‑feasible** with formula counts **0.6–3.5M**. **100×D=64** and **6×D=256, MLP=1024** reach **multi‑million params** but push **formula count and recalc** into ranges where only **LibreOffice batch verification** can justify usability—not Excel docs alone. The **~5M-parameter** neighbourhood is best approached by **width (6×256×1024)** or **depth (~100×64)**, not context extension without retraining.

### Cited Findings

- **CALCULATED** `TinyGPT.n_params()` (configs given in assignment):

| Config | Params | Act. formulas (export layout) | Total populated cells (act + weight) | Sheets (2L+7) |
| --- | ---: | ---: | ---: | ---: |
| 3L / D64 / M128 / P64 (shipped) | 108,381 | 155,621 | 273,118 | 13 |
| 12L / D64 / M128 / P64 | 409,629 | 584,741 | 994,370 | 31 |
| 20L / D64 / M128 / P96 | 679,453 | 1,644,181 | 2,323,634 | 47 |
| 48L / D64 / M128 / P64 | 1,614,621 | 2,301,221 | 3,915,842 | 103 |
| 100L / D64 / M128 / P64 | 3,355,165 | 4,780,581 | 8,135,746 | 207 |
| 6L / D256 / M1024 / P64 | 4,770,333 | 1,032,581 | 5,802,914 | 19 |
| 24L / D64 / M256 / P64 | 1,207,581 | 1,269,701 | 2,477,282 | 55 |

- **MEASURED** MMULT operand sizes in export: Q/K/V/Proj rows are **`MMULT(1×D, D×D)`** array outputs (`src/export.py` `sheet_attention`); MLP **`MMULT(1×D, D×M)`** and **`MMULT(1×M, M×D)`** (`sheet_mlp`); all **≤1,024** output columns—below **16,384** column cap.
- **MEASURED** largest weight slab at **D=256, M=1024**: **W1** is **256×1,024 = 262,144** constant cells per MLP tab—still **≪1,048,576** rows and **≪16,384** cols.
- **ESTIMATE** file size from current book: **~10.5 bytes / populated cell** ⇒ **6L×D256 ≈ 61 MB**; **100L×D64 ≈ 85 MB** (order-of-magnitude; XML compression unmodelled).
- **ESTIMATE** LibreOffice recalc per prompt from user benchmark: **~8.2 s** at 155k formulas ⇒ **~31 s** at 12L (**3.75×** formulas); **~4.2 min** at 100L (**~30.7×** formulas)—**linear formula scaling assumed**, not measured.

### Inferences

| Config | Verdict |
| --- | --- |
| **12L D64 P64** | **Plausible workbook**: **<10⁶** formulas, **~31 s** recalc ESTIMATE, **~4×10⁵** params; 31 sheets ≪ LibreOffice **10,000** sheet cap. |
| **20L D64 P96** | **Plausible but attention-heavy**: **1.64M** formulas; **P=96** adds **+33,920** formulas/layer vs P=64 (**MEASURED pattern** from layout formulas); context cost **~0.7×** adding one layer at P=64. |
| **48L D64** | **Storable; recalc stress**: **2.3M** formulas, **1.6M** params; expect **~multi-minute** LO recalc ESTIMATE. |
| **100L D64** | **Approaches 3.4M params** but **~4.8M** formulas; **depth-only path to 5M params falls short** (needs **~149 layers** by param count, **ESTIMATE** from linear block params). |
| **6L D256 M1024** | **Best ~5M-param fit**: **4.77M params**, **only 1.0M** formulas (width not depth); MMULT/weight grids OK; **~61 MB** file ESTIMATE; risk is **recalc of fat `MMULT` rows**, not shape limits. |
| **24L D64 M256** | **Middle ground**: **1.2M params**, **1.27M** formulas (+**5,440** formulas/layer vs M128 from wider ReLU block, **CALCULATED**). |

**Weight-matrix / MMULT “break” points (not hit by these configs):** `d_model` or `d_mlp` **> ~16,000** would exceed column cap in a single `weights()` row; **MMULT(1×D, D×D)** with **D>16,384** impossible; **`P>~16300`** would make a **single head’s P×P triangle** exceed column width **H×(P+1)**. None apply to assigned sizes.

### Gaps

- No exports were built for **12L+** configs in this pass—**plausible** means “should compile in `export.py` and fit documented caps,” not verified open/recalc.
- **6L×D256** at **~1M** formulas with **256-wide** `MMULT` may hit **Err:538** or RAM limits on weak hardware—**not tested**.

---

## How do block sizes 96, 128, and 160 change formula count relative to depth?

### Takeaway

Because attention stores **two `P×P` triangles per head per layer**, context length enters **quadratically** in attention formulas but depth enters **linearly**. At **H=4, D=64, M=128**, raising **P: 64→96→128→160** increases **per-layer** formulas **~1.71× → 2.63× → 3.71×** vs P=64—each step costs more than stacking **~0.7–1.7 extra layers** at **P=64**.

### Cited Findings

- **CALCULATED** attention-triangle term only at **4 heads**: **2×H×P(P+1)/2 = 2H·P(P+1)/2**:

| P | Triangle formulas (scores+attn, all heads) | MEASURED/CALC per-layer pair (Attn+MLP) | vs P=64 per layer |
| ---: | ---: | ---: | ---: |
| 64 | 16,640 | **47,680** | 1.00× |
| 96 | 37,248 | **81,600** | 1.71× |
| 128 | 66,048 | **125,184** | 2.63× |
| 160 | 103,040 | **176,960** | 3.71× |

- **CALCULATED** full 12-layer formula totals (fixed **12,581** overhead): **584,741 @ P=64**; **991,181 @ P=96**; **1,514,789 @ P=128**; **2,135,981 @ P=160**.
- **MEASURED** current attention sheet: **max_row 971**, **max_col 261** at **P=64** (`llm.xlsx`).

### Inferences

- **Depth vs context trade (H=4, D=64, M=128):** one extra layer **+47,680**; **P=64→P=96** adds **+33,920/layer** (same as **+0.71 layers**); **P=64→P=160** adds **+129,280/layer** (**+2.71 layers**).
- **Approaching 5M parameters**, enlarging **P** without enlarging **D** does **not** add trainable weights (position embeddings are **P×D**, minor vs blocks)—**depth/width** dominate params; long **P** mainly buys **recalc pain**.
- **`RAW=160`** in `export.py` (`prompt scan`) is independent of **`config.block_size`**; `P` must stay **≤ RAW** for token scan consistency.

### Gaps

- **P=128/160** workbooks not exported; row consumption on Attention tabs (**~4× row footprint vs P=64** ESTIMATE from triangle row blocks) still **≪1M rows**.

---

## What is the largest configuration defensible with sources, and what measurement would falsify it?

### Takeaway

**Largest config defensible on documented geometry + export layout + measured 3-layer recalc:** **~6 layers, D=256, MLP=1024, P=64, 4 heads, vocab 29 (~4.77M parameters)**—fits rows/cols, MMULT sizes, and LibreOffice sheet count, with **~1.03M** activation formulas and **~5.8M** populated cells (**CALCULATED**). **Defensible depth-only alternative:** **48–100 layers at D=64, P=64** stays inside grid limits but only **~48L** reaches **~1.6M params**; **100L** still **<5M params** while **~4.8M formulas** make recalc the limiting factor. **Falsification:** export the candidate, open in LibreOffice headless convert (`verify.py`), measure wall-clock and `compare()` error; failure modes are **timeout**, **Err:512/514/538**, or **error > 1e-4**.

### Cited Findings

- Parameter target **~5M** in assignment aligns with **6×D256×MLP1024 = 4,770,333** (`TinyGPT` count above).
- **Ishan Anand** reference (not this repo’s layout): **124M** params, **~1.25 GB** XLSB, **10-token** context — [spreadsheets-are-all-you-need](https://github.com/ianand/spreadsheets-are-all-you-need/) — proves spreadsheet storage of large models in **different format**; does **not** lift LibreOffice recalc guarantees for this **OOXML formula** export.
- **MEASURED** verification path: `src/verify.py` runs `soffice --headless --convert-to xlsx` (600 s timeout) then tensor compare at default **`tol=1e-4`**.

### Inferences

**Recommended upper band (LibreOffice-must-recalculate constraint):**

1. **Primary ~5M-param candidate:** `n_layer=6, d_model=256, d_mlp=1024, n_head=4, block_size=64` — maximise params while keeping formulas **~1M**.
2. **Conservative quality/latency candidate:** `n_layer=12–24, d_model=64, d_mlp=128–256, block_size=64` — **<1.3M** formulas, params **0.4–1.2M**, **ESTIMATE** recalc **~30–90 s**.
3. **Do not recommend without benchmarks:** `n_layer≥48` or **`P≥96` with `n_layer≥20`** — formula counts **>1.6M** with quadratic attention cost.

**Tests that falsify the claim “this sheet is calculable in LibreOffice”:**

| Test | Pass criterion | Failure signal |
| --- | --- | --- |
| `python src/export.py --run … --out build.xlsx` | Exit 0; file opens | Traceback / corrupt XML |
| `soffice --headless --convert-to xlsx build.xlsx` | Completes **<600 s** | Timeout; LO error dialog in log |
| `python src/verify.py --xlsx build.xlsx --run …` | `bad=0`, `worst ≤ 1e-4` | Numeric mismatch / `#VALUE!` |
| Scan max formula length | **<8192** chars/tokens | `#VALUE!` / Err:512 |
| Sample `MMULT` block | Numeric output | Err:502/538 |

### Gaps

- **No timing or export** was run for the **6×D256** candidate in this research pass—the **largest defensible** label means **no documented hard limit is violated**, not **proven sub-minute recalc**.
- **Excel** compatibility for this export remains **secondary** to LibreOffice per project verification story.