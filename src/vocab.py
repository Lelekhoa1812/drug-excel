"""Token 0 is '.', which marks both the start and the end of a name.

When '|' is in the vocabulary, the sheet forces that mark after the symptom
text. The model then writes the drug-name letters. The mark is not a letter
the user types.
"""
import re

# Positions kept after the symptom text: the '|' mark, up to 20 name letters,
# and the ending '.'. The sheet and greedy() both use this room.
NAME_ROOM = 22


class Vocab:
    def __init__(self, chars):
        self.itos = ['.'] + list(chars)
        self.stoi = {c: i for i, c in enumerate(self.itos)}

    def __len__(self):
        return len(self.itos)

    def clean_prompt(self, text, max_len):
        """Same rules as the sheet: lowercase, TRIM spaces, drop anything not in the vocab.

        The '|' mark is never taken from the typed text. The sheet inserts it.
        """
        t = re.sub(' +', ' ', (text or '').lower()).strip(' ')   # Excel TRIM: spaces only
        bar = self.stoi.get('|')
        ids = []
        for c in t:
            i = self.stoi.get(c)
            if i is None or i == 0 or i == bar:
                continue
            ids.append(i)
            if len(ids) >= max_len:
                break
        return ids


def greedy(model_fn, vocab, prompt, n_pos):
    """Unrolled exactly like the sheet.

    The sheet computes positions 0..n_pos-1 and shows tokens 1..n_pos.
    Position 0 is '.'. With a '|' mark in the vocabulary, the symptom letters
    fill the next positions, the following position is the mark, and every
    later token is the argmax of the previous position. The returned text is
    only the drug-name spelling after the mark.
    Without the mark, the text is the whole continuation, as in the name model.
    """
    bar = vocab.stoi.get('|')
    if bar is None:
        p = vocab.clean_prompt(prompt, n_pos)
        toks = [0] + p
        while len(toks) < n_pos + 1:
            logits = model_fn(toks)
            toks.append(int(logits[len(toks) - 1].argmax()))
        text = ''
        for t in toks[1:]:
            if t == 0:
                break
            text += vocab.itos[t]
        return toks, text
    budget = max(0, n_pos - NAME_ROOM)
    p = vocab.clean_prompt(prompt, budget)
    toks = [0] + p + [bar]
    while len(toks) < n_pos + 1:
        logits = model_fn(toks)
        toks.append(int(logits[len(toks) - 1].argmax()))
    text = ''
    seen = False
    for t in toks[1:]:
        if not seen:
            if t == bar:
                seen = True
            continue
        if t == 0 or vocab.itos[t] == '|':
            break
        text += vocab.itos[t]
    return toks, text
