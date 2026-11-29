# drug-excel

A tiny GPT that runs entirely on spreadsheet formulas.

Download `llm.xlsx`, type a symptom sentence in `Prompt!A1`, press Enter, and the sheet
writes a drug-name spelling. The same screen lists the three names most often
paired with the longest matching phrase, plus the confidence of the first letter.
No VBA, no macros, no add-ins: just INDEX, MMULT, SUMPRODUCT, EXP, MAX and MATCH.

The spelling is a generic name that public labels associate with those words.
It is not a diagnosis, a dose, or a treatment.

    I have a headache       -> Acetaminophen
    headache and fever     -> Acetaminophen
    I have a cough          -> Dextromethorphan
    I have nausea           -> Ondansetron
    I have heartburn        -> Omeprazole

If Excel opens it in Protected View, click **Enable Editing** so it recalculates.

## What's inside

| | |
|---|---|
| Model | character-level transformer: 6 layers, 4 attention heads, 256 numbers per letter, 96-letter context |
| Parameters | 4,778,525, every one of them a cell in the workbook |
| Training data | 5,111 keyword-and-name pairs from 265,130 public label records. Each phrase trains its five most common names. |
| Workbook | 19 tabs. Symptom letters are embedded. The same stack then writes the drug-name letters. |

Read the tabs left to right; that's the forward pass. There is one row per position and one column
per number. Position t only reads rows at or before t, so the whole model is unrolled down the
sheet, and generating text is just a chain of ordinary formulas.

The symptom letters you type fill the first positions. A `|` mark follows them.
The drug-name letters come after that mark. A predicted `.` ends the name.

| Tab | What it does |
|---|---|
| **Prompt** | The search screen. Type symptoms here. The name spelling, the confidence, and three listed names appear in column A. |
| **Tokens** | Cleans the prompt and turns letters into numbers. The `|` mark is inserted after your text. |
| **Embeddings** | `INDEX` looks up 256 numbers per letter, plus 256 for its position. |
| **Layer 1–6 Attention** | LayerNorm, then queries, keys and values with `MMULT`. Scores use `SUMPRODUCT`; the grey triangle is the causal mask; softmax is `EXP` over a sum. |
| **Layer 1–6 MLP** | `MMULT` up to 1,024 numbers, ReLU as `MAX(0, x)`, `MMULT` back down. |
| **Logits** | A score for every possible next letter; `MATCH(MAX(...))` picks the winner. |
| **How it works** | The same explanation, inside the workbook. |

## Run it in Python

The same model in PyTorch gives the same names:

```bash
pip install -r requirements.txt
python src/generate.py "I have a headache" "I have a cough"
```

Build the name list, the symptom pairs, and the spreadsheet:

```bash
python src/corpus.py
python src/symptoms.py
python src/train.py --corpus data/pairs.tsv --out runs/wide96 --layers 6 --heads 4 --d 256 --mlp 1024 --steps 8000 --lr 1e-3 --dropout 0.15 --wd 0.1 --seed 2 --block 96 --warmup 500
python src/export.py --run runs/wide96 --out llm.xlsx --prompt "I have a headache"
python src/eval.py --run runs/wide96 --corpus data/pairs.tsv
```

Training this model takes about 53 minutes on a CPU.
`data/pairs.tsv` stores a keyword phrase, a generic name, and a count.
Label sentences are not stored.
Two listed symptoms that already share a leading name also train a short conjunction, such as "headache and fever".
`src/eval.py` checks name-letter accuracy, whether the spelling is a name paired with those words,
empty output, invalid letters, and dinosaur residue.
On the held-out pairs the spelling matched an associated name on every pair (511 of 511).
Next-letter accuracy on the name was 62.0%.
All 15 demo sentences landed in the three most common names for that phrase.

## Files

- `llm.xlsx`: the spreadsheet
- `model/`: the trained weights it was built from
- `src/model.py`: the transformer, written op for op the way the sheet computes it
- `src/corpus.py`: downloads public name fields and writes `data/drugs.txt`
- `src/symptoms.py`: reads label keywords and writes `data/pairs.tsv`
- `src/train.py`, `src/export.py`, `src/generate.py`, `src/eval.py`: train, write the workbook, sample, score
- `data/SOURCES.md`: sources and licences

## Credits

Inspired by Ishan Anand's [Spreadsheets are all you need](https://spreadsheets-are-all-you-need.ai/),
GPT-2 small implemented in Excel. Drug names and symptom keywords are from openFDA drug labels (CC0).
The name list also uses FDA files, RxNorm prescribable content courtesy of the U.S. National Library of Medicine,
and the European Medicines Agency. See `data/SOURCES.md`.

Checked against PyTorch in LibreOffice and an independent formula engine; it hasn't been tested in
Microsoft Excel yet.
