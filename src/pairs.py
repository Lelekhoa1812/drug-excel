"""Symptom text in, one drug-name spelling out.

A training row is a keyword phrase plus a generic name. The sentence forms
are templates written here. They are not copied label sentences.
The sheet inserts '|' after the symptom letters and the model writes the name.
"""
import math
import random

from vocab import NAME_ROOM

# Two-word phrases kept as one symptom unit. Checked on adjacent label tokens.
BIGRAMS = frozenset({
    ('back', 'pain'), ('body', 'aches'), ('chest', 'congestion'), ('chest', 'pain'),
    ('common', 'cold'), ('ear', 'ache'), ('ear', 'pain'), ('high', 'fever'),
    ('joint', 'pain'), ('muscle', 'pain'),
    ('menstrual', 'cramps'), ('muscle', 'aches'), ('nasal', 'congestion'),
    ('runny', 'nose'), ('sore', 'throat'), ('stomach', 'pain'), ('stuffy', 'nose'),
})

# Extra sentences for common symptoms. Still templates, not label prose.
PARAPHRASE = {
    'backache': ('my back hurts',),
    'cold': ('i have a cold',),
    'congestion': ('my nose is congested',),
    'constipation': ('i have constipation',),
    'cough': ('i have a cough', 'i am coughing'),
    'diarrhea': ('i have diarrhea',),
    'fatigue': ('i feel tired',),
    'fever': ('i have a fever', 'i feel feverish'),
    'headache': ('i have a headache', 'my head hurts', 'i have a bad headache'),
    'heartburn': ('i have heartburn',),
    'insomnia': ('i cannot sleep',),
    'itching': ('my skin itches',),
    'migraine': ('i have a migraine',),
    'nausea': ('i have nausea', 'i feel nauseous'),
    'pain': ('i am in pain',),
    'rash': ('i have a rash',),
    'sore throat': ('i have a sore throat', 'my throat is sore'),
}


def symptom_cap(block):
    return block - NAME_ROOM


def _article(word):
    return 'an' if word[:1] in 'aeiou' else 'a'


def forms_for(phrase):
    """Keyword form plus sentence forms. Every form is lowercase letters and spaces."""
    words = phrase.split()
    if not words:
        return []
    if len(words) == 1:
        w = words[0]
        forms = [w, f'i have {_article(w)} {w}']
        forms.extend(PARAPHRASE.get(w, ()))
    elif len(words) == 2 and tuple(words) in BIGRAMS:
        forms = [phrase, f'i have a {phrase}']
        forms.extend(PARAPHRASE.get(phrase, ()))
    elif len(words) == 2:
        a, b = words
        forms = [f'{a} and {b}', f'i have {_article(a)} {a} and {_article(b)} {b}']
    else:
        joined = ' and '.join(words)
        forms = [joined, 'i have ' + joined]
    out = []
    seen = set()
    for form in forms:
        if form not in seen:
            seen.add(form)
            out.append(form)
    # A second sentence stays in the same cell. The longer block can read it.
    sentences = [form for form in out if form.startswith(('i ', 'my '))]
    if len(sentences) >= 2:
        follow = ' '.join(sentences)
        if follow not in seen:
            out.append(follow)
    return out


def user_prompt(phrase):
    """The sentence a person would type. Keyword-only forms stay in training."""
    forms = forms_for(phrase)
    for form in forms:
        if form.startswith('i ') or form.startswith('my '):
            return form
    return forms[-1] if forms else phrase


def sequence(vocab, text, name, block):
    """Token ids: start, symptom letters, '|', drug-name letters, end.

    The length matches the sheet. Symptom letters stop at the same cap the
    sheet uses, so a long sentence is cut the same way.
    """
    cap = symptom_cap(block)
    bar = vocab.stoi['|']
    ids = [0]
    ids.extend(vocab.clean_prompt(text, cap))
    ids.append(bar)
    for ch in name:
        ids.append(vocab.stoi[ch])
    ids.append(0)
    return ids[:block + 1]


def reps_for(count):
    """Repeat a pair in proportion to its label count, up to 40 copies.

    A count of 3 stays at one copy. A count of 2600 gets 32 copies.
    The most common public association then outweighs the next one.
    """
    if count < 1:
        return 1
    return min(40, max(1, int(count / 80)))


def load_pairs(path):
    rows = []
    with open(path) as fh:
        for line in fh:
            parts = line.rstrip('\n').split('\t')
            if len(parts) != 3:
                continue
            phrase, name, count = parts
            if phrase and name.isalpha():
                rows.append((phrase, name, int(count)))
    return rows


def split_pairs(rows, seed):
    """10% test and 10% val come from the long tail.

    The five highest-count names for each phrase always stay in train.
    Otherwise a random cut can hide the main association from the model.
    """
    rng = random.Random(seed)
    grouped = {}
    for row in rows:
        grouped.setdefault(row[0], []).append(row)
    pinned = []
    rest = []
    for group in grouped.values():
        group = sorted(group, key=lambda row: (-row[2], row[1]))
        pinned.extend(group[:5])
        rest.extend(group[5:])
    rng.shuffle(rest)
    n_test = min(max(1, len(rows) // 10), len(rest) // 2 or 1)
    n_val = min(max(1, len(rows) // 10), max(0, len(rest) - n_test))
    test = rest[:n_test]
    val = rest[n_test:n_test + n_val]
    train = pinned + rest[n_test + n_val:]
    return train, val, test
