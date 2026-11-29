# Deep context drug sheet scale — training

Scope: training recipe for a **deeper pre-norm character transformer** on the symptom→generic-name spelling task (~6k–20k expanded sequences, a few hundred phrases, heavy head on names like acetaminophen and dextromethorphan). The model **does not diagnose, dose, or recommend treatment**; it only spells a name after `|`. **Do not** use label-sentence LM training. Baseline: **3 layers, 4 heads, `d_model` 64, `d_mlp` 128, block 64, dropout 0.1, weight decay 0.1, AdamW lr 3e-3, 8,000 steps, batch 128, seed 2** — best monitor val loss **0.162** at step **7,750** (`model/meta.json`); held-out eval in `model/eval.json` passes all gates with large margins.

**Architecture facts (repo, MEASURED):** `TinyGPT` uses **pre-LayerNorm** blocks (`src/model.py`); loss is masked to tokens **after** `|` only (`src/train.py` `pair_tensors`); empty monitor val returns **∞** (`batched_loss` when `n==0`). Linear init uses **N(0, 0.08)** on weights (`0.02×4`), **not** GPT-2’s depth-scaled residual init. Parameter growth: **+33,472 per layer** at fixed width ([`research_notes/Scaled drug search design/scale.md`](../../Scaled%20drug%20search%20design/scale.md)); **3L → 108,381**, **12L → ~408,629**, **20L → ~677,405**, **48L → ~1,616,821** (CALCULATED from 2L/3L anchors).

---

## What breaks when depth goes to 12, 20, or 48 at this width on a tiny corpus?

### Takeaway

At fixed **d_model=64**, going to **12+ layers** mainly risks **memorization and optimizer–capacity mismatch**, not classic post-LN explosion (this stack is already **pre-norm**). **Symptom echo** (greedy decode repeating symptom letters in the name region) and **head collapse to acetaminophen/dextromethorphan** are the practical failure modes on this corpus—not NaN losses. **48 layers** at ~1.6M parameters is **orders of magnitude wider than the ~few-hundred-phrase association surface**; expect severe overfitting, unstable training without init fixes, and multi-hour CPU runs.

### Cited Findings

- **Pre-norm** at initialization has **well-behaved gradients** versus post-LN; warmup is **not theoretically required** for pre-LN (Xiong et al., 2020) — [On Layer Normalization in the Transformer Architecture](https://arxiv.org/abs/2002.04745).
- At **fixed width**, maximum memorizable dataset size grows **sublinearly in depth**; deeper nets need **more steps** and show **less stable training** in depth sweeps (e.g. failed-run fraction rising with L) — [How Much Information Can We Fit inside a Transformer?](https://arxiv.org/abs/2610.34553).
- **One attention layer can memorize** many facts when parameters scale with facts; **reasoning/generalization** in controlled sequence tasks tends to need **≥2–3 layers** — [What Can Transformer Learn with Varying Depth?](https://proceedings.mlr.press/v235/chen24bp.html); memorization capacity vs depth — [How Much Information Can We Fit inside a Transformer?](https://arxiv.org/abs/2610.34553) (citing Nichani et al., 2025).
- On **small data with repetition**, **shallower models learn faster**; past a budget, **train loss falls while test loss rises** (overfitting) — [Emergent properties with repeated examples](https://arxiv.org/html/2410.07041).
- **4 layers** at fixed step budget can **underperform 3 layers** on small LMs — [Architectural Trade-offs in Small Language Models Under Compute Constraints](https://arxiv.org/html/2512.20877v1).
- **Repo training:** `dominant_names(..., 5)` drops rare tail names per phrase; `expand_train` **upsamples frequent pairs** (`src/train.py`) — MEASURED behaviour, not literature.
- **Successful 3L run:** `n_train` 1,421 rows → **~4k+ expanded sequences**; eval **test_hit_at_1 1.0** on 511 drug-disjoint test rows (`model/eval.json`) — MEASURED (note: high hit@1 reflects qrel membership, not clinical correctness).

### Inferences

| Depth | ~Params | Likely failures on this task (guesses labelled) |
| --- | --- | --- |
| **12** | ~409k | **(Guess)** Lower **test_hit_at_1** while monitor **val_loss** still looks good—memorizes upsampled train templates; **symptom echo** if attention overweights prefix positions at the bar boundary; needs **lower lr** and **longer schedule** vs 3L. |
| **20** | ~677k | **(Guess)** Same as 12, stronger: **majority_match↑, hit@1↓**—model spells frequent head name for many phrases; **demo_top3** may stay high while **pair-disjoint** association fails. |
| **48** | ~1.62M | **(Guess)** **Params ≫ associative degrees of freedom**; training instability without **GPT-2-style 1/√N residual init** (Radford et al., 2019 — not implemented in `src/model.py`); **copy-like** or **single-name** attractor; **CPU time** in the **multi-hour** range at 8k–20k steps. |

- **Symptom-copy pathology** is **not blocked by the loss mask**: symptom tokens still appear in the forward context when predicting name chars (`sequence()` + causal attn). Deeper stacks can **attend across the full prefix** more expressively without additional regularisation.
- **Monitor val** is the **first 512 expanded train sequences**, not drug-disjoint held-out pairs—**do not** treat low val loss alone as success for deep models.

### Gaps

- **No repo runs logged** at 12/20/48L on `data/pairs.tsv` with this seed in committed artefacts.
- **GPT-2 paper** does not report fixed numeric LRs per depth; only “manually tuned” per model size — [Language Models are Unsupervised Multitask Learners](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf).

---

## Pre-norm transformers at this size: learning rate, residual scaling, and warmup

### Takeaway

This codebase is already in the **GPT-2 pre-norm** family (LN → sublayer → residual). **Lower peak learning rate** and **longer linear warmup** (as a fraction of total steps) are the first levers for depth **6–12**; **GPT-2-style residual init scaling (1/√N)** is the main **primary-source** fix missing from `TinyGPT` if depth goes **≥12**. **DeepNorm / ReZero** target **post-LN or extreme depth** and are **optional code changes**, not required for pre-norm at 6–12 layers if LR is reduced.

### Cited Findings

- **GPT-2** moved LayerNorm **before** each sub-block, added **final LN**, and **scaled residual-layer weights at init by 1/√N** (N = number of residual layers) — [Language Models are Unsupervised Multitask Learners](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf); [OpenAI GPT-2 `model.py`](https://github.com/openai/gpt-2/blob/master/src/model.py).
- **Pre-LN** gradients are **well-behaved at initialization**; authors trained pre-LN **without** warmup in their MT experiments — [On Layer Normalization in the Transformer Architecture](https://arxiv.org/abs/2002.04745).
- **Post-LN** needs **warmup**; pre-LN reduces that need but **Adam early-step instability** still motivates warmup in practice — [Understanding the Difficulty of Training Transformers](https://arxiv.org/pdf/2004.08249v3.pdf).
- **ReZero:** \(x_{i+1} = x_i + \alpha_i F(x_i)\), **αᵢ=0** at init → identity stack; enables **very deep** training; reported **faster convergence** on 12-layer LM — [ReZero is All You Need](https://arxiv.org/abs/2003.04887).
- **DeepNorm:** scales residual **before** LN on **post-LN** stacks; α, β depend on depth N — [DeepNet: Scaling Transformers to 1,000 Layers](https://arxiv.org/abs/2203.00555).
- **nanoGPT / reproductions:** **warmup 715**, **max_lr 6e-4**, cosine decay, **wd 0.1**, **β₂=0.95** — [build-nanogpt `train_gpt2.py`](https://github.com/karpathy/build-nanogpt/blob/master/train_gpt2.py) (GPT-2 Small analogue; **not** identical to this 64-d char model).
- **Repo schedule:** linear warmup **200 steps** to peak lr, then cosine to 0 (`src/train.py`); **grad clip 1.0**; AdamW **β₁=0.9, β₂=0.98**.

### Inferences

- **For 6–12 layers without code changes:** use **peak lr 1e-3–1.5e-3** (↓ from 3e-3), **warmup 400–800 steps** (≈2.5–5× the 3L recipe), keep **cosine** and **clip 1.0**. **(Guess)** At **20–48L**, also adopt **1/√(2N)** init on attention output + MLP output projections per GPT-2 text—or use **ReZero** only if init patch is unacceptable for spreadsheet export parity.
- **DeepNorm** is **misaligned** with current **pre-norm** block layout unless the export stack is redesigned — treat as **research fallback**, not default.
- **Longer warmup alone** does **not** fix **tiny-corpus overfitting**; it only stabilises early updates.

### Gaps

- No ablation in this repo linking **0.08 linear init** vs **GPT-2 1/√N** at L>3.
- **Weight tying** (GPT-2 embed ↔ lm_head) is **not** used here; interaction with depth is undocumented.

---

## Heavy head vs long tail: frequent names without forgetting the tail

### Takeaway

Keep the existing **per-phrase top-5 name filter** and **frequency upsampling** for deep training; add **stronger dropout / weight decay**, **more steps with cosine tail**, and **checkpoint selection on `test_hit_at_1` + demo_top3**, not monitor val loss alone. Optionally **cap upsampling** or **mix a uniform phrase sample** each epoch so deep nets see tail names often enough.

### Cited Findings

- **Two-set / repeated sampling** can speed learning on small structured data but **eventually saturates** when the small set is over-repeated — [Emergent properties with repeated examples](https://arxiv.org/html/2410.07041).
- **Repo:** `dominant_names(train_rows, 5)` removes rare names from training rows; `reps_for(count)` adds copies of frequent pairs; `expand_train` cap **250,000** sequences (`src/train.py`).
- **Eval:** `test_hit_at_1` checks greedy spelling ∈ **full qrel** for phrase (includes tail names not in top-5 train filter); `demo_top3_hit` checks ⊆ **train top-3** only (`src/eval.py`).

### Inferences

- **Deep + heavy upsampling (guess):** model becomes a **majority-name spellers**—`test_majority_match` rises, **`test_hit_at_1` falls** on drug-disjoint rows with non-head names.
- **Mitigations (training recipe, no label LM):** (1) keep top-5 filter; (2) **dropout 0.15–0.2** for L≥6; (3) **weight decay 0.1–0.15**; (4) **12k–16k steps** with **earlier cosine floor** or stop when **hit@1 plateaus**; (5) **(Guess)** lower upsampling exponent in `reps_for` or subsample extra copies to **50–70%** of current cap for L≥12; (6) **never** widen to all tail names in training without qrel-aware eval—the 3L recipe **intentionally** dropped rare argmax spellings (`src/train.py` comment).

### Gaps

- No published recipe for **frequency-weighted CE** on **post-bar tokens only** at this parameter scale.
- Optimal **top-k (5 vs 3 vs 8)** for deep models on this TSV **not sweep-logged**.

---

## Eval gates for a larger model

### Takeaway

**Keep all numeric floors in `src/eval.py` unchanged** (user constraint). For deeper models, **tighten monitoring metrics**, not release gates: track **`test_majority_match` vs `test_hit_at_1` gap** and **`test_next_char_accuracy` on drug-disjoint pairs**. **`test_hit_at_1 ≥ 0.15`** is the **non-negotiable association gate** for claiming generalisation beyond the head; **`test_residue_hits == 0`** and **`test_empty_rate` / `test_invalid_rate` caps** are **non-negotiable safety/charset** gates.

### Cited Findings

- **Fixed gates (repo):** `test_next_char_accuracy ≥ 0.30`, `test_hit_at_1 ≥ 0.15`, `demo_top3_hit ≥ 0.80`, `test_empty_rate ≤ 0.02`, `test_invalid_rate ≤ 0.01`, `test_residue_hits == 0` — `src/eval.py` lines 250–261.
- **Successful 3L:** next-char **0.617**, hit@1 **1.0**, demo top-3 **1.0**, empty/invalid **0**, residue **0** — `model/eval.json`.
- Product eval philosophy: **Hit@1 / charset / empty** are release blockers independent of depth — [`research_notes/Symptom text drug suggestions/evaluation.md`](../Symptom%20text%20drug%20suggestions/evaluation.md).

### Inferences

- **Optional stricter internal bar for L≥6 (do not lower public gates):** next-char **≥ 0.45**, demo_top3 **≥ 0.90**, hit@1 **≥ 0.20** on drug-disjoint test—**only as CI targets**, not relaxed alternatives.
- **Do not lower** to pass: **`test_hit_at_1`**, **`demo_top3_hit`**, **residue/empty/invalid**—a deep model that passes **demo_top3** and **next-char** but fails **hit@1** is **memorising the head**, not the association task.
- **`test_next_char_accuracy`** alone **must not** define success: high next-char can coexist with **wrong greedy full string** on held-out **(phrase, name)** rows.

### Gaps

- No stratified gate table (ambiguous vs unambiguous phrases) in CI today.

---

## Recommended configurations and CPU training time

### Takeaway

**Primary:** **6 layers**, same width/heads/block, **lr 1e-3**, **warmup 500**, **dropout 0.15**, **12,000 steps**, **wd 0.1**, batch **128**—deep enough to beat the 3L ceiling, small enough for ~**10⁵** params and minutes-scale CPU. **Fallback if loss spikes, NaNs, or hit@1 collapses:** **4 layers**, **lr 2e-3**, **warmup 300**, **dropout 0.1**, **8,000 steps** (nearest stable neighbour to the known 3L recipe), or **6 layers** at **lr 6e-4** + **warmup 800**. **Avoid 48L** on this corpus unless init is patched (GPT-2 **1/√N**) and **multi-hour** training is acceptable.

### Cited Findings

- **~108k params / 8k steps:** “few minutes” on CPU (project README; **3L** `model/meta.json`).
- **~207k params, 2k steps:** ~**45 s** CPU (myGPT Shakespeare) — [Training on a real text file](https://egde.github.io/mygpt/17_training_on_real_text.html).
- **~824k params, 4k steps:** **14.5 min** on 4-core CPU — [Neural-Labs/tiny-llm](https://huggingface.co/Neural-Labs/tiny-llm).
- **Repo uses 2 CPU threads** for training (`torch.set_num_threads(2)` in `src/train.py`).

### Inferences — configurations

| | **Primary** | **Fallback (divergence)** |
| --- | --- | --- |
| **layers / heads / d / mlp** | 6 / 4 / 64 / 128 | 4 / 4 / 64 / 128 |
| **block** | 64 | 64 |
| **dropout** | 0.15 | 0.10 |
| **AdamW lr** | **1e-3** | **2e-3** (or **6e-4** if unstable at 6L) |
| **weight decay** | 0.1 | 0.1 |
| **warmup steps** | 500 | 300 (4L) or 800 (6L low-lr) |
| **total steps** | 12,000 | 8,000 |
| **batch** | 128 | 128 |
| **seed** | 2 (match baseline) | 2 |
| **~params** | ~175k (CALCULATED) | ~142k |
| **Checkpoint rule** | min monitor val **and** require `eval_pairs` pass | same |

**Command sketch (primary):**

```bash
python src/train.py --corpus data/pairs.tsv --out runs/deep6 \
  --layers 6 --heads 4 --d 64 --mlp 128 --block 64 \
  --dropout 0.15 --lr 1e-3 --wd 0.1 --steps 12000 --bs 128 --seed 2
python src/eval.py --run runs/deep6 --corpus data/pairs.tsv
```

### Inferences — CPU wall time (ORDER OF MAGNITUDE, not benchmarked here)

Assume ~**3–8 minutes** for **3L / 108k / 8k steps** (README + meta). Scale ~linearly with **layers × params × steps**:

| Config | Steps | **Estimated CPU time** |
| --- | --- | --- |
| 6L / ~175k | 8,000 | **~8–20 min** |
| 6L / ~175k | 12,000 | **~12–30 min** |
| 6L / ~175k | 20,000 | **~20–50 min** |
| 12L / ~409k | 8,000 | **~25–60 min** |
| 12L / ~409k | 20,000 | **~1–2.5 h** |
| 48L / ~1.62M | 8,000 | **~1.5–4 h** |
| 48L / ~1.62M | 20,000 | **~4–10 h** |

Faster hardware or more threads than the repo default will shift these down; **attention O(T²)** at T=64 dominates per-step cost.

### Gaps

- No timed runs for **6L/12L** on `pairs.tsv` in committed logs.
- **Spreadsheet export recalc** grows with layers (~+47,680 formulas/layer) — training time is separate from sheet UX ([`scale.md`](../../Scaled%20drug%20search%20design/scale.md)).

---

## Synthesis for report writer

- **Target depth for “much deeper” without copy collapse:** **6 layers primary**, **4 layers fallback**, **12 layers experimental** with **lr ≤1e-3** and **init patch**; **48 layers not recommended** on this corpus without architectural changes.
- **Stability (cited):** pre-norm + **lower lr + longer warmup**; **GPT-2 1/√N init** if depth ≥12; ReZero/DeepNorm are secondary.
- **Data (repo + cited):** keep **top-5 + upsampling**; fight head collapse with **dropout, WD, checkpoint on hit@1**, optional **less upsampling** for deep runs.
- **Success:** all existing **`eval.py` gates**; **`test_hit_at_1`** is the association gate that must not be lowered; optional **stricter internal** next-char/demo targets only.