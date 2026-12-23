"""Frozen printed-table rows, known Latin reference, and masked disagreement opportunities."""
from collections import Counter, defaultdict
from hashlib import sha256
import re

from src.statistics.campaign_books import plaintext

SIGNS = "darofspbt"
COLUMNS = {"left":"abceopstx", "right":"bcdfpqtuy"}
BASE = "pg227.txt"


def latin_forms(work):
    return sorted({w.lower().replace("v","u").replace("j","i") for w in plaintext(work)
                   if re.fullmatch("[a-z]+",w)})


def first_triple(units, alphabet):
    for a,b,c in zip(units,units[1:],units[2:]):
        if a in alphabet and b in alphabet and c in alphabet:
            return a,b,c
    return None


def latin_model(forms, letters):
    inverse = dict(zip(letters,SIGNS,strict=True))
    cells = defaultdict(Counter)
    for form in forms:
        triple = first_triple(form,inverse)
        if triple:
            a,b,c = (inverse[v] for v in triple)
            cells[a+c][b]+=1
    return dict(cells)


def forecast(counts):
    ranked = counts.most_common()
    if sum(counts.values())<3 or not ranked or (len(ranked)>1 and ranked[0][1]==ranked[1][1]):
        return None
    return ranked[0][0]


def models():
    forms = latin_forms(BASE)
    return {side:latin_model(forms,letters) for side,letters in COLUMNS.items()}


def forecast_pairs(references):
    result = {}
    for a in SIGNS:
        for c in SIGNS:
            votes = [forecast(references[s].get(a+c,Counter())) for s in COLUMNS]
            if all(votes) and votes[0]!=votes[1]:
                result[a+c] = tuple(votes)
    return result


def body_triplet(word):
    units = re.findall(r"c[ktpf]h|ch|sh|[a-z]",word)
    if "".join(units)==word:
        return first_triple(units,SIGNS)


def assigned_group(form,groups):
    # One location per spelling, assigned independently of its outcome and forecast.
    return min(groups,key=lambda g:sha256((g+"|"+form).encode()).digest())
