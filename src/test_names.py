"""Checks for drug-name normalisation. No network."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from names import extract_names, split_names


def check(cond, msg):
    if not cond:
        raise SystemExit(msg)


def test_moiety_and_salt():
    got = extract_names('Metformin Hydrochloride')
    check(got == ['metformin'], f'salt split failed: {got}')


def test_combination():
    got = extract_names('Acetaminophen; Codeine Phosphate')
    check(got == ['acetaminophen', 'codeine'], f'combination split failed: {got}')


def test_brand_junk():
    got = extract_names('Tylenol Extra Strength')
    check(got == ['tylenol'], f'brand filter failed: {got}')


def test_parenthetical():
    got = extract_names('Insulin (human recombinant)')
    check(got == ['insulin'], f'parenthetical filter failed: {got}')


def test_length_bounds():
    check(extract_names('ace') == [], 'short token kept')
    check(extract_names('a' * 21) == [], 'long token kept')
    check(extract_names('amoxicillin') == ['amoxicillin'], 'plain generic dropped')


def test_phrase_is_not_split_into_junk():
    check(extract_names('Phoenix dactylifera') == [], 'botanical pair kept')
    check(extract_names('Gettysburg Cleanse') == [], 'two-word brand kept')
    check(extract_names('Amoxicillin and Clavulanate Potassium') == ['amoxicillin', 'clavulanate'],
          'combination split failed')


def test_digits_do_not_survive():
    check(extract_names('Vitamin B12') == ['vitamin'], f'digits leaked: {extract_names("Vitamin B12")}')


def test_split_is_stable_and_disjoint():
    names = [f'name{i:04d}' for i in range(100)]
    a = split_names(names, 2)
    b = split_names(names, 2)
    check(a == b, 'split changed across calls')
    train, val, test = a
    check(len(train) + len(val) + len(test) == 100, 'split lost names')
    check(set(train).isdisjoint(val) and set(train).isdisjoint(test) and set(val).isdisjoint(test),
          'split leaked')
    check(len(test) == 10 and len(val) == 10, f'unexpected sizes {len(train)} {len(val)} {len(test)}')


if __name__ == '__main__':
    test_moiety_and_salt()
    test_combination()
    test_brand_junk()
    test_parenthetical()
    test_length_bounds()
    test_phrase_is_not_split_into_junk()
    test_digits_do_not_survive()
    test_split_is_stable_and_disjoint()
    print('names ok')
