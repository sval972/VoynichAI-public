from collections import Counter
from fractions import Fraction as F
from itertools import product
import unittest
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource as Source,OpenVocabularyChannelDecoder as Decoder,InverseResourceLimit
from src.statistics.conditional_abbreviation_channel import ConditionalAbbreviationChannel as Channel
from tools.E267_control_spec import toy_training,toy_record

class OpenTests(unittest.TestCase):
    def decoder(self):
        rows=toy_training();return Decoder(Channel('FULL_POSITION').fit(rows),Counter(r['dipl'] for r in rows))
    def test_source_rows(self):
        s=Source({'ab':2,'aa':1});self.assertEqual(sum(s.next_probability((None,None),c) for c in (*s.alphabet,None)),1)
    def test_source_unseen_row(self):
        s=Source({'ab':2});self.assertEqual(s.next_probability(('b','b'),None),F(1,3))
    def test_source_positive_eos(self):self.assertGreater(Source({'ab':2}).EOS_lower_bound(),0)
    def test_source_unknown(self):self.assertEqual(Source({'ab':2}).probability('z'),0)
    def test_source_empty(self):self.assertGreater(Source({'ab':2}).probability(''),0)
    def test_source_arbitrary_unicode(self):self.assertGreater(Source({'A\u0305':2}).probability('A\u0305'),0)
    def test_literal_dollar_not_eos(self):self.assertGreater(Source({'$^':2}).probability('$^'),0)
    def test_source_multiplicity(self):
        s=Source({'ab':2,'a':3});self.assertEqual(s.counts[(None,None)]['a'],5)
    def test_source_total(self):self.assertEqual(Source({'ab':2,'a':3}).total,12)
    def test_source_bad_order(self):
        with self.assertRaises(ValueError):Source({'ab':1},3)
    def test_source_bad_alpha(self):
        with self.assertRaises(ValueError):Source({'ab':1},alpha=0)
    def test_source_bad_vocab(self):
        with self.assertRaises(ValueError):Source({'':1})
    def test_source_mass(self):
        s=Source({'ab':2,'aa':1});mass=sum((s.probability(''.join(w)) for n in range(7) for w in product('ab',repeat=n)),F());survival=sum((s.prefix_probability(''.join(w)) for w in product('ab',repeat=7)),F());self.assertEqual(mass+survival,1)
    def test_empty_preimage(self):self.assertEqual(self.decoder().canonical_preimages(''),(('',),1))
    def test_empty_supported(self):self.assertEqual(self.decoder().analyze('')['mode'],'')
    def test_unseen_word_positive(self):self.assertGreater(self.decoder().source_probability('baba','OPEN_M2'),0)
    def test_mixture_unseen(self):
        d=self.decoder();self.assertEqual(d.source_probability('baba','LEX90_M2_10'),d.source_probability('baba','OPEN_M2')/10)
    def test_mixture_known(self):
        d=self.decoder();self.assertEqual(d.source_probability('ab','LEX90_M2_10'),F(9,10)*d.lexical_prior['ab']+d.source_probability('ab','OPEN_M2')/10)
    def test_all_preimages(self):self.assertEqual(self.decoder().canonical_preimages('xy')[0],('aa','ab','ba','bb'))
    def test_composite_preimage(self):self.assertEqual(self.decoder().canonical_preimages('zz')[0],('ab','bbbb'))
    def test_duplicate_inverse_paths(self):
        rows=[toy_record(['',''],[('a','a')])];d=Decoder(Channel().fit(rows),{'a':1});self.assertEqual(d.canonical_preimages('a')[0],('a',));self.assertEqual(d.analyze('a')['positive_canonical_words'],1)
    def test_length_bound(self):
        d=self.decoder();self.assertTrue(all(len(w)<=2*3 for w in d.canonical_preimages('xyz')[0]))
    def test_posterior_mass(self):self.assertEqual(sum(r['posterior'] for r in self.decoder().analyze('xy')['candidates']),1)
    def test_length_mass(self):self.assertEqual(sum(self.decoder().analyze('xy')['length_posterior'].values()),1)
    def test_outsider(self):self.assertFalse(self.decoder().analyze('x\U0010fffd')['supported'])
    def test_source_unknown_raw(self):self.assertEqual(self.decoder().canonical_preimages('q')[0],())
    def test_resource_candidates(self):
        rows=toy_training();d=Decoder(Channel().fit(rows),Counter(r['dipl'] for r in rows),max_candidates=1)
        with self.assertRaises(InverseResourceLimit):d.analyze('x')
    def test_resource_prefixes(self):
        rows=toy_training();d=Decoder(Channel().fit(rows),Counter(r['dipl'] for r in rows),max_prefix_states=1)
        with self.assertRaises(InverseResourceLimit):d.analyze('x')
    def test_bad_caps(self):
        with self.assertRaises(ValueError):Decoder(Channel().fit(toy_training()),{'a':1},max_candidates=0)
    def test_bad_prior(self):
        with self.assertRaises(ValueError):self.decoder().analyze('x','OTHER')
    def test_bad_observation(self):
        with self.assertRaises(ValueError):self.decoder().canonical_preimages(None)
    def test_cache(self):
        d=self.decoder();self.assertEqual(d.analyze('x'),d.analyze('x'))

if __name__=='__main__':unittest.main()
