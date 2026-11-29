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
from collections import Counter, defaultdict

import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.dirname(__file__))
from names import split_names
from pairs import load_pairs, sequence, split_pairs, user_prompt
from reference import load
from vocab import greedy

DOSE_WORDS = frozenset({'dose', 'doses', 'dosage', 'tablet', 'tablets', 'capsule', 'capsules', 'mg', 'mcg'})

# Sentences a person types, and the keyword phrase they stand for.
DEMOS = (
    ('i have a headache', 'headache'),
    ('my head hurts', 'headache'),
    ('i have a fever', 'fever'),
    ('i have a cough', 'cough'),
    ('i am coughing', 'cough'),
    ('i have nausea', 'nausea'),
    ('i have heartburn', 'heartburn'),
    ('headache', 'headache'),
    ('i have a sore throat', 'sore throat'),
    ('my throat is sore', 'sore throat'),
    ('i have a headache my head hurts i have a bad headache', 'headache'),
    ('i have a cough i am coughing', 'cough'),
    ('headache and fever', 'headache'),
    ('i have a headache and a fever', 'headache'),
    ('cough and runny nose', 'cough'),
)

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


def pair_next_char(model, vocab, rows, block):
    texts = [(user_prompt(p), n) for p, n, _c in rows]
    correct = 0
    total = 0
    loss_sum = 0.0
    model.eval()
    with torch.no_grad():
        for chunk in batches(texts):
            X = torch.zeros(len(chunk), block, dtype=torch.long)
            Y = torch.full((len(chunk), block), -100, dtype=torch.long)
            bar = vocab.stoi['|']
            for i, (text, name) in enumerate(chunk):
                ids = sequence(vocab, text, name, block)
                cut = ids.index(bar)
                X[i, :len(ids) - 1] = torch.tensor(ids[:-1])
                tail = ids[cut + 1:]
                Y[i, cut:cut + len(tail)] = torch.tensor(tail)
            logits = model(X)
            pred = logits.argmax(-1)
            mask = Y.ne(-100)
            correct += int((pred.eq(Y) & mask).sum())
            total += int(mask.sum())
            loss_sum += F.cross_entropy(
                logits.reshape(-1, logits.size(-1)), Y.reshape(-1),
                ignore_index=-100, reduction='sum').item()
    return {
        'accuracy': correct / total if total else 0.0,
        'loss': loss_sum / total if total else None,
        'tokens': total,
    }


def eval_pairs(a, model, vocab, meta):
    """Score symptom text against public keyword-name pairs.

    Hit@1 means the spelling is a generic name that the pair file associates
    with those keywords. It is not a clinical accuracy score.
    """
    rows = load_pairs(a.corpus)
    seed = meta['args']['seed'] if a.seed is None else a.seed
    block = model.c.block_size
    train, _val, test = split_pairs(rows, seed)
    qrel = defaultdict(set)
    counts = defaultdict(Counter)
    for phrase, name, count in rows:
        qrel[phrase].add(name)
    for phrase, name, count in train:
        counts[phrase][name] += count
    fn = lambda toks: model(torch.tensor([toks]))[0]
    chars = pair_next_char(model, vocab, test, block)
    hit = 0
    majority_hit = 0
    empty = 0
    invalid = 0
    residue = 0
    n = 0
    for phrase, _name, _count in test:
        n += 1
        prompt = user_prompt(phrase)
        _toks, text = greedy(fn, vocab, prompt, block)
        if text in qrel[phrase]:
            hit += 1
        top = counts[phrase].most_common(1)
        if top and text == top[0][0]:
            majority_hit += 1
        if not text:
            empty += 1
        elif (not text.isalpha()) or text in DOSE_WORDS:
            invalid += 1
        if is_residue(text):
            residue += 1
    top3 = {}
    for phrase, counter in counts.items():
        top3[phrase] = {name for name, _c in counter.most_common(3)}
    demos = []
    demo_hit = 0
    demo_n = 0
    for prompt, phrase in DEMOS:
        if phrase not in top3:
            continue
        demo_n += 1
        _toks, text = greedy(fn, vocab, prompt, block)
        ok = text in top3[phrase]
        demo_hit += int(ok)
        demos.append({'prompt': prompt, 'phrase': phrase, 'text': text, 'top3': sorted(top3[phrase]), 'ok': ok})
    report = {
        'task': 'symptom text to a drug-name spelling. Not a diagnosis, a dose, or a treatment.',
        'seed': seed,
        'block': block,
        'n_train': len(train),
        'n_test': n,
        'test_next_char_accuracy': chars['accuracy'],
        'test_loss': chars['loss'],
        'test_hit_at_1': hit / n if n else 0.0,
        'test_majority_match': majority_hit / n if n else 0.0,
        'test_empty_rate': empty / n if n else 0.0,
        'test_invalid_rate': invalid / n if n else 0.0,
        'test_residue_hits': residue,
        'demo_n': demo_n,
        'demo_top3_hit': demo_hit / demo_n if demo_n else 0.0,
        'demos': demos,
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
    if report['test_hit_at_1'] < 0.15:
        failures.append(f'hit@1 {report["test_hit_at_1"]:.3f} is below 0.15')
    if report['demo_top3_hit'] < 0.8:
        failures.append(f'demo top-3 hit {report["demo_top3_hit"]:.3f} is below 0.80')
    for row in demos:
        if ' and ' in row['prompt'] and not row['ok']:
            failures.append(f'multi-symptom demo missed: {row["prompt"]} -> {row["text"]}')
    if report['test_empty_rate'] > 0.02:
        failures.append(f'empty rate {report["test_empty_rate"]:.3f} is above 0.02')
    if report['test_invalid_rate'] > 0.01:
        failures.append(f'invalid rate {report["test_invalid_rate"]:.3f} is above 0.01')
    if report['test_residue_hits']:
        failures.append(f'dinosaur residue hits {report["test_residue_hits"]}')
    if failures:
        raise SystemExit('benchmark failed: ' + '; '.join(failures))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--run', required=True)
    ap.add_argument('--corpus', required=True)
    ap.add_argument('--seed', type=int, default=None)
    ap.add_argument('--prefix', type=int, default=4)
    ap.add_argument('--out', default='')
    a = ap.parse_args()
    model, vocab, meta = load(a.run)
    if meta.get('task') == 'symptom' or '|' in vocab.stoi:
        eval_pairs(a, model, vocab, meta)
        return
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
