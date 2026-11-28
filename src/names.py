"""Normalise public drug-name strings into single a–z tokens.

The spreadsheet model reads one letter at a time and has no space token.
A field such as "Metformin Hydrochloride" therefore contributes the moiety
"metformin". Salt words, dosage forms, and excipients are dropped.
This is name orthography only. It is not a treatment recommendation.
"""
import random
import re

MIN_LEN = 4
MAX_LEN = 20

# Dosage forms, salts, and excipients. These are not drug-name targets.
# Salt and form words follow the public USAN modifier pattern (moiety first,
# salt second). The list is explicit so a token is never dropped by accident.
STOP = frozenset({
    'acetate', 'acid', 'adult', 'adults', 'advanced', 'alcohol', 'and',
    'anhydrous', 'benzoate', 'besilate', 'besylate', 'bicarbonate',
    'bitartrate', 'bromide', 'calcium', 'camsylate', 'capsule', 'capsules',
    'carbonate', 'cellulose', 'chewable', 'children', 'childrens', 'chloride',
    'citrate', 'coated', 'complete', 'concentrate', 'cream', 'cresol',
    'cypionate', 'daily', 'decanoate', 'delayed', 'device', 'dihydrate',
    'dihydrochloride', 'dioxide', 'diphosphate', 'disintegrating', 'disodium',
    'drops', 'edetate', 'elixir', 'emulsion', 'enanthate', 'er', 'esylate',
    'edisylate', 'embonate', 'extended', 'extra', 'film', 'flavor', 'flavour', 'foam',
    'for', 'formula', 'from', 'fumarate', 'furoate', 'gel', 'gelatin',
    'gluconate', 'glucose', 'glycerin', 'glycerol', 'glycol', 'hcl',
    'hemihydrate', 'human', 'hydrobromide', 'hydrochloride', 'hydroxide',
    'immediate', 'infusion', 'inhalation', 'injectable', 'injection', 'iodide',
    'isethionate', 'kit', 'kids', 'lactate', 'lactose', 'lotion', 'magnesium',
    'maleate', 'mannitol', 'maximum', 'mcg', 'mesilate', 'mesylate',
    'methylparaben', 'mg', 'ml', 'monohydrate', 'monosodium', 'napadisylate',
    'nasal', 'nf', 'night', 'nitrate', 'ointment', 'ophthalmic', 'oral',
    'original', 'otic', 'oxide', 'pamoate', 'paraben', 'patch', 'pen',
    'phenol', 'phosphate', 'plus', 'polyethylene', 'polysorbate', 'potassium',
    'powder', 'propionate', 'propylene', 'propylparaben', 'purified',
    'recombinant', 'rectum', 'regular', 'release', 'salicylate', 'shampoo', 'silica',
    'sodium', 'solution', 'sorbitol', 'spray', 'sr', 'starch', 'stearate',
    'sterile', 'strength', 'succinate', 'sucrose', 'sulfate', 'sulfonate',
    'sulphate', 'sulphonate', 'suspension', 'syringe', 'syrup', 'system',
    'tablet', 'tablets', 'talc', 'tannate', 'tartrate', 'the', 'titanium',
    'topical', 'tosylate', 'trihydrate', 'triphosphate', 'ultra', 'unit',
    'units', 'usp', 'valerate', 'vial', 'water', 'wax', 'with', 'xinafoate',
    'xl', 'xr',
})

_TOKEN = re.compile(r'[a-z]+')
_PAREN = re.compile(r'\([^)]*\)')
_PART = re.compile(r'[;/]| and ')


def _tokens(part, maxlen):
    return [tok for tok in _TOKEN.findall(part)
            if tok not in STOP and MIN_LEN <= len(tok) <= maxlen]


def extract_names(text, maxlen=MAX_LEN):
    """Return a–z names from one public name field.

    A salt phrase such as "metformin hydrochloride" contributes the moiety.
    A combination is split on ";" or " and ". A multi-word phrase that is
    not a salt, such as a botanical pair, contributes nothing.
    """
    if not isinstance(text, str) or not text.strip():
        return []
    raw = _PAREN.sub(' ', text.casefold())
    out = []
    seen = set()
    for part in _PART.split(raw):
        toks = _tokens(part, maxlen)
        if len(toks) != 1 or toks[0] in seen:
            continue
        seen.add(toks[0])
        out.append(toks[0])
    return out


def split_names(names, seed):
    """80/10/10 shuffle. The test slice is never used to choose a checkpoint."""
    xs = list(names)
    random.Random(seed).shuffle(xs)
    n = len(xs)
    if n < 10:
        raise SystemExit(f'need at least 10 names to split, got {n}')
    n_test = n // 10
    n_val = n // 10
    test = xs[:n_test]
    val = xs[n_test:n_test + n_val]
    train = xs[n_test + n_val:]
    return train, val, test
