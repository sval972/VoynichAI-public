from collections import Counter
from fractions import Fraction as F
from itertools import product
import unittest
from src.statistics.closed_vocabulary_channel_decoder import ClosedVocabularyChannelDecoder as Decoder
from src.statistics.conditional_abbreviation_channel import ConditionalAbbreviationChannel as Channel
from tools.E267_control_spec import toy_training,toy_record
from tools.E268_control_spec import restore_channel,encode

class DecoderTests(unittest.TestCase):
    def decoder(self):return Decoder(Channel('FULL_POSITION').fit(toy_training()),Counter(r['dipl'] for r in toy_training()))
    def test_priors_normalize(self):
        for p in self.decoder().priors.values():self.assertEqual(sum(p.values()),1)
    def test_uniform(self):self.assertEqual(len(set(self.decoder().priors['UNIFORM'].values())),1)
    def test_frequency_differs(self):self.assertGreater(self.decoder().priors['FREQUENCY']['ab'],self.decoder().priors['FREQUENCY']['b'])
    def test_nonempty_vocab(self):
        with self.assertRaises(ValueError):Decoder(Channel().fit(toy_training()),{})
    def test_empty_word(self):
        with self.assertRaises(ValueError):Decoder(Channel().fit(toy_training()),{'':1})
    def test_negative_counts(self):
        with self.assertRaises(ValueError):Decoder(Channel().fit(toy_training()),{'a':-1})
    def test_noninteger_counts(self):
        with self.assertRaises(ValueError):Decoder(Channel().fit(toy_training()),{'a':F(1,2)})
    def test_unknown_prior(self):
        with self.assertRaises(ValueError):self.decoder().analyze('x','OTHER')
    def test_empty_observation(self):self.assertFalse(self.decoder().analyze('')['supported'])
    def test_nonstring(self):
        with self.assertRaises(ValueError):self.decoder().analyze(None)
    def test_absent_word_zero(self):self.assertEqual(self.decoder().word_likelihood('x','missing'),0)
    def test_empty_signature(self):self.assertEqual(self.decoder().candidate_words(''),())
    def test_outsider(self):self.assertFalse(self.decoder().analyze('x\U0010fffd')['supported'])
    def test_ambiguous_whole_words(self):self.assertGreater(self.decoder().analyze('x')['positive_canonical_words'],1)
    def test_posterior_normalize(self):self.assertEqual(sum(r['posterior'] for r in self.decoder().analyze('x')['candidates']),1)
    def test_length_posterior_normalize(self):self.assertEqual(sum(self.decoder().analyze('zz')['length_posterior'].values()),1)
    def test_different_possible_lengths(self):
        c=Channel().fit([toy_record(['',''],[('x','a')]),toy_record(['',''],[('x','bb')])]);d=Decoder(c,{'a':1,'bb':1});self.assertEqual(set(d.analyze('x')['length_posterior']),{1,2})
    def test_exact_likelihood_reuse(self):
        c=Channel('FULL_POSITION').fit(toy_training());d=Decoder(c,{'a':1,'b':2,'ab':3})
        for word in d.words:
            for raw in ('a','b','x','y','zz','xy','q'):self.assertEqual(d.word_likelihood(raw,word),c.probability(raw,word))
    def test_pruning_exhaustive_equivalence(self):
        d=self.decoder()
        for size in range(4):
            for seq in product('abxyz',repeat=size):
                raw=''.join(seq);z=sum((d.priors['FREQUENCY'][w]*d.word_likelihood(raw,w) for w in d.words),F());self.assertEqual(d.analyze(raw)['evidence'],z)
    def test_full_surface_mass(self):
        d=self.decoder()
        for prior in d.priors:self.assertEqual(sum((d.analyze(''.join(s),prior)['evidence'] for size in range(4) for s in product('abxyz',repeat=size)),F()),1)
    def test_cache_preserves(self):
        d=self.decoder();self.assertEqual(d.analyze('x'),d.analyze('x'))
    def test_no_mode_on_zero(self):self.assertIsNone(self.decoder().analyze('q')['mode'])
    def test_tie_lexicographic(self):
        c=Channel().fit([toy_record(['',''],[('x','a')]),toy_record(['',''],[('x','b')])]);d=Decoder(c,{'a':1,'b':1});self.assertEqual(d.analyze('x','UNIFORM')['mode'],'a')
    def test_duplicate_paths_whole_word(self):
        c=Channel().fit([toy_record(['',''],[('a','a')])]);d=Decoder(c,{'a':1});self.assertEqual(d.analyze('a')['evidence'],1)
    def test_restore_counts(self):
        c=Channel('FULL_POSITION').fit(toy_training());restored=restore_channel({'model':c.model_counts()});self.assertEqual(c.probability('xby','aba'),restored.probability('xby','aba'))
    def test_unicode_identity(self):
        c=Channel().fit([toy_record(['A\u0305'],[])]);d=Decoder(c,{'A\u0305':1});self.assertEqual(d.analyze('A\u0305')['mode'],'A\u0305')

if __name__=='__main__':unittest.main()
