# Deep context drug sheet scale

## What block size fits a 20-letter name tail plus an 80–120 character two-turn complaint?

### Takeaway

Keep **`NAME_ROOM = 22`** (bar + up to 20 name letters + ending `.`). Use **`block_size = 128`** for an ~80–100 character symptom span (symptom cap **106**), or **`block_size = 144`** if the combined complaint must reach **120** characters (symptom cap **122**). At the current default **`block_size = 64`**, **`symptom_cap(64) = 42`**.

### Cited Findings

- **`NAME_ROOM = 22`** reserves the tail after symptom letters for `|`, up to **20** name letters, and the ending `.` — [src/vocab.py](file:///Users/liamle/Downloads/projects/excel-llm/src/vocab.py) (lines 9–11, 63–64).
- **`symptom_cap(block) = block - NAME_ROOM`**; **`test_room_matches_block`** asserts **`symptom_cap(64) == 42`** — [src/pairs.py](file:///Users/liamle/Downloads/projects/excel-llm/src/pairs.py) (lines 43–44), [src/test_pairs.py](file:///Users/liamle/Downloads/projects/excel-llm/src/test_pairs.py) (lines 78–80).
- The sheet uses the same cap: **`cap = max(0, P - NAME_ROOM)`** when `|` is in the vocabulary — [src/export.py](file:///Users/liamle/Downloads/projects/excel-llm/src/export.py) (lines 263–264).
- Training default is **`T = a.block or 64`** for the symptom task — [src/train.py](file:///Users/liamle/Downloads/projects/excel-llm/src/train.py) (line 107).
- **`sequence()`** lays out **`[0] + symptom_ids[:cap] + [bar] + name_ids + [0]`**, clipped to **`block + 1`** — [src/pairs.py](file:///Users/liamle/Downloads/projects/excel-llm/src/pairs.py) (lines 87–101).
- In **`data/pairs.tsv`** (5111 rows, Nov 2026 snapshot in repo), **no generic name exceeds 19 characters** (`count>20` = 0); longest examples include **`hydrochlorothiazide`** (19) — computed from [data/pairs.tsv](file:///Users/liamle/Downloads/projects/excel-llm/data/pairs.tsv).

**Block sizing table (symptom letters only, `NAME_ROOM` fixed at 22):**

| `block_size` | `symptom_cap` | Fits longest training form (49 ch) | Fits ~80 ch complaint | Fits ~120 ch complaint |
| ---: | ---: | :---: | :---: | :---: |
| 64 (current) | 42 | no | no | no |
| 96 | 74 | yes | no | no |
| 128 | 106 | yes | yes | no |
| 144 | 122 | yes | yes | yes (tight) |

— derived from `symptom_cap()` in [src/pairs.py](file:///Users/liamle/Downloads/projects/excel-llm/src/pairs.py).

### Inferences

- **128** is the smallest round block that clears **~100** characters of symptom text while keeping the existing **20-letter** name tail contract.
- **144** is the safer export/train target when product copy allows **120** characters of complaint text in one A1 prompt.
- Raising block size increases **`wpe`** rows and every layer’s **P×P** attention triangle in the spreadsheet ([src/export.py](file:///Users/liamle/Downloads/projects/excel-llm/src/export.py) sheet layout); that cost is independent of whether training uses the extra positions.

### Gaps

- No checked-in benchmark for **`.xlsx` file size** at `block_size` 128 or 144 (only notes for block 64 scaling exist under `research_notes/Scaled drug search design/`).
- Repo training runs observed here used **`block=64`** only; no empirical val-loss curve for longer blocks.

---

## Which demo sentences sit near the cap, and which multi-symptom phrases are truncated today?

### Takeaway

**Eval and training demo strings are far below the 42-character cap** (longest bundled demo is **29** characters). Truncation today hits **template sentences** for **three-keyword phrases**, not the short keyword columns in **`pairs.tsv`**.

### Cited Findings

- **`pairs.tsv` keyword phrases**: **min length 3, max 34**, p95 **24** (5111 rows) — [data/pairs.tsv](file:///Users/liamle/Downloads/projects/excel-llm/data/pairs.tsv).
- **`forms_for()`** expands phrases into **11,907** training strings; **max length 49**; **415** forms are **≥38** characters; **79** forms are **>42** and would truncate at **`block=64`** — computed via [src/pairs.py](file:///Users/liamle/Downloads/projects/excel-llm/src/pairs.py) `forms_for()`.
- **`SYMPTOM_PROMPTS`** in training samples: longest is **`'i have a headache and a fever'`** (29 characters) — [src/train.py](file:///Users/liamle/Downloads/projects/excel-llm/src/train.py) (lines 15–18).
- **`DEMOS`** in eval: longest is **`'i have a sore throat'`** (20 characters) — [src/eval.py](file:///Users/liamle/Downloads/projects/excel-llm/src/eval.py) (lines 31–42).
- **`test_forms_are_short_templates`** only asserts **`user_prompt('headache fever')`** length **`<= symptom_cap(64)`** (29 ≤ 42) — [src/test_pairs.py](file:///Users/liamle/Downloads/projects/excel-llm/src/test_pairs.py) (lines 37–39).

**Truncated today (`>42` chars) — unique longest templates (38 unique strings, 79 row-expanded copies):**

| Len | Truncated training sentence (template) | Keyword phrase in `pairs.tsv` |
| ---: | --- | --- |
| 49 | `i have discomfort and congestion and constipation` | `discomfort congestion constipation` |
| 48 | `i have rhinitis and conjunctivitis and urticaria` | `rhinitis conjunctivitis urticaria` |
| 45–46 | `i have … and … and …` triple-keyword `i have` forms | e.g. `heartburn indigestion bloating`, `pneumonia bronchitis sinusitis` |
| 43–44 | same pattern for other triples | e.g. `hypertension edema discomfort`, `psoriasis dermatitis itching` |

Full list of **38** unique over-cap forms was generated from [data/pairs.tsv](file:///Users/liamle/Downloads/projects/excel-llm/data/pairs.tsv) + [src/pairs.py](file:///Users/liamle/Downloads/projects/excel-llm/src/pairs.py) (Nov 2026).

**Near cap (38–42) examples still fitting at `block=64`:**

- `arthritis and dermatitis and psoriasis` (38, keyword-only form)
- `i have an itching and a conjunctivitis` (38)
- `i have bloating and headache and aches` (38)

### Inferences

- The **multi-symptom pressure** is almost entirely from **`forms_for()`** sentence templates (`i have a … and a …` on 2-word non-bigrams, and **`i have … and … and …`** on 3+ keyword phrases), not from stored label prose (consistent with [src/pairs.py](file:///Users/liamle/Downloads/projects/excel-llm/src/pairs.py) module docstring).
- Shipped **demo/eval prompts do not exercise** the 38–49 character regime; a longer-context claim would fail those demos alone.

### Gaps

- No production model log showing greedy output on the **79** truncated forms at `block=64` (would require a trained checkpoint in this environment).

---

## How should a second turn be encoded with the current character vocabulary?

### Takeaway

Use **one A1 string**: append turn 2 after a **single space** with no new separator. **`clean_prompt`** and Excel **`TRIM`/`LOWER`** already normalize spaces. Keep **`|`** exclusively as the **name boundary** (sheet-inserted, never typed). **Loss stays on name letters and the final `.` only** via existing **`pair_tensors()`** masking.

### Cited Findings

- Vocabulary for symptom training: **`chars = ' abcdefghijklmnopqrstuvwxyz|'`** — space, **a–z**, and **`|`** — [src/train.py](file:///Users/liamle/Downloads/projects/excel-llm/src/train.py) (line 98).
- **`clean_prompt`**: lowercase, collapse runs of spaces, strip; drop unknown chars, `.`, and **any typed `|`** — [src/vocab.py](file:///Users/liamle/Downloads/projects/excel-llm/src/vocab.py) (lines 22–36); sheet scan mirrors this and rejects typed `|` — [src/export.py](file:///Users/liamle/Downloads/projects/excel-llm/src/export.py) (lines 256–257).
- Sheet inserts **`|` at position `cap+1`** after the last kept symptom letter — [src/export.py](file:///Users/liamle/Downloads/projects/excel-llm/src/export.py) (lines 287–291); **`greedy()`** matches training — [src/vocab.py](file:///Users/liamle/Downloads/projects/excel-llm/src/vocab.py) (lines 63–78).
- **`pair_tensors()`** sets **`Y = -100`** everywhere except from **`ids[cut+1:]`** where **`cut = ids.index(bar)`** — only drug-name tail is supervised — [src/train.py](file:///Users/liamle/Downloads/projects/excel-llm/src/train.py) (lines 58–73); same mask in **`pair_next_char()`** — [src/eval.py](file:///Users/liamle/Downloads/projects/excel-llm/src/eval.py) (lines 151–157).

**Concrete token layout (unchanged semantics, longer cap):**

```text
position:  0    1 … cap        cap+1   cap+2 … cap+1+len(name)   last
token:     .    symptom…       |       name letters…           .
source:    fixed  user/teacher  sheet   teacher / greedy        teacher / greedy
loss:      no     no           no      yes (name + ending .)     yes on '.' only
```

**Chat-style prompt format (product + training, no new vocab symbol):**

1. **Turn 1** (user): short symptom clause, e.g. `i have a headache and a fever` (29 ch).
2. **Turn 2** (user): follow-up in the same clause style, e.g. `my throat is sore too` (20 ch).
3. **Encoded prompt** (single string for `sequence` / A1): **`i have a headache and a fever my throat is sore too`** (51 ch with one space — no punctuation required).

For **teacher forcing** on two-turn data without storing narrative labels:

- Build strings as **`{user_prompt(phrase)} {paraphrase_tail}`** where `paraphrase_tail` is a second template from **`PARAPHRASE`** or a second keyword form, still keyword-derived (per [src/pairs.py](file:///Users/liamle/Downloads/projects/excel-llm/src/pairs.py) lines 22–40, 51–75).
- **Do not** add newline, colon, or digit separators unless vocabulary is extended; they are stripped or dropped today.

### Inferences

- A **“chat” UX** in Excel is **append-to-A1**, not a separate turn token; attention must carry **early turn-1 tokens** to the name span after **`|`**.
- Reusing **`|`** as a turn delimiter would break **`pair_tensors()`**, **`greedy()`**, and the Tokens sheet logic.

### Gaps

- No implemented **`expand_train()`** branch yet that synthesizes two-turn strings; only single `user_prompt(phrase)` per pair is used today — [src/train.py](file:///Users/liamle/Downloads/projects/excel-llm/src/train.py) (lines 39–44).

---

## What fails if block size grows but training sentences stay short?

### Takeaway

The spreadsheet and model **allocate** longer **`wpe`** and attention, but **optimization and eval stay dominated by ≤35-character sentences**. Long-context behaviour **will not prove itself** without longer training strings and **context-sensitive eval pairs**.

### Cited Findings

- With current templates, **6,496 / 11,907** forms (54.6%) are **≤15** characters; only **79** exceed 42 — distribution computed from [src/pairs.py](file:///Users/liamle/Downloads/projects/excel-llm/src/pairs.py) + [data/pairs.tsv](file:///Users/liamle/Downloads/projects/excel-llm/data/pairs.tsv).
- **`Config(block_size=T)`** sizes **`wpe`** to **T** positions — [src/model.py](file:///Users/liamle/Downloads/projects/excel-llm/src/model.py) (lines 17–20); export writes **`wpe.weight[:P]`** — [src/export.py](file:///Users/liamle/Downloads/projects/excel-llm/src/export.py) (line 333).
- Causal attention cost per layer scales as **O(P²)** in the sheet’s **P×P** triangles — [src/export.py](file:///Users/liamle/Downloads/projects/excel-llm/src/export.py) (attention sheet, ~lines 384–429).
- Eval gates (**`demo_top3_hit`**, **`test_hit_at_1`**) use **`user_prompt(phrase)`** and **`DEMOS`**, all **well under 42** characters — [src/eval.py](file:///Users/liamle/Downloads/projects/excel-llm/src/eval.py) (lines 197–225).

### Inferences

- **Tail position embeddings** (indices **~43–P**) receive little gradient if sequences rarely reach them.
- **Attention patterns** may ignore distant symptom tokens because almost all supervised name spans sit after **short** prefixes.
- **Export size and recalc time** rise with **P** even if users still type 15-character complaints.
- **False confidence**: `block=144` with `block=64` training distribution would pass existing **demo** thresholds while **failing** on the **49-character** triple-keyword templates.

### Gaps

- No ablation in-repo comparing **same weights** trained at `block=128` with vs without over-42 **forms** included in `expand_train()`.

---

## Proposed sequence layout and eval sentences to prove longer context is used

### Takeaway

Adopt **`block_size = 128`** (or **144** for a 120-character budget), keep the **`[. symptom… | name… .]`** layout, add **two-turn append training**, and add an eval split that compares **full** vs **truncated** prompts on **triple-keyword** phrases where truncation drops a **distinct** keyword.

### Cited Findings

- Longest realistic single-template strings in corpus expansion top out at **49** characters — [src/pairs.py](file:///Users/liamle/Downloads/projects/excel-llm/src/pairs.py) + [data/pairs.tsv](file:///Users/liamle/Downloads/projects/excel-llm/data/pairs.tsv) (see table in section 2).
- Controlled-substance filter remains in data build (**`EXCLUDED`**) — [src/symptoms.py](file:///Users/liamle/Downloads/projects/excel-llm/src/symptoms.py) (lines 90–92); output policy unchanged: **generic name spelling only**.

**Recommended training configuration**

| Parameter | Value | Rationale |
| --- | --- | --- |
| `block_size` | **128** (min) / **144** (120 ch target) | `symptom_cap` 106 or 122 |
| `NAME_ROOM` | **22** (unchanged) | Covers max name len 19 in pairs + margin to 20 |
| Vocab | **` abcdefghijklmnopqrstuvwxyz|`** | No extra turn separator |
| Prompt unit | Single string; optional **`turn1 + ' ' + turn2`** in `expand_train()` | Matches A1 + `clean_prompt` |

**Proposed eval battery (greedy, same bar/name rules as production)**

Prove **early tokens matter** — for each row, compare greedy name on **FULL** vs **TRUNC-42** (simulate `block=64` cap):

| ID | Full prompt (characters) | Truncated at 42 (loses tail) | Keyword phrase | Expected signal |
| --- | --- | --- | --- | --- |
| E1 | `i have heartburn and indigestion and headache` (45) | `i have heartburn and indigestion and head` | `heartburn indigestion headache` | Full uses third keyword **headache**; trunc drops it |
| E2 | `i have pneumonia and bronchitis and sinusitis` (45) | `i have pneumonia and bronchitis and sinus` | `pneumonia bronchitis sinusitis` | Third keyword **sinusitis** only in full string |
| E3 | `i have discomfort and congestion and constipation` (49) | `i have discomfort and congestion and const` | `discomfort congestion constipation` | Tail keyword **constipation** cleaved |
| E4 | `i have a headache and a fever my throat is sore too` (51) | first 42 chars of E4 | (synthetic multi-clause) | Two-turn: fever + throat clauses need **>42** |

**Success criterion for “long context used”** (eval logic, not clinical):

- On **E1–E3**, **FULL** at `block≥128` should match a name in the phrase’s **train top-3** set more often than **TRUNC-42** on the **same** checkpoint, **or** produce **different** spellings when the dropped keyword is tied to a different majority drug in [data/pairs.tsv](file:///Users/liamle/Downloads/projects/excel-llm/data/pairs.tsv).
- Report **@cap42** vs **@cap106** side by side; existing **`demo_top3_hit`** alone is insufficient — [src/eval.py](file:///Users/liamle/Downloads/projects/excel-llm/src/eval.py).

**Negative control (should not require long context):**

| ID | Prompt | Notes |
| --- | --- | --- |
| N1 | `i have a headache` (17) | Baseline demo |
| N2 | `headache` (8) | Keyword-only |
| N3 | `i have a headache and a fever` (29) | Still fits `block=64` |

Scores on **N1–N3** should stay flat when moving **64 → 128** if short-context path is preserved.

### Inferences

- The **clearest in-repo proof** is **paired FULL/TRUNC** on the **38** unique **>42** templates already generated from public keyword triples — no invented medical narrative.
- **Two-turn eval E4** requires **`block≥74`** just to fit 51 characters; use **`block=128`** so E4 and E1–E3 share one export.

### Gaps

- Majority drug per truncated vs full prompt was not empirically checked on a trained checkpoint in this research pass (no `torch` in the analysis environment).
- Optimal **`block_size`** for Excel size limits at 128 vs 144 needs a fresh **`export.py` run** with saved `meta.json` `block_size`.

---

## Document metadata

- **Scope**: Longer symptom context for the character-level symptom→generic-name spreadsheet model in `excel-llm`.
- **Sources re-checked**: [src/vocab.py](file:///Users/liamle/Downloads/projects/excel-llm/src/vocab.py), [src/pairs.py](file:///Users/liamle/Downloads/projects/excel-llm/src/pairs.py), [src/export.py](file:///Users/liamle/Downloads/projects/excel-llm/src/export.py), [src/train.py](file:///Users/liamle/Downloads/projects/excel-llm/src/train.py), [src/eval.py](file:///Users/liamle/Downloads/projects/excel-llm/src/eval.py), [data/pairs.tsv](file:///Users/liamle/Downloads/projects/excel-llm/data/pairs.tsv).
- **Background only (not re-derived)**: [reports/Symptom text drug suggestions.md](file:///Users/liamle/Downloads/projects/excel-llm/reports/Symptom%20text%20drug%20suggestions.md) (older ~21-character framing; code now uses **42** at `block=64`).
- **Constraints honored**: keyword/templates only; no dose/diagnosis framing; controlled names excluded at corpus build; vocabulary unchanged except noting **`|`** remains the name boundary only.
- **Prepared**: 2026-11-29.