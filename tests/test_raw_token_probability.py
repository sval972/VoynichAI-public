import unittest
from fractions import Fraction as F
from src.statistics.raw_token_probability import RawTokenProbability
from src.statistics.canonical_surface_probability import CanonicalSurfaceModel

class RawTokenTests(unittest.TestCase):
    def model(self,order=3):return RawTokenProbability(order).fit([('fa','FIRST'),('tea','FIRST'),('pa','OTHER'),('kea','OTHER')])
    def test_invalid_order(self):
        with self.assertRaises(ValueError):RawTokenProbability(0)
    def test_invalid_alphabet(self):
        with self.assertRaises(ValueError):RawTokenProbability(3,'aa')
    def test_fit_once(self):
        with self.assertRaises(ValueError):self.model().fit([])
    def test_empty_fit_once(self):
        with self.assertRaises(ValueError):RawTokenProbability(1).fit([]).fit([])
    def test_conditional_mass(self):
        m=self.model();self.assertEqual(sum(m.next_probability('FIRST','^^^',c) for c in m.options),1)
    def test_unseen_mass(self):
        m=self.model();self.assertEqual(sum(m.next_probability('OTHER','zzz',c) for c in m.options),1)
    def test_empty_token(self):self.assertGreater(self.model().probability('','FIRST'),0)
    def test_prefix_empty(self):self.assertEqual(self.model().prefix_probability('','FIRST'),1)
    def test_stop_bound(self):
        m=self.model();self.assertGreaterEqual(m.next_probability('FIRST','^^^','$'),m.EOS_lower_bound())
    def test_raw2_matches_old(self):
        pairs=[('fa','FIRST'),('tea','FIRST'),('pa','OTHER')];new=RawTokenProbability(2).fit(pairs);old=CanonicalSurfaceModel('RAW').fit(pairs)
        for word in ('','fa','tea','pa','zzzz'):
            for role in ('FIRST','OTHER'):self.assertEqual(new.probability(word,role),old.probability(word,role))
    def test_counted_memory(self):self.assertIn(('FIRST','^^f'),self.model().counts)
    def test_nll(self):self.assertGreater(self.model().score('fa','FIRST')['nll_bits'],0)
    def test_role_rejection(self):
        with self.assertRaises(ValueError):self.model().probability('a','PARAGRAPH')
    def test_word_rejection(self):
        with self.assertRaises(ValueError):self.model().probability('a?','FIRST')
    def test_binary_prefix_mass(self):
        m=RawTokenProbability(1,'ae').fit([]);self.assertEqual(sum(m.probability(w,'FIRST') for w in ('','a','e'))+sum(m.prefix_probability(w,'FIRST') for w in ('aa','ae','ea','ee')),1)
    def test_empty_model_uniform(self):self.assertEqual(RawTokenProbability(4,'ae').fit([]).probability('a','OTHER'),F(1,9))

if __name__=='__main__':unittest.main()
