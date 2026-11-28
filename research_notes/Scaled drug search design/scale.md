# Scaled drug search design — formula transformer limits

Research scope: how far a character-level transformer can grow when every activation is a spreadsheet formula, using the current `excelllm` workbook (2 layers, 4 heads, `d_model` 64, `d_mlp` 128, block size 64, vocab 29) as the baseline. Output is a **drug-name spelling**, not a dose or treatment. Pattern reference only: Ishan Anand’s [Spreadsheets-are-all-you-need](https://github.com/ianand/spreadsheets-are-all-you-need/) (GPT-2 in Excel). Facts from `llm.xlsx` were counted locally in November 2026; extrapolations are labelled **ESTIMATE**.

**Baseline (MEASURED on `llm.xlsx`)**

| Quantity | Value |
| --- | --- |
| File size | 1,961,107 bytes (~1.96 MB) |
| Formula cells | 107,398 |
| Numeric weight cells | 79,225 (7,641 of these also carry formulas per README’s ~74,909 parameter count) |
| Training parameters (`model/meta.json`) | 74,909 |
| Tabs | 9 (Prompt, Tokens, Embeddings, 2×(Attention+MLP), Logits, How it works) |
| Per-layer formula load | Layer *N* Attention: **30,720**; Layer *N* MLP: **16,960** (MEASURED) |
| Non-layer formula load | **12,038** (Prompt + Tokens + Embeddings + Logits; MEASURED) |

---

## How do formula counts and file size grow when layers go from 2 → 3 or 4 and heads go from 4 → 8 (block size 64)?

### Takeaway

Each extra transformer block adds **~47,680 formula cells** and **~33,472 trainable weights** at fixed `d_model`/`d_mlp`/P=64. Doubling heads to 8 adds **~16,896 formulas per attention tab** (~55% more attention formulas per layer). Attention’s **P×P causal triangles** dominate: **2,080 scored cells per head per layer** (scores + softmax), i.e. **16,640 per layer at 4 heads**, **33,280 at 8 heads**. Even a 4-layer / 8-head build stays under **~3×** today’s formula count and far below worksheet size limits; **recalculation time** is the practical ceiling, not grid capacity.

### Cited Findings

- **MEASURED** current workbook: 107,398 formulas; file 1.96 MB (`llm.xlsx`, counted via openpyxl November 2026).
- **MEASURED** per-sheet formulas: Prompt 194; Tokens 1,092; Embeddings 4,160; Layer 1 Attention 30,720; Layer 1 MLP 16,960; Layer 2 Attention 30,720; Layer 2 MLP 16,960; Logits 6,592.
- **MEASURED** each attention layer implements **P×P triangles per head** for both scores and attention weights (`src/export.py` lines 357–403); with P=64 this is Σ_{p=0}^{63}(p+1) = **2,080** cells per matrix per head.
- **CALCULATED** parameter growth from `TinyGPT` layout (`src/model.py`): 2 layers → **74,909**; 3 layers → **108,381**; 4 layers → **141,853** (matches `model/meta.json` at 2 layers).
- **ESTIMATE** formula totals (same export layout, P=64, vocab 29): 2L/4H **107,398** (matches); 2L/8H **141,190**; 3L/4H **155,078**; 3L/8H **205,766**; 4L/4H **202,758**; 4L/8H **270,342**. Extra layer increment: **+47,680** formulas; 4H→8H on 2 layers: **+33,792** formulas.
- **ESTIMATE** file size (linear scale from measured bytes/formula+weight footprint): 3L/4H **~2.8 MB**; 4L/4H **~3.7 MB**; 2L/8H **~2.6 MB**; 4L/8H **~4.9 MB** — rough only; XML compression and formatting drift are not modelled.
- **ESTIMATE** widest attention sheet at 8 heads: **8 × (P+1) ≈ 520** data columns plus `d_model` blocks — still ≪ Excel/LibreOffice **16,384** column cap.
- Ishan Anand’s GPT-2 Small sheet: **124M parameters**, **~1.25 GB** XLSB, **12** transformer blocks, **10-token** context — [GitHub README](https://github.com/ianand/spreadsheets-are-all-you-need/); [Ars Technica](https://arstechnica.com/information-technology/2024/03/once-too-scary-to-release-gpt-2-gets-squeezed-into-an-excel-spreadsheet/); [AI Engineer talk](https://ai.engineer/talks/NamKkerrlnQ-spreadsheets-are-all-you-need-decoding-decoder) (150+ tabs cited). `excelllm` is ~**1,660×** fewer parameters and ~**640×** smaller file, with **6.4×** longer context (64 vs 10 tokens).

### Inferences

| Change | Δ formulas (ESTIMATE) | Δ params (CALCULATED) | Δ tabs |
| --- | --- | --- | --- |
| 2L → 3L | +47,680 (+44%) | +33,472 | +2 |
| 3L → 4L | +47,680 (+31%) | +33,472 | +2 |
| 4H → 8H (2L) | +33,792 (+31%) | 0 (head dim shrinks: 16→8) | 0 |
| 4L + 8H vs baseline | +163,344 (+152%) | +66,944 | +4 |

- **Attention triangles scale O(P² × H × L)**. Raising **block size** later would hurt more than adding layers at P=64 (each +1 in P adds ~(2P+1) cells per head per score/attn grid).
- **MLP tabs scale O(P × (D + M) × L)** with array `MMULT` rows; cheaper than attention at this P.
- **File size** tracks both formula XML and embedded constants; doubling layers adds ~33k new floats in parameter blocks plus ~48k formula strings — expect **sub-linear** growth vs Anand’s megasheet because weights live in compact tables, not one cell per GPT-2 parameter.
- **Practical design band** before UX pain: **3–4 layers** and **4–8 heads** at P=64 remain inside spreadsheet geometry; **8 heads** is sensible only if training uses the smaller per-head dimension (d_head=8) and quality gains justify **~30–50%** more recalc work.

### Gaps

- **ESTIMATE** file sizes were not validated by exporting 3L/4L/8H workbooks in this pass.
- LibreOffice recalculate latency at larger sizes is **user-reported** (“a few seconds” at baseline); no timed benchmark was recorded in repo artefacts for this research pass.
- Excel vs LibreOffice may diverge on array `MMULT` edge cases (`README.md` notes limited Excel testing).

---

## What Excel and LibreOffice limits matter for sheet size, formula length, and calculation time?

### Takeaway

Grid and formula **hard caps are not binding** for plausible `excelllm` scales (hundreds of thousands of formulas, not millions). **Formula length / nesting**, **64-bit memory**, **15-digit floating precision**, and **full-workbook recalculation latency** matter first. Use **manual calculation** during editing (Anand’s pattern; Microsoft guidance for >~1s recalc).

### Cited Findings

**Worksheet / workbook (Excel)**

- **1,048,576 rows × 16,384 columns** per sheet; **32,767** characters per cell; workbook sheets limited by memory — [Excel specifications and limits](https://support.microsoft.com/en-us/excel/excel-specifications-and-limits).
- **8,192** characters per formula; **16,384** bytes internal formula length; **64** nested functions; **255** function arguments — same source.
- **15 significant digits** numeric precision; IEEE-style min/max magnitudes documented in calculation table — same source.
- **65,490** unique cell formats per workbook — same source (conditional formatting on large ranges matters).
- Excel recalc UX: **<0.1 s** feels instant; **1–10 s** pushes users toward **manual calculation**; **>10 s** risks abandonment — [Improving calculation performance](https://learn.microsoft.com/en-us/office/vba/excel/concepts/excel-performance/excel-improving-calculation-performance).
- Manual vs automatic recalc controls — [Change formula recalculation](https://support.microsoft.com/en-us/excel/change-formula-recalculation-iteration-or-precision-in-excel).
- Microsoft recommends avoiding huge **array/mega-formulas** where possible — [Improving calculation performance](https://learn.microsoft.com/en-us/office/vba/excel/concepts/excel-performance/excel-improving-calculation-performance).

**LibreOffice Calc**

- **1,048,576 rows × 16,384 columns**; up to **10,000** sheets per workbook (Calc Guide 26.2) — [Calc Guide Ch.1](https://books.libreoffice.org/en/CG262/CG26201-Introduction.html).
- **8,192 internal tokens** per formula → `#512 Formula overflow` — [Calc error codes](https://help.libreoffice.org/latest/en-US/text/scalc/05/02140000.html).
- **255** arguments per function (individual functions may cap lower) — [Calc functions PDF](https://documentation.libreoffice.org/assets/Uploads/Documentation/en/CG4.1/PDF/CG4116-CalcFunctions.pdf).
- Double-precision float behaviour (cumulative rounding) documented — [Calc Guide Ch.9](https://books.libreoffice.org/en/CG262/CG26209-FormulasAndFunctions.html).

**This project’s formula shapes**

- Typical attention score cell: `=SUMPRODUCT(q_range,k_range)*scale` (short).
- Softmax row: `EXP`, `MAX`, `SUMPRODUCT` over growing ranges — length grows with **O(p)** in row index **p**, not with layer count; at p=63 still well under 8,192 characters (`src/export.py`).
- `MMULT` uses **legacy array formulas** per position row (`src/export.py` `block(..., array=True)`).

### Inferences

| Risk | Severity at 2L/4H baseline | Severity at 4L/8H ESTIMATE |
| --- | --- | --- |
| Row/column exhaustion | Very low | Low |
| Formula overflow 8,192 chars | Very low | Low |
| 15-digit precision / softmax | Low (watch extreme logits) | Low–medium |
| Cell format limit 65,490 | Low if styles reused (`export.py` centralises fonts/fills) | Medium if per-cell styling grows |
| Recalc time | User-reported few seconds LO | Likely multi-second to tens of seconds |
| RAM/open file | ~2 MB trivial | ~5 MB still trivial |

- **Dependency depth**: Tokens → Embeddings → Layer tabs → Logits → Tokens (argmax chain) creates a **long cross-sheet chain**; LibreOffice/Excel must topological-sort **~10⁵** nodes — aligns with Microsoft’s “large formula count” recalc guidance.
- **Ishan Anand** ships GPT-2 with **manual calculation** recommended because Excel can lock up — [YouTube demo](https://www.youtube.com/watch?v=yjD2n_e9E3w). Same operational pattern applies when scaling `excelllm`.
- **No circular references**: generation is acyclic by construction (`sheet_about` text in `export.py`); do not enable iterative calculation.

### Gaps

- Hard **maximum formula count per workbook** is not published as a number; both vendors say “memory limited.”
- Multithreaded recalc behaviour for massive `SUMPRODUCT`/`MMULT` grids on LibreOffice vs Excel 365 was not benchmarked here.
- Anand uses **XLSB**; `excelllm` uses **XLSX** (larger on disk; open XML parse cost may differ).

---

## What published tiny-transformer sizes train on a few thousand short sequences on CPU in minutes?

### Takeaway

Character-level GPTs from **~10⁵–10⁶ parameters** routinely train on **10³–10⁶** token windows on **laptop CPU in ~1–15 minutes**. The current **74,909-parameter** symptom→spelling model sits at the **small end** of that band; adding layers/heads moves toward **10⁵–1.4×10⁵** params but stays CPU-friendly if sequence count stays in the low thousands.

### Cited Findings

- **This repo (`model/meta.json`)**: **74,909** params; **1,098** train / **511** val symptom–name pairs; README states training **“a few minutes on a CPU”** — project `README.md`.
- **myGPT Ch.17**: **207,296** params (4 layers, 4 heads, embed 64, seq 64); **2,000** AdamW steps on Tiny Shakespeare (~1.1M chars) in **~45 s** wall time on a typical laptop CPU (author-reported trace) — [Training on a real text file](https://egde.github.io/mygpt/17_training_on_real_text.html).
- **LLM-curriculum `tiny_pretrain.py`**: **~0.9M** params (4 layers, 4 heads, D=128, T=128); **~2 minutes** on 8-core CPU — [GitHub source](https://github.com/chris-wozniczek/LLM-curriculum/blob/6fe63774/labs/tiny_pretrain.py).
- **deepseed-training “Tiny Transformer”**: **112k** params; **~1–2 min** on CPU/MPS; Tiny Shakespeare — [commit message / dashboard](https://github.com/sugeerth/deepseed-training/commit/9e20b33918ac0f314cf25d9bf9cabd58e7086600); [project page](https://sugeerth.github.io/deepseed-training/tiny.html).
- **Neural-Labs/tiny-llm**: **824,120** params; **12,000** dialogues; **4,000** steps; **14.5 min** on **4-core CPU** — [Hugging Face model card](https://huggingface.co/Neural-Labs/tiny-llm).

### Inferences

| Target config | Params (CALCULATED) | Training expectation |
| --- | --- | --- |
| 2L/4H (current) | 74,909 | Minutes on CPU (observed project default) |
| 3L/4H | 108,381 | Low single-digit minutes if steps unchanged |
| 4L/4H | 141,853 | Still ≪ 207k Shakespeare run; likely **<2 min** class on modern laptop |
| 4L/8H | 141,853 | Same params as 4L/4H; slightly more FLOPs per step |

- **Data size** here (~5k pair rows expanded in training, thousands of sequences) matches the **“few thousand short sequences”** regime; scaling **layers/heads** increases **per-step** cost more than **dataset** cost.
- **8 heads** with fixed `d_model` reduces **d_head**; optimisation may need slightly more steps or tuned LR — not documented in this pass.
- Spreadsheet export size is **decoupled** from training time; train PyTorch first, then `export.py`.

### Gaps

- No public paper ties **spreadsheet formula count** to **trainability**; training evidence is from PyTorch analogues only.
- Symptom–pair corpus is **pair-weighted**, not raw token count like Shakespeare; wall times for retrained 3L/4L checkpoints were not run in this research pass.

---

## How can one spreadsheet show more than one drug-name spelling without a second full forward pass?

### Takeaway

A **single unrolled forward pass** already computes **full logits at every position** along the greedy path. You can surface **alternative next characters** or **calibrated probabilities** from the **Logits** tab without re-running layers. **Multiple complete drug-name spellings** need either **(a)** a **lookup of associated names** from the pair file (same symptom text), **(b)** **parallel decode columns** that branch after the symptom prefix (beam-lite), or **(c)** **duplicate rank columns** only where the greedy path is fixed — not a second full stack from Embeddings unless branches diverge in token history.

### Cited Findings

- Generation is **non-iterative**: position *t* reads only earlier positions; “generation is a chain of ordinary formulas” — `src/export.py` `sheet_about`.
- **Greedy decode**: `Tokens` column D pulls `Logits!argmax` for prior position (`src/export.py` lines 248–268).
- **Logits tab** already exports **softmax probabilities** “for display only” (`probs` block, `src/export.py` lines 516–531) plus **top probability** per row — same forward values as argmax.
- **Eval** tracks **Hit@1** vs pair file and **demo top-3** against the **three most common** training names per phrase (`dominant_names`, `eval.py` — not a second model forward pass).
- Anand’s sheet: **one predicted next token** per prompt extension; multiple outputs would require multiple calculate columns or manual token forcing — [AI Engineer talk](https://ai.engineer/talks/NamKkerrlnQ-spreadsheets-are-all-you-need-decoding-decoder) (single next-token prediction UI).

### Inferences

**Option A — Pair-file alternates (simplest, no extra MMULT)**  
- Match cleaned symptom text to a static table (phrase → top 3 generic names by count).  
- Show **primary = model greedy spelling**, **alternates = training distribution**.  
- Aligns with `dominant_names(..., k=3)` in `src/train.py` and eval **top3** logic.  
- **Not** neural samples; associations from public label statistics.

**Option B — Same forward pass, richer Logits UI**  
- For the first model-chosen position after `|`, list **top-k letters** via `LARGE`/`MATCH` on the existing probability row (29 logits).  
- Cheap; shows **local** ambiguity only, not full multi-letter names.

**Option C — Beam-lite columns on Prompt/Tokens**  
- Symptom prefix is identical for all hypotheses → **one** pass through Embeddings and layers **until the first branching drug letter**.  
- After branch point, add columns `D_alt2`, `D_alt3` reading `LARGE(2)`, `LARGE(3)` instead of `MAX` for suffix positions **only if** those suffix logits were computed against the same prefix — **false** once later tokens feed back into attention via `Tokens!E`.  
- Correct beam needs **K parallel token columns** feeding **K parallel residual streams** (duplicate activation columns or sheets) — **K×** suffix cost, not a second full 2-layer pass from scratch but **multiplies generation subgraph**.

**Option D — Multiple spellings as ranked full strings from training only**  
- `PROPER` concatenation on Prompt shows one string today (`sheet_front`).  
- Additional cells can list **#2 / #3** names from the pair table while keeping the green primary as the formula output.

**Recommendation for product**  
- **One neural spelling** (current) + **two association alternates** from pair counts = **one forward pass**, matches “output is a spelling not treatment,” and mirrors eval’s top-3 framing.  
- True **neural top-3 spellings** need **Option C** with small K (2–3) after `|`, accepting **~K×** suffix formula columns or extra narrow tabs.

### Gaps

- No implemented **beam columns** in `export.py` yet; Option C is design-only.
- **Pair alternates** may list names the model would never generate; UI must label them as **associated spellings from labels**, not second opinions from the transformer.
- **Stochastic** sampling (`RAND`) is poor spreadsheet UX and non-deterministic across recalc — not recommended.

---

## Cross-reference: Anand pattern vs `excelllm`

| Aspect | Spreadsheets-are-all-you-need (GPT-2 Small) | excelllm (current) |
| --- | --- | --- |
| Params | 124M | 74,909 (MEASURED) |
| File | ~1.25 GB XLSB | ~1.96 MB XLSX (MEASURED) |
| Context | 10 tokens | 64 positions |
| Layers | 12 | 2 |
| Attention layout | Per-head sheets in demo | P×P triangles per head on layer tab |
| Training in sheet | Inference only | Inference only |
| Manual calc | Strongly recommended | Sensible at scale |

Sources: [GitHub](https://github.com/ianand/spreadsheets-are-all-you-need/); [Tom's Hardware](https://www.tomshardware.com/tech-industry/artificial-intelligence/chatgpts-ancestor-gpt-2-jammed-into-125gb-excel-sheet-llm-runs-inside-a-spreadsheet-that-you-can-download-from-github); local `README.md` and `llm.xlsx` counts.