import unittest
from itertools import product
from fractions import Fraction as F
from src.statistics.backoff_canonical_surface_probability import BackoffCanonicalSurfaceModel as Model
from src.statistics.canonical_surface_probability import CanonicalSurfaceModel,MAPPINGS,transform
TOY=(('fa','FIRST'),('tea','FIRST'),('pa','OTHER'),('kea','OTHER'),('ff','OTHER'),('kte','FIRST'))

class BackoffFixtures(unittest.TestCase):
    def simple(self):return Model('RAW','ab').fit([('a','FIRST')])
    def test_hand_next(self):self.assertEqual(self.simple().next_probability('FIRST','^^','a'),F(1781,3381))
    def test_unseen_context(self):self.assertEqual(self.simple().next_probability('FIRST','bb','a'),F(11,23))
    def test_unseen_role(self):self.assertEqual(self.simple().next_probability('OTHER','^^','a'),F(1,3))
    def test_rows_normalize(self):
        m=self.simple()
        for chars in product('^ab',repeat=2):
            for role in ('FIRST','OTHER'):self.assertEqual(sum((m.next_probability(role,''.join(chars),c) for c in m.options),F()),1)
    def test_fit_once(self):
        with self.assertRaises(ValueError):self.simple().fit([('a','FIRST')])
    def test_unsupported_fit(self):
        with self.assertRaises(ValueError):Model('RAW','ab').fit([('c','FIRST')])
    def test_invalid_smoothing(self):
        for x in (0,-1,True,.1):
            with self.assertRaises(ValueError):Model('RAW','ab',alpha=x)
            with self.assertRaises(ValueError):Model('RAW','ab',strength=x)
    def test_invalid_alphabet(self):
        for a in ('','aa','aB','a$'):
            with self.assertRaises(ValueError):Model('RAW',a)
        with self.assertRaises(ValueError):Model('ABBREV_A','af')
    def test_empty_fit(self):
        with self.assertRaises(ValueError):Model('RAW','ab').fit([])
    def test_invalid_queries(self):
        m=self.simple()
        for role,context,c in (('BAD','^^','a'),('FIRST','a','a'),('FIRST','$$','a'),('FIRST','^^','z')):
            with self.assertRaises(ValueError):m.next_probability(role,context,c)
    def test_channel_unchanged(self):
        for name in MAPPINGS:
            old=CanonicalSurfaceModel(name).fit(TOY);new=Model(name,'aefkpt').fit(TOY)
            for word,role in TOY:self.assertEqual(old.surface_probability(word,role),new.surface_probability(word,role))
    def test_preimage(self):
        for name in MAPPINGS:
            m=Model(name,'aefkpt').fit(TOY)
            for word,role in TOY:
                y,_=transform(word,m.mapping);variants=m.surface_variants(y,role)
                self.assertEqual(sum(p for _,p in variants),1)
                for x,p in variants:self.assertEqual(transform(x,m.mapping)[0],y);self.assertEqual(m.surface_probability(x,role)[1],p)
    def test_EOS_bound(self):
        for name in MAPPINGS:
            m=Model(name,'aefkpt').fit(TOY);bound=m.stop_probability_lower_bound();self.assertGreater(bound,0)
            for context in (''.join(x) for x in product(m.alphabet+'^',repeat=2)):
                for role in ('FIRST','OTHER'):self.assertGreaterEqual(m.next_probability(role,context,'$'),bound)
    def test_empty_word(self):self.assertGreater(self.simple().probability('','FIRST'),0)
    def test_underflow_exact(self):
        p=self.simple().probability('b'*4096,'FIRST');self.assertGreater(p,0);self.assertEqual(float(p),0.)
    def test_all_count_levels(self):
        m=self.simple();self.assertEqual(dict(m.unigram_counts['FIRST']),{'a':1,'$':1})
        self.assertEqual(dict(m.first_counts['FIRST','^']),{'a':1})
        self.assertEqual(dict(m.counts['FIRST','^a']),{'$':1})

if __name__=='__main__':unittest.main()
