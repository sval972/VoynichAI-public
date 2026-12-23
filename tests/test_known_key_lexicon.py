import unittest
from src.statistics.known_key_lexicon import bag, lexicon, classify
class KnownKeyTests(unittest.TestCase):
    def test_repetition(self):
        self.assertEqual(bag('aba'), bag('baa')); self.assertNotEqual(bag('aba'), bag('abb'))
    def test_length(self):
        self.assertNotEqual(bag('a'), bag('aa'))
    def test_empty(self):
        with self.assertRaises(ValueError): bag('')
    def test_wrong_only(self):
        self.assertEqual(classify('pots',lexicon(['stop'])[bag('pots')]), ('unique_wrong',False))
    def test_missing(self):
        self.assertEqual(classify('absent',[]),('no_candidate',False))
    def test_correct(self):
        self.assertEqual(classify('stop',lexicon(['stop','stop'])[bag('stop')]),('unique_correct',True))
    def test_ambiguous_present(self):
        self.assertEqual(classify('stop',lexicon(['stop','pots'])[bag('stop')]),('ambiguous_target_present',True))
    def test_ambiguous_absent(self):
        self.assertEqual(classify('tops',lexicon(['stop','pots'])[bag('tops')]),('ambiguous_target_absent',False))
    def test_frequency_unequal(self):
        self.assertEqual(lexicon(['stop','pots','stop'])[bag('stop')],[{'word':'pots','fit_count':1},{'word':'stop','fit_count':2}])
    def test_frequency_equal(self):
        self.assertEqual(len(lexicon(['stop','pots'])[bag('stop')]),2)
    def test_final_forms_distinct(self):
        self.assertNotEqual(bag('מלך'),bag('מלכ'))
    def test_declared_fold(self):
        self.assertEqual(bag('מלך'.translate(str.maketrans('ךםןףץ','כמנפצ'))),bag('מלכ'))
    def test_bijection(self):
        key=str.maketrans('stop','wxyz')
        self.assertEqual(bag('stop'.translate(key)),bag('pots'.translate(key)))
    def test_duplicate_candidates_rejected(self):
        with self.assertRaises(AssertionError): classify('a',[{'word':'a'},{'word':'a'}])
