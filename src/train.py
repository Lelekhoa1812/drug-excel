import argparse, json, math, random, time, sys, os
import torch
import torch.nn.functional as F
sys.path.insert(0, os.path.dirname(__file__))
from model import Config, TinyGPT
from names import split_names
from pairs import forms_for, load_pairs, reps_for, sequence, shared_leader_sentences, split_pairs, user_prompt
from vocab import Vocab, greedy

# Letter stems. Used only when the corpus is a name list.
PROMPTS = ['', 'amox', 'metf', 'ator', 'lisin', 'omep', 'sertr', 'gaba', 'losar', 'acet',
           'ibu', 'para', 'levo', 'cipro', 'pred', 'warfa', 'fluox', 'simva', 'met', 'hydro']

# Symptom sentences. Used when the corpus is keyword-name pairs.
SYMPTOM_PROMPTS = [
    'i have a headache', 'my head hurts', 'i have a fever', 'i have a cough',
    'i am coughing', 'i have a headache and a fever', 'i have a sore throat',
    'my throat is sore', 'i have nausea', 'i have heartburn', 'headache',
]

def dominant_names(rows, k=3):
    """The k names with the most label hits for each phrase."""
    counts = {}
    for phrase, name, count in rows:
        counts.setdefault(phrase, {})
        counts[phrase][name] = counts[phrase].get(name, 0) + count
    keep = {}
    for phrase, counter in counts.items():
        ranked = sorted(counter.items(), key=lambda item: (-item[1], item[0]))
        keep[phrase] = {name for name, _count in ranked[:k]}
    return keep


def expand_train(rows, seed, limit=250000):
    """One sentence for every pair, then extra copies of frequent pairs."""
    rng = random.Random(seed)
    base = []
    extra = []
    for phrase, name, count in rows:
        forms = forms_for(phrase)
        if not forms:
            continue
        sentence = user_prompt(phrase)
        base.append((sentence, name))
        copies = reps_for(count)
        for _ in range(copies - 1):
            extra.append((sentence, name))
        for form in forms:
            if form == sentence:
                continue
            for _ in range(copies):
                extra.append((form, name))
    for sentence, name, count in shared_leader_sentences(rows):
        base.append((sentence, name))
        copies = reps_for(count)
        for _ in range(copies - 1):
            extra.append((sentence, name))
    rng.shuffle(extra)
    room = max(0, limit - len(base))
    return base + extra[:room]


def pair_tensors(vocab, rows, block):
    """Loss is only on the drug-name letters and the ending dot.

    The symptom letters are the input. The sheet types them, so the model
    does not need to practise copying them.
    """
    bar = vocab.stoi['|']
    X = torch.zeros(len(rows), block, dtype=torch.long)
    Y = torch.full((len(rows), block), -100, dtype=torch.long)
    for i, (text, name) in enumerate(rows):
        ids = sequence(vocab, text, name, block)
        cut = ids.index(bar)
        X[i, :len(ids) - 1] = torch.tensor(ids[:-1])
        tail = ids[cut + 1:]
        Y[i, cut:cut + len(tail)] = torch.tensor(tail)
    return X, Y


def batched_loss(model, X, Y, vocab_size, bs=512):
    total = 0.0
    n = 0
    for i in range(0, len(X), bs):
        logits = model(X[i:i + bs])
        y = Y[i:i + bs]
        total += F.cross_entropy(
            logits.reshape(-1, vocab_size), y.reshape(-1),
            ignore_index=-100, reduction='sum').item()
        n += int(y.ne(-100).sum())
    if not n:
        return float('inf')
    return total / n


def train_pairs(a):
    torch.set_num_threads(2)
    torch.manual_seed(a.seed)
    random.seed(a.seed)
    rows = load_pairs(a.corpus)
    if len(rows) < 10:
        raise SystemExit(f'{a.corpus} has too few pairs')
    chars = ' abcdefghijklmnopqrstuvwxyz|'
    vocab = Vocab(chars)
    train_rows, val, test = split_pairs(rows, a.seed)
    # The long tail of a symptom contains dozens of names. Training on all of
    # them makes the argmax spell a rare name. Keep the five most common.
    keep = dominant_names(train_rows, 5)
    train_rows = [row for row in train_rows if row[1] in keep[row[0]]]
    # Each phrase-name pair is unique, so a held-out pair is never one of the
    # three training names. Score a slice of the training sequences instead.
    T = a.block or 64
    train_seq = expand_train(train_rows, a.seed)
    val_seq = train_seq[:min(512, len(train_seq))]
    print(f'pairs train {len(train_rows)} monitor {len(val_seq)} test {len(test)} sequences {len(train_seq)}', flush=True)
    Xtr, Ytr = pair_tensors(vocab, train_seq, T)
    Xva, Yva = pair_tensors(vocab, val_seq, T)
    c = Config(len(vocab), T, a.layers, a.heads, a.d, a.mlp, a.dropout)
    best = (1e9, None, -1)
    m = TinyGPT(c)
    opt = torch.optim.AdamW(m.parameters(), lr=a.lr, weight_decay=a.wd, betas=(0.9, 0.98))
    t0 = time.time()
    for step in range(a.steps + 1):
        warm = max(a.warmup, 1)
        lr = a.lr * 0.5 * (1 + math.cos(math.pi * step / a.steps)) if step > a.warmup else a.lr * step / warm
        for g in opt.param_groups:
            g['lr'] = lr
        ix = torch.randint(0, len(Xtr), (a.bs,))
        loss = F.cross_entropy(m(Xtr[ix]).reshape(-1, c.vocab_size), Ytr[ix].reshape(-1), ignore_index=-100)
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
        opt.step()
        if step % 250 == 0:
            m.eval()
            with torch.no_grad():
                vl = batched_loss(m, Xva, Yva, c.vocab_size)
                tl = batched_loss(m, Xtr[:2000], Ytr[:2000], c.vocab_size)
            m.train()
            if vl < best[0]:
                best = (vl, {k: v.clone() for k, v in m.state_dict().items()}, step)
            if step % 1000 == 0:
                print(f'step {step} train {tl:.3f} val {vl:.3f} ({time.time() - t0:.0f}s)', flush=True)
    m.load_state_dict(best[1])
    vl = best[0]
    m.eval()
    with torch.no_grad():
        tl = batched_loss(m, Xtr[:2000], Ytr[:2000], c.vocab_size)
    print(f'best val {vl:.3f} at step {best[2]} (train {tl:.3f})')
    os.makedirs(a.out, exist_ok=True)
    torch.save(m.state_dict(), f'{a.out}/model.pt')
    note = 'Symptom keywords and public generic names. Not a diagnosis, a dose, or a treatment.'
    manifest_path = os.path.join(os.path.dirname(os.path.abspath(a.corpus)), 'symptom_manifest.json')
    if os.path.exists(manifest_path):
        note = json.load(open(manifest_path)).get('data_note', note)
    json.dump(dict(config=c.to_dict(), best_step=best[2], chars=chars, val_loss=vl, train_loss=tl,
                   args=vars(a), n_params=m.n_params(), data_note=note,
                   n_train=len(train_rows), n_val=len(val), n_test=len(test), task='symptom'),
              open(f'{a.out}/meta.json', 'w'), indent=1)
    md = m.double()

    def fn(toks):
        with torch.no_grad():
            return md(torch.tensor([toks]))[0]

    names = {n for _p, n, _c in rows}
    lines = []
    for p in SYMPTOM_PROMPTS:
        _toks, txt = greedy(fn, vocab, p, T)
        mark = '  (known name)' if txt in names else ''
        lines.append(f'{p!r:32} -> {txt}{mark}')
    open(f'{a.out}/samples.txt', 'w').write('\n'.join(lines) + '\n')
    print('params', m.n_params(), 'vocab', len(vocab))
    print('\n'.join(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--corpus', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--layers', type=int, default=2)
    ap.add_argument('--heads', type=int, default=2)
    ap.add_argument('--d', type=int, default=32)
    ap.add_argument('--mlp', type=int, default=64)
    ap.add_argument('--steps', type=int, default=6000)
    ap.add_argument('--lr', type=float, default=3e-3)
    ap.add_argument('--wd', type=float, default=0.05)
    ap.add_argument('--bs', type=int, default=128)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--maxlen', type=int, default=15)
    ap.add_argument('--dropout', type=float, default=0.0)
    ap.add_argument('--block', type=int, default=0, help='positions the model sees (default maxlen+1)')
    ap.add_argument('--warmup', type=int, default=500)
    a = ap.parse_args()
    first = ''
    with open(a.corpus) as fh:
        first = fh.readline()
    if '\t' in first:
        train_pairs(a)
        return
    torch.set_num_threads(2); torch.manual_seed(a.seed); random.seed(a.seed)
    names = [w.strip() for w in open(a.corpus) if w.strip()]
    names = [w for w in names if len(w) <= a.maxlen and w.isalpha()]
    chars = sorted(set(''.join(names)))
    vocab = Vocab(chars)
    tr, val, _test = split_names(names, a.seed)
    T = a.block or (a.maxlen + 1)
    def enc(ws):
        X = torch.zeros(len(ws), T, dtype=torch.long); Y = torch.full((len(ws), T), -100, dtype=torch.long)
        for i, w in enumerate(ws):
            s = ([0] + [vocab.stoi[c] for c in w] + [0])[:T + 1]
            X[i, :len(s) - 1] = torch.tensor(s[:-1]); Y[i, :len(s) - 1] = torch.tensor(s[1:])
        return X, Y
    Xtr, Ytr = enc(tr); Xva, Yva = enc(val)
    c = Config(len(vocab), T, a.layers, a.heads, a.d, a.mlp, a.dropout)
    best = (1e9, None, -1)
    m = TinyGPT(c)
    opt = torch.optim.AdamW(m.parameters(), lr=a.lr, weight_decay=a.wd, betas=(0.9, 0.98))
    t0 = time.time()
    for step in range(a.steps + 1):
        warm = max(a.warmup, 1)
        lr = a.lr * 0.5 * (1 + math.cos(math.pi * step / a.steps)) if step > a.warmup else a.lr * step / warm
        for g in opt.param_groups: g['lr'] = lr
        ix = torch.randint(0, len(Xtr), (a.bs,))
        loss = F.cross_entropy(m(Xtr[ix]).reshape(-1, c.vocab_size), Ytr[ix].reshape(-1), ignore_index=-100)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step()
        if step % 250 == 0:
            m.eval()
            with torch.no_grad():
                vl = F.cross_entropy(m(Xva).reshape(-1, c.vocab_size), Yva.reshape(-1), ignore_index=-100).item()
                tl = F.cross_entropy(m(Xtr[:2000]).reshape(-1, c.vocab_size), Ytr[:2000].reshape(-1), ignore_index=-100).item()
            m.train()
            if vl < best[0]:
                best = (vl, {k: v.clone() for k, v in m.state_dict().items()}, step)
            if step % 1000 == 0:
                print(f'step {step} train {tl:.3f} val {vl:.3f} ({time.time()-t0:.0f}s)', flush=True)
    m.load_state_dict(best[1]); vl = best[0]; m.eval()
    with torch.no_grad():
        tl = F.cross_entropy(m(Xtr[:2000]).reshape(-1, c.vocab_size), Ytr[:2000].reshape(-1), ignore_index=-100).item()
    print(f'best val {vl:.3f} at step {best[2]} (train {tl:.3f})')
    os.makedirs(a.out, exist_ok=True)
    torch.save(m.state_dict(), f'{a.out}/model.pt')
    note = 'Public drug names. Not a treatment recommendation.'
    manifest_path = os.path.join(os.path.dirname(os.path.abspath(a.corpus)), 'manifest.json')
    if os.path.exists(manifest_path):
        man = json.load(open(manifest_path))
        note = (f'{man["unique_names"]} public drug names from {man["source_records"]} source records. '
                'Not a treatment recommendation.')
    json.dump(dict(config=c.to_dict(), best_step=best[2], chars=''.join(chars), val_loss=vl, train_loss=tl,
                   args=vars(a), n_params=m.n_params(), data_note=note, n_train=len(tr), n_val=len(val)),
              open(f'{a.out}/meta.json', 'w'), indent=1)
    md = m.double()
    def fn(toks):
        with torch.no_grad():
            return md(torch.tensor([toks]))[0]
    print('params', m.n_params(), 'vocab', len(vocab))
    trset = set(names)
    lines = []
    for p in PROMPTS:
        _, txt = greedy(fn, vocab, p, T)
        lines.append(f'{p!r:16} -> {txt}{"  (real)" if txt in trset else ""}')
    open(f'{a.out}/samples.txt', 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))

if __name__ == '__main__':
    main()
