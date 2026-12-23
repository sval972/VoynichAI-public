"""Synthetic E2392 verifier tests. No manuscript data, prices or outputs are loaded."""
from copy import deepcopy
from itertools import combinations, product
import unittest

from tools.spacing_stock_audit import audit, min_occurrences, proof


class SpacingAudit(unittest.TestCase):
    def test_modes(self):
        # Mixture is in the intersection/union lattice but is neither witness.
        lines = [("a","abcdef",[1,3,5],[2,3,4])]
        out = dict(stocks=[["a","bc","d","ef"],[""],[""]],cuts={"a":[1,3,4]},
                   proofs={"u":dict(total=0,budget=0,occurrences=0,adjacency=0)},lower=0,upper=0)
        prices = {"u":[("nonoccurring",0,"nonoccurring",999)]}
        self.assertEqual(audit(lines,prices,out,"lattice")["upper"],0)
        out["upper"] = 2
        self.assertEqual(audit(lines,prices,out,"witness")["upper"],2)

    def test_complete_charge_and_constructive_witness(self):
        # 135 single-unit types cost 1 each; each of three roles can pay at most 44.
        chars = [chr(0x400+j) for j in range(135)]
        stream = "".join(chars)
        boundaries = list(range(1,len(stream)))
        rows = [(w,r,w,1) for w in chars for r in range(3)]
        lines = [("t",stream,boundaries,boundaries),("u",stream,boundaries,boundaries)]
        # Need to hit both occurrences of three distinct types. One edge touches
        # two neighboring tokens. Every token contributes 1/2 per occurrence.
        # One whole-stream stock certifies a loose but valid constructive upper.
        p = {"t":dict(total=135,budget=132,occurrences=6,adjacency=3)}
        out = dict(stocks=[[stream],[""],[""]],cuts={"t":[],"u":[]},upper=268,lower=3,proofs=p)
        for mode in ["lattice","witness"]:
            self.assertEqual(audit(lines,{"t":rows},out,mode)["lower"],3)
        for key,bad in [("stocks",[[""],[""],[""]]),("upper",267),("lower",True)]:
            damaged = deepcopy(out)
            damaged[key] = bad
            with self.assertRaises(ValueError):
                audit(lines,{"t":rows},damaged,"witness")
        with self.assertRaises(ValueError):
            audit(lines,{"t":rows+[rows[0]]},out,"witness")
        with self.assertRaises(ValueError):
            wrong = deepcopy(out)
            wrong["proofs"]["t"]["adjacency"] = 4
            audit(lines,{"t":rows},wrong,"lattice")

    def test_invariants_with_ambiguous_endpoints_and_compounds(self):
        # U+0100 is an atomic compound. Invariant tokens are its first occurrence and final x;
        # neither neighbor of an optional boundary may be counted as invariant.
        word = "\u0100"
        lines = [("q",word+"abcx",[1,2,4],[1,3,4])]
        prices = {"A":[(s,r,s,1) for s in [word,"a","ab","bc","c","x"] for r in range(3)]}
        out = dict(stocks=[[word,"a","bc","x"],[""],[""]],cuts={"q":[1,2,4]},upper=0,lower=0,
                   proofs={"A":dict(total=2,budget=6,occurrences=0,adjacency=0)})
        self.assertEqual(audit(lines,prices,out,"witness")["proofs"]["A"]["total"],2)

    def test_exhaustive_charge_loss(self):
        words = list("abcd")
        for cost_tuple,q_tuple in product(product([1,2],repeat=4),product([0,1,3],repeat=4)):
            counts = dict(zip(words,cost_tuple))
            charges = dict(zip(words,q_tuple))
            subsets = [tuple(s) for n in range(5) for s in combinations(words,n)]
            options = [(sum(charges[s] for s in ss),sum(counts[s] for s in ss)) for ss in subsets]
            for target in range(sum(q_tuple)+1):
                expected = min(cost for loss,cost in options if loss >= target)
                self.assertEqual(min_occurrences(counts,charges,target),expected)

    def test_no_mutable_offset_for_single_unit_lines(self):
        chars = [chr(0x500+j) for j in range(135)]
        rows = [(w,r,w,1) for w in chars for r in range(3)]
        with self.assertRaisesRegex(ValueError,"no edit"):
            proof(rows,{w:1 for w in chars},[(w,0,1,w) for w in chars],{w:1 for w in chars})

    def test_adjacency_stronger_than_half(self):
        chars = [chr(0x600+j) for j in range(135)]
        rows = [(w,r,w,1) for w in chars for r in range(3)]
        stream = ".".join(chars)
        boundaries = list(range(1,len(stream)))
        out = dict(stocks=[[""],[stream],[""]],cuts={"t":[]},lower=3,upper=len(boundaries),
                   proofs={"p":dict(total=135,budget=132,occurrences=3,adjacency=3)})
        self.assertEqual(audit([("t",stream,boundaries,boundaries)],{"p":rows},out,"lattice")["lower"],3)

    def test_equality_of_total_and_budget_does_not_exclude(self):
        chars = [chr(0x700+j) for j in range(132)]
        rows = [(w,r,w,1) for w in chars for r in range(3)]
        stream = "".join(chars)
        cuts = list(range(1,len(stream)))
        out = dict(stocks=[[""],[""],[stream]],cuts={"t":[]},lower=0,upper=131,
                   proofs={"p":dict(total=132,budget=132,occurrences=0,adjacency=0)})
        self.assertEqual(audit([("t",stream,cuts,cuts)],{"p":rows},out,"witness")["lower"],0)


if __name__=="__main__":
    unittest.main()
