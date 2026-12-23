import unittest

from tools import lapidary_name_controls as t


class Names(unittest.TestCase):
    def test_symbol_zero_and_inverse_ties(self):
        reference = {"cancro":{"aab"}, "virgo":{"aacd"}, "libra":set()}
        observed = {"cancro":{(0,0,1)}, "virgo":{(0,0,2,3)}, "libra":set()}
        self.assertEqual(t.fit(reference, observed), {"a":0})
        reference["libra"] = {"zzx", "zzyw"}
        observed["libra"] = {(0,0,4), (0,0,5,6)}
        self.assertEqual(t.fit(reference, observed), {})

    @unittest.skipUnless(t.OSTA.exists(), "needs historical corpus")
    def test_historical_gate_independent_exact_set_counts(self):
        # Recover every fitted letter first, then compare real strings directly
        # with held rubric sets instead of using the producer's forecast scorer.
        titles, dip = t.headings(), t.diplomatic()
        refs = {s:{t.normalize(n) for n in t.names(titles[s]) if n} for s in t.PANEL}
        known = set.union(*(refs[s] for s in t.FIT))
        for reverse, expected in ((False, (17,8,15,8)), (True, (15,7,8,4))):
            visible = {}
            for s, page in t.PANEL.items():
                mask = t.agreement(page)
                if reverse:
                    mask.reverse()
                visible[s] = {w for w,keep in zip(dip[s],mask,strict=True) if keep}
            mapping = t.fit(refs, visible)
            self.assertTrue(all(k == v for k,v in mapping.items()))
            counts = []
            for s in t.HELD:
                forecast = {n for n in refs[s]-known if set(n)<=mapping.keys()}
                counts.extend((len(forecast), len(forecast & visible[s])))
            self.assertEqual(tuple(counts), expected)
