"""Checks for symptom keywords and the '|' boundary. No label text is stored."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from eval import DEMOS
from pairs import BIGRAMS, forms_for, shared_leader_sentences, symptom_cap, user_prompt
from symptoms import EXCLUDED, scan_text
from vocab import NAME_ROOM, Vocab, greedy

SAMPLE = (
    'temporarily relieves minor aches and pains due to: minor pain of arthritis '
    'muscular aches backache menstrual cramps headache toothache the common cold '
    'temporarily reduces fever'
)


def test_scan_keeps_symptoms_not_the_sentence():
    lex, bigrams, cands = scan_text(SAMPLE)
    assert 'headache' in lex
    assert 'fever' in lex
    assert 'toothache' in lex
    assert 'common cold' in bigrams
    assert 'menstrual cramps' in bigrams
    assert 'temporarily' not in lex
    assert 'temporarily' not in cands
    assert 'relieves' not in lex
    assert SAMPLE not in lex
    assert SAMPLE not in bigrams
    assert all(' ' not in w for w in lex)


def test_forms_are_short_templates():
    forms = forms_for('headache')
    assert 'headache' in forms
    assert 'i have a headache' in forms
    assert 'my head hurts' in forms
    follow = 'i have a headache my head hurts i have a bad headache'
    assert follow in forms
    assert len(follow) > symptom_cap(64)
    assert len(follow) <= symptom_cap(128)
    sentence = user_prompt('headache fever')
    assert sentence == 'i have a headache and a fever'
    assert len(sentence) <= symptom_cap(64)
    throat = user_prompt('sore throat')
    assert throat == 'my throat is sore' or 'i have a sore throat' in forms_for('sore throat')
    assert ('sore', 'throat') in BIGRAMS


def test_shared_leader_joins_headache_and_fever():
    rows = [
        ('headache', 'acetaminophen', 2605),
        ('headache', 'ibuprofen', 752),
        ('fever', 'acetaminophen', 2264),
        ('fever', 'ibuprofen', 779),
        ('cough', 'dextromethorphan', 1867),
        ('nausea', 'ondansetron', 219),
    ]
    found = {(text, name) for text, name, _count in shared_leader_sentences(rows)}
    assert ('headache and fever', 'acetaminophen') in found
    assert ('i have a headache and a fever', 'acetaminophen') in found
    assert not any('cough' in text and 'nausea' in text for text, _name in found)
    assert all(len(text) <= symptom_cap(96) for text, _name in found)
    rows.append(('fever chills headache', 'herpesvirus', 9000))
    rows.append(('chest congestion', 'sulfide', 23))
    rows.append(('ear pain', 'sulfide', 7))
    again = {text for text, _name, _count in shared_leader_sentences(rows)}
    assert not any('chills' in text for text in again)
    assert not any('sulfide' == name for _text, name, _count in shared_leader_sentences(rows))


def test_multi_symptom_demos_are_scored():
    prompts = {prompt for prompt, _phrase in DEMOS}
    assert 'headache and fever' in prompts
    assert 'i have a headache and a fever' in prompts
    assert 'cough and runny nose' in prompts
    long = 'i have a headache my head hurts i have a bad headache'
    assert long in prompts
    assert len(long) > symptom_cap(64)
    assert len(long) <= symptom_cap(96)


def test_excluded_not_empty():
    assert 'fentanyl' in EXCLUDED
    assert 'ibuprofen' not in EXCLUDED


def test_greedy_returns_only_the_name():
    vocab = Vocab(' abcdefghijklmnopqrstuvwxyz|')
    bar = vocab.stoi['|']
    zed = vocab.stoi['z']

    def fn(toks):
        last = toks[-1]
        nxt = zed if last == bar else 0

        class Logits:
            def __getitem__(self, i):
                class Row:
                    def argmax(_self):
                        return nxt if i == len(toks) - 1 else 0
                return Row()
        return Logits()

    toks, text = greedy(fn, vocab, 'I have a headache!', 64)
    assert toks[0] == 0
    assert bar in toks
    assert text == 'z'
    assert 'headache' not in text
    assert '|' not in text
    ids = vocab.clean_prompt('I have a|headache', 40)
    assert bar not in ids
    assert vocab.itos[ids[0]] == 'i'


def test_room_matches_block():
    assert NAME_ROOM == 22
    assert symptom_cap(64) == 42


if __name__ == '__main__':
    test_scan_keeps_symptoms_not_the_sentence()
    test_forms_are_short_templates()
    test_excluded_not_empty()
    test_greedy_returns_only_the_name()
    test_room_matches_block()
    print('pairs ok')
