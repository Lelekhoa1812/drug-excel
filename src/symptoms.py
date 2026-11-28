"""Build symptom-keyword and generic-name pairs from openFDA drug labels.

The script reads indications_and_usage and purpose, keeps symptom keywords,
and pairs them with generic names. It does not write the label sentence.
Raw zips stay in data/raw. The training file is data/pairs.tsv.

The pairs are public name associations. They are not a diagnosis or a dose.
"""
import gc
import json
import os
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from corpus import curl, zip_json
from names import extract_names
from pairs import BIGRAMS

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data' / 'raw'
LABELS = RAW / 'labels'
DRUGS = ROOT / 'data' / 'drugs.txt'
PAIRS = ROOT / 'data' / 'pairs.tsv'
MANIFEST = ROOT / 'data' / 'symptom_manifest.json'

# Words the keyword pass may keep. A word outside this set can still pass
# the document-frequency filter below.
LEXICON = frozenset({
    'ache', 'aches', 'acne', 'allergy', 'allergies', 'anemia', 'anxiety',
    'arthritis', 'asthma', 'backache', 'bloating', 'bronchitis', 'burn',
    'burns', 'chills', 'cold', 'colic', 'congestion', 'conjunctivitis',
    'constipation', 'cough', 'cramp', 'cramps', 'cystitis', 'dandruff',
    'depression', 'dermatitis', 'diabetes', 'diarrhea', 'discomfort', 'dizziness',
    'dyspepsia', 'eczema', 'edema', 'epilepsy', 'fatigue', 'fever',
    'flatulence', 'flu', 'gastritis', 'gout', 'hayfever', 'headache',
    'heartburn', 'hemorrhoids', 'hiccups', 'hives', 'hypertension',
    'hypotension', 'indigestion', 'infection', 'inflammation', 'insomnia',
    'itch', 'itching', 'jaundice', 'laryngitis', 'malaria', 'migraine',
    'nausea', 'obesity', 'osteoporosis', 'pain', 'pains', 'pharyngitis',
    'pneumonia', 'psoriasis', 'rash', 'reflux', 'rhinitis', 'sciatica',
    'seizure', 'seizures', 'sinusitis', 'spasm', 'spasms', 'stomachache',
    'sunburn', 'toothache', 'ulcer', 'urticaria', 'vertigo', 'vomiting',
    'wheeze', 'wheezing',
})

# Label boilerplate, dose words, and route words. These are not symptoms.
STOP = frozenset({
    'about', 'above', 'accepted', 'active', 'acute', 'adjunct', 'adult',
    'adults', 'after', 'again', 'against', 'all', 'alone', 'also', 'among',
    'and', 'another', 'any', 'are', 'area', 'areas', 'ask', 'associated',
    'based', 'been', 'before', 'below', 'between', 'body', 'both', 'but',
    'can', 'capsule', 'capsules', 'care', 'caused', 'causes', 'children',
    'chronic', 'claims', 'clinical', 'combination', 'common', 'compared',
    'complete', 'consult', 'contains', 'continued', 'daily', 'day', 'days',
    'developed', 'directions', 'disease', 'diseases', 'disorder', 'disorders',
    'doctor', 'doctors', 'does', 'dosage', 'dose', 'doses', 'dosing', 'drug',
    'drugs', 'due', 'during', 'each', 'effective', 'efficacy', 'evaluated',
    'every', 'evidence', 'fda', 'following', 'for', 'from', 'general',
    'given', 'had', 'has', 'have', 'healthcare', 'help', 'helps', 'homeopathic',
    'hour', 'hours', 'immediately', 'include', 'includes', 'including',
    'indicated', 'indication', 'indications', 'information', 'ingredient',
    'ingredients', 'injection', 'into', 'its', 'label', 'least', 'less',
    'maintenance', 'management', 'may', 'mcg', 'medical', 'medication',
    'medicine', 'mild', 'minor', 'ml', 'moderate', 'month', 'months', 'more',
    'most', 'muscular', 'must', 'not', 'older', 'once', 'only', 'oral',
    'other', 'over', 'patient', 'patients', 'pediatric', 'people', 'per',
    'physician', 'placebo', 'practice', 'prevent', 'prevents', 'prevention',
    'product', 'products', 'professional', 'purpose', 'recommended', 'reduce',
    'reduced', 'reduces', 'reduction', 'relief', 'relieve', 'relieves',
    'relieving', 'safety', 'section', 'see', 'severe', 'should', 'signs',
    'solution', 'some', 'start', 'stop', 'studies', 'study', 'such',
    'symptoms', 'symptom', 'tablet', 'tablets', 'take', 'taken', 'taking',
    'temporary', 'temporarily', 'than', 'that', 'the', 'their', 'them',
    'therapy', 'these', 'this', 'those', 'through', 'traditional', 'treat',
    'treating', 'treatment', 'treatments', 'trial', 'trials', 'twice',
    'under', 'use', 'used', 'uses', 'using', 'was', 'week', 'weeks', 'were',
    'when', 'which', 'while', 'who', 'with', 'within', 'without', 'years',
    'your',
})

# Name fragments and catalogue tokens that are not a drug name to suggest.
JUNK = frozenset({
    'dibasic', 'goldenseal', 'monobasic', 'phosphorus', 'silicon', 'silver',
    'sulfur', 'tribasic',
})

# Not used as generation targets. The sheet must not spell these names.
EXCLUDED = frozenset({
    'alprazolam', 'amphetamine', 'buprenorphine', 'clonazepam', 'cocaine',
    'codeine', 'diazepam', 'fentanyl', 'heroin', 'hydrocodone',
    'hydromorphone', 'lisdexamfetamine', 'lorazepam', 'meperidine',
    'methadone', 'methamphetamine', 'methylphenidate', 'morphine',
    'oxycodone', 'oxymorphone', 'tapentadol', 'temazepam', 'triazolam',
})

MIN_PAIR_COUNT = 3
DISCOVER_MIN_DF = 40
DISCOVER_MAX_DF = 4000


def _ordered(items):
    seen = set()
    out = []
    for item in items:
        if item in seen:
            continue
        seen.add(item)
        out.append(item)
    return out


def scan_text(text):
    """Return lexicon words, known bigrams, and discovery candidates.

    The original sentence is not returned.
    """
    if not isinstance(text, str) or not text.strip():
        return [], [], []
    raw = []
    buf = []
    for ch in text.casefold():
        if 'a' <= ch <= 'z':
            buf.append(ch)
        elif buf:
            raw.append(''.join(buf))
            buf = []
    if buf:
        raw.append(''.join(buf))
    lex = [w for w in raw if w in LEXICON]
    bigrams = []
    cands = []
    for a, b in zip(raw, raw[1:]):
        if (a, b) in BIGRAMS:
            bigrams.append(f'{a} {b}')
    for w in raw:
        if w in LEXICON or w in STOP:
            continue
        if 4 <= len(w) <= 16:
            cands.append(w)
    return _ordered(lex), _ordered(bigrams), _ordered(cands)


def _chunks(row):
    parts = []
    for key in ('indications_and_usage', 'purpose'):
        val = row.get(key)
        if isinstance(val, str):
            parts.append(val)
        elif isinstance(val, list):
            parts.extend(x for x in val if isinstance(x, str))
    return parts


def _names(row, allowed):
    of = row.get('openfda') or {}
    found = []
    for key in ('generic_name', 'substance_name'):
        val = of.get(key)
        texts = val if isinstance(val, list) else [val]
        for text in texts:
            for name in extract_names(text if isinstance(text, str) else ''):
                if name in allowed and name not in EXCLUDED and name not in JUNK:
                    found.append(name)
    return _ordered(found)[:4]


def _phrases(lex, bigrams, disc, keep_disc):
    phrases = list(bigrams)
    phrases.extend(lex)
    phrases.extend(w for w in disc if w in keep_disc)
    if len(lex) >= 2:
        phrases.append(' '.join(lex[:3]))
    return _ordered(p for p in phrases if p and len(p) <= 40)


def load_allowed():
    if not DRUGS.exists():
        raise SystemExit(f'missing {DRUGS}; build the name list first')
    return frozenset(w.strip() for w in DRUGS.read_text().splitlines() if w.strip())


def label_parts():
    manifest = json.loads((RAW / 'download.json').read_text())
    parts = manifest['results']['drug']['label']['partitions']
    paths = []
    for part in parts:
        name = part['file'].rsplit('/', 1)[-1]
        dest = LABELS / name
        curl(part['file'], dest)
        paths.append(dest)
    return paths, manifest['results']['drug']['label'].get('total_records')


def collect(paths, allowed):
    docs = []
    df = Counter()
    n_rows = 0
    n_text = 0
    for path in paths:
        print(f'read {path.name}', flush=True)
        payload = zip_json(path)
        rows = payload.get('results') if isinstance(payload, dict) else payload
        if not isinstance(rows, list):
            raise SystemExit(f'{path.name} has no results list')
        for row in rows:
            n_rows += 1
            if not isinstance(row, dict):
                continue
            names = _names(row, allowed)
            chunks = _chunks(row)
            if not names or not chunks:
                continue
            n_text += 1
            lex, bigrams, cands = [], [], []
            for chunk in chunks:
                a, b, c = scan_text(chunk)
                lex.extend(a)
                bigrams.extend(b)
                cands.extend(c)
            lex, bigrams, cands = _ordered(lex), _ordered(bigrams), _ordered(cands)
            if not lex and not bigrams and not cands:
                continue
            for w in cands:
                df[w] += 1
            docs.append((lex, bigrams, cands, names))
        del payload
        gc.collect()
    # Document frequency is counted so the manifest can say how many extra
    # words were seen. Those words are not paired. Boilerplate such as
    # "class" and "suppressant" was drowning the symptom list.
    keep = set()
    n_disc = sum(1 for n in df.values() if DISCOVER_MIN_DF <= n <= DISCOVER_MAX_DF)
    pairs = Counter()
    for lex, bigrams, cands, names in docs:
        phrases = _phrases(lex, bigrams, cands, keep)
        for phrase in phrases:
            for name in names:
                pairs[(phrase, name)] += 1
    return pairs, n_rows, n_text, n_disc


def write_pairs(pairs, n_rows, n_text, n_disc, total_records):
    kept = [(p, n, c) for (p, n), c in pairs.items() if c >= MIN_PAIR_COUNT]
    kept.sort(key=lambda row: (-row[2], row[0], row[1]))
    lines = [f'{phrase}\t{name}\t{count}' for phrase, name, count in kept]
    PAIRS.write_text('\n'.join(lines) + ('\n' if lines else ''))
    names = {n for _, n, _ in kept}
    phrases = {p for p, _, _ in kept}
    note = (f'{len(kept)} symptom-keyword pairs from {n_rows} public label records. '
            'Label sentences were not stored. Not a diagnosis, a dose, or a treatment.')
    manifest = {
        'source': 'openFDA drug label bulk, indications_and_usage and purpose, generic_name',
        'licence': 'CC0 1.0 Universal',
        'licence_url': 'https://open.fda.gov/license/',
        'source_records': n_rows,
        'catalog_records': total_records,
        'labels_with_text_and_name': n_text,
        'unique_pairs': len(kept),
        'unique_phrases': len(phrases),
        'unique_names': len(names),
        'frequent_words_not_used': n_disc,
        'min_pair_count': MIN_PAIR_COUNT,
        'excluded_names': sorted(EXCLUDED),
        'stored': 'keyword phrase, generic name, count',
        'not_stored': 'indication sentences, dosing text, warnings',
        'data_note': note,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=1) + '\n')
    print(note, flush=True)
    if n_rows < 100000:
        raise SystemExit(f'only {n_rows} source records')
    if len(kept) < 1000:
        raise SystemExit(f'only {len(kept)} pairs')
    return manifest


def main():
    allowed = load_allowed()
    paths, total = label_parts()
    pairs, n_rows, n_text, n_disc = collect(paths, allowed)
    write_pairs(pairs, n_rows, n_text, n_disc, total)


if __name__ == '__main__':
    main()
