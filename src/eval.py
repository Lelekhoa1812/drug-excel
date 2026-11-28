"""Score a trained drug-name model.

The model suggests a spelling. It does not recommend a treatment.
Metrics:

- next-character accuracy on the held-out test names
- greedy exact match when the prompt is the first 4 letters
- the same exact match for a train-only prefix table
- charset failures, empty outputs, and dinosaur-residue hits

python src/eval.py --run model --corpus data/drugs.txt
"""
import argparse
import json
import os
import sys

import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.dirname(__file__))
from names import split_names
from reference import load
from vocab import greedy

def is_residue(text):
    """Dinosaur-shaped output. Substrings inside real names do not count."""
    if text.endswith('saurus') or text.endswith('ceratops') or text.endswith('raptor'):
        return True
    return text in {'tyrannosaurus', 'triceratops', 'stegosaurus', 'velociraptor', 'brontosaurus'}


def batches(rows, n=256):
    for i in range(0, len(rows), n):
        yield rows[i:i + n]


def encode(vocab, names, block):
    X = torch.zeros(len(names), block, dtype=torch.long)
    Y = torch.full((len(names), block), -100, dtype=torch.long)
    for i, word in enumerate(names):
        ids = [0] + [vocab.stoi[c] for c in word] + [0]
        ids = ids[:block + 1]
        X[i, :len(ids) - 1] = torch.tensor(ids[:-1])
        Y[i, :len(ids) - 1] = torch.tensor(ids[1:])
    return X, Y


def next_char(model, vocab, names, block):
    correct = 0
    total = 0
    loss_sum = 0.0
    nloss = 0
    model.eval()
    with torch.no_grad():
        for chunk in batches(names):
            X, Y = encode(vocab, chunk, block)
            logits = model(X)
            pred = logits.argmax(-1)
            mask = Y.ne(-100)
            correct += int((pred.eq(Y) & mask).sum())
            total += int(mask.sum())
            loss_sum += F.cross_entropy(
                logits.reshape(-1, logits.size(-1)), Y.reshape(-1),
                ignore_index=-100, reduction='sum').item()
            nloss += int(mask.sum())
    return {
        'accuracy': correct / total if total else 0.0,
        'loss': loss_sum / nloss if nloss else None,
        'tokens': total,
    }


def prefix_table(train):
    table = {}
    for name in train:
        for i in range(1, len(name)):
            key = name[:i]
            table.setdefault(key, []).append(name)
    return {k: v[0] if len(v) == 1 else None for k, v in table.items()}


def exact_at(model_fn, vocab, names, block, k):
    hit = 0
    used = 0
    residue = 0
    empty = 0
    bad = 0
    for name in names:
        if len(name) <= k:
            continue
        used += 1
        _, text = greedy(model_fn, vocab, name[:k], block)
        if text == name:
            hit += 1
        if not text:
            empty += 1
        elif any(c not in vocab.stoi or c == '.' for c in text):
            bad += 1
        if is_residue(text):
            residue += 1
    return {
        'n': used,
        'exact': hit / used if used else 0.0,
        'empty': empty / used if used else 0.0,
        'invalid': bad / used if used else 0.0,
        'residue': residue,
    }


def table_exact(table, names, k):
    hit = 0
    used = 0
    for name in names:
        if len(name) <= k:
            continue
        used += 1
        if table.get(name[:k]) == name:
            hit += 1
    return hit / used if used else 0.0


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--run', required=True)
    ap.add_argument('--corpus', required=True)
    ap.add_argument('--seed', type=int, default=None)
    ap.add_argument('--prefix', type=int, default=4)
    ap.add_argument('--out', default='')
    a = ap.parse_args()
    model, vocab, meta = load(a.run)
    args = meta['args']
    seed = args['seed'] if a.seed is None else a.seed
    maxlen = args['maxlen']
    block = model.c.block_size
    names = [w.strip() for w in open(a.corpus) if w.strip()]
    names = [w for w in names if w.isalpha() and len(w) <= min(maxlen, block)]
    train, val, test = split_names(names, seed)
    fn = lambda toks: model(torch.tensor([toks]))[0]
    test_chars = next_char(model, vocab, test, block)
    val_chars = next_char(model, vocab, val, block)
    gen = exact_at(fn, vocab, test, block, a.prefix)
    table = prefix_table(train)
    report = {
        'task': 'drug-name suggestion. Not a treatment recommendation.',
        'seed': seed,
        'maxlen': maxlen,
        'block': block,
        'n_train': len(train),
        'n_val': len(val),
        'n_test': len(test),
        'val_next_char_accuracy': val_chars['accuracy'],
        'test_next_char_accuracy': test_chars['accuracy'],
        'test_loss': test_chars['loss'],
        'test_exact_prefix4': gen['exact'],
        'test_prefix_n': gen['n'],
        'test_empty_rate': gen['empty'],
        'test_invalid_rate': gen['invalid'],
        'test_residue_hits': gen['residue'],
        'train_table_exact_prefix4': table_exact(table, test, a.prefix),
        'train_loss_recorded': meta.get('train_loss'),
        'val_loss_recorded': meta.get('val_loss'),
    }
    text = json.dumps(report, indent=1)
    print(text)
    dest = a.out or os.path.join(a.run, 'eval.json')
    open(dest, 'w').write(text + '\n')
    failures = []
    if report['test_next_char_accuracy'] < 0.30:
        failures.append(f'next-char accuracy {report["test_next_char_accuracy"]:.3f} is below 0.30')
    if report['test_empty_rate'] > 0.02:
        failures.append(f'empty rate {report["test_empty_rate"]:.3f} is above 0.02')
    if report['test_invalid_rate'] > 0.01:
        failures.append(f'invalid rate {report["test_invalid_rate"]:.3f} is above 0.01')
    if report['test_residue_hits']:
        failures.append(f'dinosaur residue hits {report["test_residue_hits"]}')
    if failures:
        raise SystemExit('benchmark failed: ' + '; '.join(failures))


if __name__ == '__main__':
    main()
