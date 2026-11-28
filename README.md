# excelllm

A tiny GPT that runs entirely on spreadsheet formulas.

Download `llm.xlsx`, type a few letters in `Prompt!A1`, press Enter, and the sheet finishes them
into a drug-name suggestion. No VBA, no macros, no add-ins: just INDEX, MMULT, SUMPRODUCT, EXP,
MAX and MATCH.

The suggestion is a spelling drawn from public drug names. It is not a treatment recommendation.

    amox  -> Amoxin            cipro -> Ciprofloxacin
    losar -> Losartan          ator  -> Atoracillin

If Excel opens it in Protected View, click **Enable Editing** so it recalculates.

## What's inside

| | |
|---|---|
| Model | character-level transformer: 2 layers, 4 attention heads, 64 numbers per letter, 21-letter context |
| Parameters | 71,899, every one of them a cell in the workbook |
| Training data | 12,022 public drug names from 1,572,542 source records |
| Workbook | 9 tabs, 27,487 formulas |

Read the tabs left to right; that's the forward pass. There is one row per position and one column
per number. Position t only reads rows at or before t, so the whole model is unrolled down the
sheet, and generating text is just a chain of ordinary formulas.

| Tab | What it does |
|---|---|
| **Prompt** | Type here. Your letters show grey, the model's letters green. |
| **Tokens** | Cleans the prompt and turns letters into numbers. Each new letter is the model's previous answer. |
| **Embeddings** | `INDEX` looks up 64 numbers per letter, plus 64 for its position. |
| **Layer 1 / 2 Attention** | LayerNorm, then queries, keys and values with `MMULT`. Scores use `SUMPRODUCT`; the grey triangle is the causal mask (a letter can't see the future); softmax is `EXP` over a sum. |
| **Layer 1 / 2 MLP** | `MMULT` up to 128 numbers, ReLU as `MAX(0, x)`, `MMULT` back down. |
| **Logits** | A score for every possible next letter; `MATCH(MAX(...))` picks the winner. |
| **How it works** | The same explanation, inside the workbook. |

## Run it in Python

The same model in PyTorch gives the same names:

```bash
pip install -r requirements.txt
python src/generate.py amox cipro losar
```

Train your own and turn it into a spreadsheet:

```bash
python src/corpus.py
python src/train.py --corpus data/drugs.txt --out runs/mine --maxlen 20 --block 21 --d 64 --mlp 128 --heads 4 --steps 8000 --dropout 0.1 --wd 0.1 --seed 2
python src/export.py --run runs/mine --out mine.xlsx
python src/eval.py --run runs/mine --corpus data/drugs.txt
```

Training takes a few minutes on a CPU. The corpus is one public drug name per line, a–z only.
`src/eval.py` checks held-out next-letter accuracy, empty output, invalid letters, and dinosaur residue.

## Files

- `llm.xlsx`: the spreadsheet
- `model/`: the trained weights it was built from
- `src/model.py`: the transformer, written op for op the way the sheet computes it
- `src/corpus.py`: downloads public name fields and writes `data/drugs.txt`
- `src/train.py`, `src/export.py`, `src/generate.py`, `src/eval.py`: train, write the workbook, sample, score
- `data/drugs.txt`: training names (see `data/SOURCES.md`)

## Credits

Inspired by Ishan Anand's [Spreadsheets are all you need](https://spreadsheets-are-all-you-need.ai/),
GPT-2 small implemented in Excel. Drug names are public nomenclature from openFDA (CC0),
FDA files, RxNorm prescribable content courtesy of the U.S. National Library of Medicine,
and the European Medicines Agency. See `data/SOURCES.md`.

Checked against PyTorch in LibreOffice and an independent formula engine; it hasn't been tested in
Microsoft Excel yet.
