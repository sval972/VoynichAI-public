import unittest
from fractions import Fraction as F
from src.statistics.canonical_surface_probability import CanonicalSurfaceModel,transform,pieces,bits,MAPPINGS

class CanonicalSurfaceTests(unittest.TestCase):
    def model(self,name='ABBREV_A'):return CanonicalSurfaceModel(name).fit([('fa','FIRST'),('tea','FIRST'),('pa','OTHER'),('kea','OTHER')])
    def test_expand(self):self.assertEqual(transform('fp',MAPPINGS['ABBREV_A']),('teke',{0,2}))
    def test_rival(self):self.assertEqual(transform('fp',MAPPINGS['ABBREV_B']),('kete',{0,2}))
    def test_allograph(self):self.assertEqual(transform('fp',MAPPINGS['ALLOGRAPH_A']),('tk',{0,1}))
    def test_raw(self):self.assertEqual(transform('fp',{}),('fp',set()))
    def test_adjacent_pieces(self):self.assertEqual([r['start'] for r in pieces('teke',MAPPINGS['ABBREV_A'])],[0,2])
    def test_end_feature(self):self.assertEqual(pieces('ate',MAPPINGS['ABBREV_A'])[0]['next'],'$')
    def test_no_length_oracle(self):self.assertGreater(self.model().probability('tea','FIRST'),0)
    def test_conditional_normalization(self):
        m=self.model();self.assertEqual(sum(m.next_probability('FIRST','^^',c) for c in m.options),1)
    def test_unseen_normalization(self):
        m=self.model();self.assertEqual(sum(m.next_probability('OTHER','zz',c) for c in m.options),1)
    def test_raw_normalization(self):
        m=self.model('RAW');self.assertEqual(sum(m.next_probability('FIRST','^^',c) for c in m.options),1)
    def test_channel_half(self):
        m=self.model();p=pieces('tea',m.mapping)[0];self.assertEqual(m.compressed_probability('FIRST',p),F(1,2))
    def test_channel_pooled_fallback(self):
        m=self.model();p=pieces('tez',m.mapping)[0];self.assertEqual(m.compressed_probability('OTHER',p),F(1,2))
    def test_variants(self):self.assertEqual(dict(self.model().surface_variants('tea','FIRST')),{'tea':F(1,2),'fa':F(1,2)})
    def test_variants_sum(self):self.assertEqual(sum(p for _,p in self.model().surface_variants('teke','FIRST')),1)
    def test_preimage(self):
        m=self.model()
        for word,_ in m.surface_variants('teke','FIRST'):self.assertEqual(transform(word,m.mapping)[0],'teke')
    def test_surface_probability_matches_variant(self):
        m=self.model()
        for word,p in m.surface_variants('teke','FIRST'):self.assertEqual(m.surface_probability(word,'FIRST')[1],p)
    def test_probability_product(self):
        m=self.model();y,p=m.surface_probability('fa','FIRST');self.assertEqual(m.probability('fa','FIRST'),m.canonical_probability(y,'FIRST')*p)
    def test_empty(self):self.assertGreater(self.model().probability('','FIRST'),0)
    def test_stop_bound(self):
        m=self.model();self.assertGreater(m.stop_probability_lower_bound(),0);self.assertGreaterEqual(m.next_probability('FIRST','^^','$'),m.stop_probability_lower_bound())
    def test_decomposition(self):
        s=self.model().score('fa','FIRST');self.assertAlmostEqual(s['nll_bits'],s['canonical_nll_bits']+s['surface_nll_bits'],places=12)
    def test_bits(self):self.assertEqual(bits(F(1,8)),3)
    def test_invalid_word(self):
        with self.assertRaises(ValueError):self.model().probability('f?','FIRST')
    def test_invalid_name(self):
        with self.assertRaises(ValueError):CanonicalSurfaceModel('OTHER')
    def test_invalid_canonical(self):
        with self.assertRaises(ValueError):self.model().canonical_probability('f','FIRST')
    def test_fit_once(self):
        with self.assertRaises(ValueError):self.model().fit([('a','FIRST')])
    def test_invalid_role(self):
        with self.assertRaises(ValueError):CanonicalSurfaceModel('RAW').fit([('a','PARAGRAPH')])
    def test_raw_surface_one(self):self.assertEqual(self.model('RAW').surface_probability('fa','FIRST')[1],1)
    def test_allograph_mass(self):self.assertEqual(sum(p for _,p in self.model('ALLOGRAPH_A').surface_variants('tkt','FIRST')),1)

if __name__=='__main__':unittest.main()
