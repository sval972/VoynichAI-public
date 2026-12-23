from collections import Counter
from itertools import combinations
import unittest

from tools import single_nucleus_controls as t
from tools.single_nucleus_opportunity import RAW


def within_three_parity_errors(words):
    # The XOR of selected letter columns must equal the all-odd target except
    # on at most three rows. Reduce both sides modulo the binary column space.
    basis = {}

    def reduce(v):
        for i in sorted(basis, reverse=True):
            if v & (1 << i):
                v ^= basis[i]
        return v

    for letter in set().union(*map(set,words)):
        v = reduce(sum((w.count(letter)%2)<<i for i,w in enumerate(words)))
        if v:
            basis[v.bit_length()-1]=v
    target = reduce((1<<len(words))-1)
    singles = [reduce(1<<i) for i in range(len(words))]
    lower = {0, *singles}
    pairs = {x^y for x,y in combinations(singles,2)}
    return target in lower or target in pairs or any((target^x) in pairs for x in singles)


class SingleNucleus(unittest.TestCase):
    def test_maximum_by_brute_force(self):
        for sample in (["aa","aba","bbc","abab","b"], ["aac"]*5+["cca"]*2+["ac","cc"]):
            alphabet=set("abc")
            brute=max(sum(sum(w.count(c) for c in key)==1 for w in sample)
                      for k in range(4) for key in combinations(alphabet,k))
            self.assertEqual(t.maximize(sample)[0],brute)

    @unittest.skipUnless((RAW/"otdo_Pt_1287.html").exists(), "needs OTDO sources")
    def test_all_eighteen_historical_decisions(self):
        for doc in (1287,1288):
            words=list(dict.fromkeys(t.tibetan(doc)))[:192]
            for start in (0,64,128):
                block=words[start:start+64]
                shifted,columns=t.rotate(block),t.shuffle_columns(block)
                for known in (block,shifted):
                    self.assertGreaterEqual(sum(sum(c in "aeiou" for c in w)==1 for w in known),61)
                self.assertFalse(within_three_parity_errors(columns))
                for length in set(map(len,block)):
                    a=[w for w in block if len(w)==length]
                    b=[w for w in columns if len(w)==length]
                    for i in range(length):
                        self.assertEqual(Counter(w[i] for w in a),Counter(w[i] for w in b))
