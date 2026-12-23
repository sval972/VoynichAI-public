from itertools import product
import pytest
from tools.workshop_table_language import FactorLanguage, classify
from tools.workshop_factor_audit import FactorAudit


def test_factors_include_partial_words_and_crossings():
    for vocabulary in [("aba",), ("ab","ba"), ("aa","b","bab")]:
        written = {"".join(ws) for ws in product(vocabulary,repeat=5)}
        possible = {s[i:i+k] for s in written for i in range(len(s)+1) for k in range(6)}
        forward = FactorLanguage(vocabulary)
        backward = FactorLanguage(w[::-1] for w in vocabulary)
        audit = FactorAudit(vocabulary)
        for n in range(1,6):
            for chars in product("abx",repeat=n):
                text = "".join(chars)
                assert forward.longest_prefix(text) == max(i for i in range(n+1) if text[:i] in possible)
                words = tuple(text[i:i+2] for i in range(0,n,2))
                expected = "incompatible"
                if any("".join(words[:i]) in possible and "".join(words[i+1:]) in possible
                       for i in range(len(words))):
                    expected = "one word excused"
                if text in possible:
                    expected = "intact"
                assert classify(words,forward,backward) == expected
                assert audit.classify(words) == expected


def test_empty_vocabulary_refused():
    for words in [(),("a","")]:
        with pytest.raises(ValueError):
            FactorLanguage(words)
